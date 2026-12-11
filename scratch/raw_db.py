import psycopg
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

with psycopg.connect(DATABASE_URL) as conn:

    with conn.cursor() as cur:
        cur.execute("SELECT 1")
        result = cur.fetchone()
        print("Connection test:", result)

        cur.execute("SELECT * FROM users")
        users = cur.fetchall()
        print("Users:", users)
