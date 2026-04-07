import pandas as pd
import os
import logging
from sqlalchemy import text
from database import get_engines
from transform import get_extract_query, transform_data

# --- CONFIGURAÇÃO DE LOGS ---
# Define o caminho do arquivo de log na mesma pasta do projeto
log_path = os.path.join(os.path.dirname(__file__), 'etl_marine.log')

logging.basicConfig(
    filename=log_path,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

def get_last_id_in_dest(engine, table):
    try:
        with engine.connect() as conn:
            query_max = text(f"SELECT MAX(EventID) FROM {table}")
            result = conn.execute(query_max)
            last_id = result.scalar()
            return int(last_id) if last_id is not None else 0
    except Exception as e:
        logging.warning(f"Tabela {table} não encontrada ou vazia. Iniciando do zero. Erro: {e}")
        return 0

def run_etl():
    logging.info("--- INICIANDO EXECUÇÃO DO PROCESSO ETL ---")
    try:
        engine_origin, engine_dest = get_engines()
        dest_table = os.getenv('DEST_TABLE')

        # 1. Busca o marcador de onde parou no DB04
        last_id = get_last_id_in_dest(engine_dest, dest_table)
        msg_sync = f"Sincronizando: Último ID no destino é {last_id}"
        print(f"--- {msg_sync} ---")
        logging.info(msg_sync)

        # 2. Prepara a query de extração
        sql_raw = get_extract_query(last_id)
        sql_executable = text(sql_raw)
        
        # 3. Extração (DB02) e Carga (DB04)
        with engine_origin.connect() as conn_origin:
            chunks = pd.read_sql(sql_executable, conn_origin, chunksize=1000)
            
            total_rows = 0
            for i, df in enumerate(chunks):
                if not df.empty:
                    df_cleaned = transform_data(df)
                    
                    # Insere no DB04 via append
                    df_cleaned.to_sql(dest_table, engine_dest, if_exists='append', index=False)
                    
                    total_rows += len(df_cleaned)
                    msg_bloco = f"Bloco {i+1}: {len(df_cleaned)} novas linhas inseridas."
                    print(msg_bloco)
                    logging.info(msg_bloco)

        if total_rows == 0:
            msg_final = "O banco de destino já está atualizado. Nenhuma linha nova encontrada."
            print(f"--- {msg_final} ---")
            logging.info(msg_final)
        else:
            msg_final = f"SUCESSO! {total_rows} linhas adicionadas hoje."
            print(f"--- {msg_final} ---")
            logging.info(msg_final)

    except Exception as e:
        msg_erro = f"FALHA NO PROCESSO ETL: {str(e)}"
        print(f"!!! {msg_erro}")
        logging.error(msg_erro)

    logging.info("--- FIM DA EXECUÇÃO ---")

if __name__ == "__main__":
    run_etl()