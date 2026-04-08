from dotenv import load_dotenv
import psycopg2
from app.db.db_utils import connect_db
import os

load_dotenv()  # loads .env automatically
host = os.getenv("ALLOYDB_HOST")
port = int(os.getenv("ALLOYDB_PORT", 5432))
db = os.getenv("ALLOYDB_DB")
user = os.getenv("ALLOYDB_USER")
password = os.getenv("ALLOYDB_PASS")

conn = connect_db()
cur = conn.cursor()
cur.execute("SELECT NOW()")
print(cur.fetchone())  # Should print current timestamp if connected
cur.close()
conn.close()