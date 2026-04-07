import os
import pyodbc
from dotenv import load_dotenv

load_dotenv()

def connect_sql_server():
    server = os.getenv('DB_SERVER')
    database = os.getenv('DB_NAME')
    driver = os.getenv('DB_DRIVER')

    conn_str = (
        f"DRIVER={driver};"
        f"SERVER={server};"
        f"DATABASE={database};"
        f"Trusted_Connection=yes;"
        f"Encrypt=yes;"
        f"TrustServerCertificate=yes;"
    )

    # A sua query exata apontando para a LossMaster
    query = """
    SELECT TOP (5) 
        [PlantCode], [ProductionDate], [DurationLoss], 
        [ReasonDescription], [ClassificationDescription], [TimeStamp]
    FROM [KMR_OPSDATA].[dbo].[LossMaster]
    """

    try:
        print(f"Conectando ao banco {database}...")
        with pyodbc.connect(conn_str) as conn:
            cursor = conn.cursor()
            print("Conexão bem-sucedida! Executando busca na LossMaster...\n")
            
            cursor.execute(query)
            rows = cursor.fetchall()

            if not rows:
                print("A tabela LossMaster existe, mas não retornou dados para os critérios selecionados.")
            else:
                # Imprime um cabeçalho simples para teste
                print(f"{'Plant':<10} | {'Date':<12} | {'Duration':<10} | {'Reason'}")
                print("-" * 70)
                
                for row in rows:
                    # Imprimindo apenas as primeiras colunas para não poluir o terminal
                    print(f"{str(row[0]):<10} | {str(row[1]):<12} | {str(row[2]):<10} | {str(row[3])}")
            
    except Exception as e:
        print(f"Erro ao executar a query: {e}")

if __name__ == "__main__":
    connect_sql_server()