import pandas as pd
import os
from database import get_engines
from transform import get_extract_query, transform_data

def run_etl():
    try:
        engine_origin, engine_dest = get_engines()
        query = get_extract_query()
        dest_table = os.getenv('DEST_TABLE')

        print(f"--- Extraindo de {os.getenv('ORIGIN_DB')} (DB02) ---")
        
        # Lendo dados
        chunks = pd.read_sql(query, engine_origin, chunksize=5000)
        
        total_rows = 0
        for i, df in enumerate(chunks):
            print(f"Transferindo bloco {i+1}...")
            
            df_cleaned = transform_data(df)
            
            # Usamos append porque a tabela já existe e as colunas agora batem
            df_cleaned.to_sql(
                dest_table, 
                engine_dest, 
                if_exists='append', 
                index=False
            )
            
            total_rows += len(df_cleaned)

        print(f"--- SUCESSO! {total_rows} linhas inseridas em {dest_table} ---")

    except Exception as e:
        print(f"!!! Erro no ETL: {e}")

if __name__ == "__main__":
    run_etl()