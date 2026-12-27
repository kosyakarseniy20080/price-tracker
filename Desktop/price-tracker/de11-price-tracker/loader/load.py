from pathlib import Path
from datetime import datetime, timezone
import psycopg
from bs4 import BeautifulSoup
from scraper.parser import parse_book_card
from loader.validate import validate_price

def load_snapshot(conn, raw_dir: Path, snapshot_at: datetime | None = None):
    snapshot_at = snapshot_at or datetime.now(timezone.utc)
    started = datetime.now(timezone.utc)
    found = inserted = updated = rejected = errors = 0

    with conn.cursor() as cur:
        cur.execute("INSERT INTO load_log(started_at, snapshot_at, status) VALUES (%s,%s,'running') RETURNING id",
                    (started, snapshot_at))
        log_id = cur.fetchone()[0]

    for html_file in sorted((raw_dir / "books").glob("*.html")):
        found += 1
        try:
            data = parse_book_card(html_file.read_text(encoding="utf-8"))
            price, reason = validate_price(data["raw_price"])
            if reason:
                rejected += 1
                with conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO rejected(upc, raw_price, reason, snapshot_at) VALUES (%s,%s,%s,%s)",
                        (data["upc"], data["raw_price"], reason, snapshot_at))
                conn.commit()
                continue

            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO books(upc, title, category, price, rating, stock, url, last_seen, is_active)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,TRUE)
                    ON CONFLICT (upc) DO UPDATE SET
                        title=EXCLUDED.title, category=EXCLUDED.category,
                        price=EXCLUDED.price, rating=EXCLUDED.rating,
                        stock=EXCLUDED.stock, last_seen=EXCLUDED.last_seen,
                        is_active=TRUE
                    RETURNING (xmax = 0) AS is_insert
                """, (data["upc"], data["title"], data["category"], price,
                      data["rating"], data["stock"], str(html_file), snapshot_at))
                is_insert = cur.fetchone()[0]
                inserted += 1 if is_insert else 0
                updated += 0 if is_insert else 1

                cur.execute("""
                    INSERT INTO price_history(upc, price, snapshot_at)
                    VALUES (%s,%s,%s)
                    ON CONFLICT (upc, snapshot_at) DO NOTHING
                """, (data["upc"], price, snapshot_at))
            conn.commit()
        except Exception as e:
            errors += 1
            conn.rollback()
            print(f"ERROR {html_file}: {e}")

    with conn.cursor() as cur:
        cur.execute("""
            UPDATE load_log SET finished_at=%s, found=%s, inserted=%s,
                   updated=%s, rejected=%s, errors=%s, status='done' WHERE id=%s
        """, (datetime.now(timezone.utc), found, inserted, updated, rejected, errors, log_id))
    conn.commit()
    return dict(found=found, inserted=inserted, updated=updated, rejected=rejected, errors=errors)

    

def main() -> None:
    import argparse
    from config import settings

    ap = argparse.ArgumentParser()
    ap.add_argument("--raw-dir", default=settings.raw_dir)
    ap.add_argument(
        "--snapshot",
        default=None,
        help="ISO timestamp снимка (по умолчанию — сейчас UTC)",
    )
    args = ap.parse_args()

    snapshot_at = (
        datetime.fromisoformat(args.snapshot) if args.snapshot else None
    )
    if snapshot_at and snapshot_at.tzinfo is None:
        snapshot_at = snapshot_at.replace(tzinfo=timezone.utc)

    with psycopg.connect(settings.database_url) as conn:
        res = load_snapshot(conn, Path(args.raw_dir), snapshot_at)
    print("Load result:", res)


if __name__ == "__main__":
    main()