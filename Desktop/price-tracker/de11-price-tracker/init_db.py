import psycopg
from pathlib import Path
from config import settings

# подключаемся к служебной БД postgres
admin_url = settings.database_url.rsplit("/", 1)[0] + "/postgres"
with psycopg.connect(admin_url, autocommit=True) as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT 1 FROM pg_database WHERE datname = 'de11'")
        if cur.fetchone() is None:
            cur.execute("CREATE DATABASE de11")
            print("DB de11 created")
        else:
            print("DB de11 already exists")

# применяем схему
schema = Path("db/schema.sql").read_text(encoding="utf-8")
with psycopg.connect(settings.database_url) as conn:
    with conn.cursor() as cur:
        cur.execute(schema)
    conn.commit()
print("Schema applied")