import os
from sqlalchemy import create_engine
from dotenv import load_dotenv

load_dotenv()

def get_engines():
    driver = os.getenv('DB_DRIVER').replace('{', '').replace('}', '').replace(' ', '+')
    
    def build_url(server, db):
        return (f"mssql+pyodbc://@{server}/{db}?"
                f"driver={driver}&trusted_connection=yes&"
                f"Encrypt=yes&TrustServerCertificate=yes")

    origin_engine = create_engine(build_url(os.getenv('ORIGIN_SERVER'), os.getenv('ORIGIN_DB')))
    dest_engine = create_engine(build_url(os.getenv('DEST_SERVER'), os.getenv('DEST_DB')), fast_executemany=True)
    
    return origin_engine, dest_engine
