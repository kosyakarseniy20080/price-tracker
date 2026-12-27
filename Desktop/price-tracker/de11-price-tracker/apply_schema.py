from pathlib import Path
import psycopg
from config import settings

schema_path = Path("db/schema.sql")
print("schema exists:", schema_path.exists(), "size:", schema_path.stat().st_size if schema_path.exists() else 0)

sql = schema_path.read_text(encoding="utf-8")
print("sql length:", len(sql))

with psycopg.connect(settings.database_url) as conn:
    with conn.cursor() as cur:
        cur.execute(sql)
    conn.commit()

with psycopg.connect(settings.database_url) as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT tablename FROM pg_tables WHERE schemaname='public'")
        print("tables:", [r[0] for r in cur.fetchall()])