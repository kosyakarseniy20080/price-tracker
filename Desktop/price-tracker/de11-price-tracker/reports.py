import argparse
from datetime import datetime, timezone

import psycopg

from config import settings

QUERIES = {
    "price_changes": """
        SELECT b.upc, b.title, ph_prev.price AS old_price,
               ph_curr.price AS new_price,
               ROUND((ph_curr.price - ph_prev.price) / ph_prev.price * 100, 2) AS pct
        FROM price_history ph_curr
        JOIN price_history ph_prev
          ON ph_curr.upc = ph_prev.upc AND ph_prev.snapshot_at = %s
        JOIN books b ON b.upc = ph_curr.upc
        WHERE ph_curr.snapshot_at = %s AND ph_curr.price <> ph_prev.price
        ORDER BY pct DESC
    """,
    "new_books": """
        SELECT b.upc, b.title, b.category, b.price
        FROM books b
        JOIN price_history ph ON ph.upc = b.upc AND ph.snapshot_at = %s
        WHERE b.upc NOT IN (
            SELECT upc FROM price_history WHERE snapshot_at = %s
        )
        ORDER BY b.title
    """,
    "gone_books": """
        SELECT b.upc, b.title, b.category, b.price
        FROM books b
        JOIN price_history ph ON ph.upc = b.upc AND ph.snapshot_at = %s
        WHERE b.upc NOT IN (
            SELECT upc FROM price_history WHERE snapshot_at = %s
        )
        ORDER BY b.title
    """,
    "category_stats": """
        SELECT b.category, COUNT(*) AS cnt,
               ROUND(AVG(ph.price), 2) AS avg_price,
               PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY ph.price) AS median_price
        FROM price_history ph
        JOIN books b ON b.upc = ph.upc
        WHERE ph.snapshot_at = %s
        GROUP BY b.category
        ORDER BY cnt DESC
    """,
    "top_growth": """
        SELECT b.upc, b.title, ph_prev.price AS old_price,
               ph_curr.price AS new_price,
               ROUND((ph_curr.price - ph_prev.price) / ph_prev.price * 100, 2) AS pct
        FROM price_history ph_curr
        JOIN price_history ph_prev
          ON ph_curr.upc = ph_prev.upc AND ph_prev.snapshot_at = %s
        JOIN books b ON b.upc = ph_curr.upc
        WHERE ph_curr.snapshot_at = %s AND ph_curr.price > ph_prev.price
        ORDER BY pct DESC
        LIMIT 10
    """,
}


def run_reports(prev: datetime, curr: datetime) -> dict[str, list[tuple]]:
    out: dict[str, list[tuple]] = {}
    with psycopg.connect(settings.database_url) as conn:
        with conn.cursor() as cur:
            cur.execute(QUERIES["price_changes"], (prev, curr))
            out["price_changes"] = cur.fetchall()
            cur.execute(QUERIES["new_books"], (curr, prev))
            out["new_books"] = cur.fetchall()
            cur.execute(QUERIES["gone_books"], (prev, curr))
            out["gone_books"] = cur.fetchall()
            cur.execute(QUERIES["category_stats"], (curr,))
            out["category_stats"] = cur.fetchall()
            cur.execute(QUERIES["top_growth"], (prev, curr))
            out["top_growth"] = cur.fetchall()
    return out


def print_report(out: dict[str, list[tuple]]) -> None:
    for name, rows in out.items():
        print(f"\n=== {name} ({len(rows)} rows) ===")
        for r in rows[:20]:
            print(r)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prev", required=True, help="ISO timestamp прошлого снимка")
    ap.add_argument("--curr", required=True, help="ISO timestamp текущего снимка")
    args = ap.parse_args()

    def parse(s: str) -> datetime:
        dt = datetime.fromisoformat(s)
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)

    out = run_reports(parse(args.prev), parse(args.curr))
    print_report(out)


if __name__ == "__main__":
    main()