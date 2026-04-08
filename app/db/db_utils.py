import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

def connect_db():
    """Connect to AlloyDB / Postgres"""
    conn = psycopg2.connect(
        host=os.getenv("ALLOYDB_HOST"),
        port=os.getenv("ALLOYDB_PORT", 5432),
        database=os.getenv("ALLOYDB_DB"),
        user=os.getenv("ALLOYDB_USER"),
        password=os.getenv("ALLOYDB_PASS"),
        sslmode="require"
    )
    return conn