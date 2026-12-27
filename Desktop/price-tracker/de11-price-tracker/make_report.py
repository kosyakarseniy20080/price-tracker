import argparse
from datetime import datetime, timezone
from pathlib import Path

import psycopg

from config import settings
from reports import run_reports


def fmt(val):
    return "" if val is None else str(val)


def table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |",
             "|" + "|".join(["---"] * len(headers)) + "|"]
    for r in rows:
        lines.append("| " + " | ".join(fmt(x) for x in r) + " |")
    return "\n".join(lines)


def section(name, rows, headers, limit=None):
    out = [f"### {name} ({len(rows)} строк)\n"]
    if not rows:
        out.append("_нет данных_\n")
        return "\n".join(out)
    shown = rows if limit is None else rows[:limit]
    out.append(table(headers, shown))
    if limit is not None and len(rows) > limit:
        out.append(f"\n_показаны первые {limit} из {len(rows)}_\n")
    return "\n".join(out)


def build(prev: datetime, curr: datetime) -> str:
    data = run_reports(prev, curr)
    parts = [
        "# Отчёт об изменениях цен (DE-11)\n",
        f"Сравнение снимков: **{prev.isoformat()}** → **{curr.isoformat()}**\n",
        section("price_changes", data["price_changes"],
                ["upc", "title", "old_price", "new_price", "pct"]),
        section("new_books", data["new_books"],
                ["upc", "title", "category", "price"]),
        section("gone_books", data["gone_books"],
                ["upc", "title", "category", "price"]),
        section("category_stats", data["category_stats"],
                ["category", "cnt", "avg_price", "median_price"]),
        section("top_growth", data["top_growth"],
                ["upc", "title", "old_price", "new_price", "pct"]),
    ]
    return "\n".join(parts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prev", required=True)
    ap.add_argument("--curr", required=True)
    ap.add_argument("--out", default="report.md")
    args = ap.parse_args()

    def parse(s):
        dt = datetime.fromisoformat(s)
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)

    text = build(parse(args.prev), parse(args.curr))
    Path(args.out).write_text(text, encoding="utf-8")
    print(f"Written {args.out} ({len(text)} chars)")


if __name__ == "__main__":
    main()