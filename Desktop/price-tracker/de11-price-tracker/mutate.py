import random, shutil
from pathlib import Path
from bs4 import BeautifulSoup

SEED = 42

def mutate(raw_dir: Path, out_dir: Path, seed: int = SEED):
    rng = random.Random(seed)
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copytree(raw_dir / "catalog", out_dir / "catalog", dirs_exist_ok=True)
    (out_dir / "books").mkdir(parents=True, exist_ok=True)

    book_files = sorted((raw_dir / "books").glob("*.html"))
    rng.shuffle(book_files)

    n = len(book_files)
    n_price  = int(n * 0.10)
    n_gone   = int(n * 0.02)
    n_bad    = 5

    price_set  = set(book_files[:n_price])
    gone_set   = set(book_files[n_price:n_price + n_gone])
    bad_set    = set(book_files[n_price + n_gone:n_price + n_gone + n_bad])

    for f in book_files:
        if f in gone_set:
            continue  # книга пропала — не копируем
        html = f.read_text(encoding="utf-8")
        soup = BeautifulSoup(html, "lxml")
        price_el = soup.select_one("p.price_color")

        if f in price_set:
            old = float(price_el.text.strip().lstrip("£"))
            pct = rng.choice([-1, 1]) * rng.uniform(0.05, 0.30)
            new = round(old * (1 + pct), 2)
            price_el.string = f"£{new:.2f}"
        elif f in bad_set:
            price_el.string = rng.choice(["", "N/A", "free", "—"])

        (out_dir / "books" / f.name).write_text(str(soup), encoding="utf-8")

    # 20 новых книг — копируем случайные карточки с новым UPC
    for i in range(20):
        src = rng.choice(book_files)
        html = src.read_text(encoding="utf-8")
        soup = BeautifulSoup(html, "lxml")
        new_upc = f"new-{seed}-{i:03d}"
        for tr in soup.select("table.table-striped tr"):
            if tr.find("th") and tr.find("th").text.strip() == "UPC":
                tr.find("td").string = new_upc
        (out_dir / "books" / f"new-{i:03d}.html").write_text(str(soup), encoding="utf-8")

        

def main() -> None:
    import argparse
    from pathlib import Path

    ap = argparse.ArgumentParser()
    ap.add_argument("--raw-dir", default="raw")
    ap.add_argument("--out-dir", default="raw_day2")
    ap.add_argument("--seed", type=int, default=SEED)
    args = ap.parse_args()

    rep = mutate(Path(args.raw_dir), Path(args.out_dir), args.seed)
    print("Mutate report:", rep)


if __name__ == "__main__":
    main()