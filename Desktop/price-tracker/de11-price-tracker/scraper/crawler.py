from pathlib import Path
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from config import settings
from scraper.checkpoint import Checkpoint
from scraper.fetcher import Fetcher


def crawl_catalog() -> None:
    fetcher = Fetcher(settings)
    ckpt = Checkpoint(Path(settings.raw_dir) / "state.json")
    state = ckpt.load()

    try:
        while not state["done"]:
            page = state["next_page"]
            catalog_url = f"{settings.base_url}/catalogue/page-{page}.html"
            print(f"[catalog] page {page}", flush=True)

            html = fetcher.fetch(catalog_url, save_as=f"catalog/page-{page}.html")
            soup = BeautifulSoup(html, "lxml")

            links = soup.select("article.product_pod h3 a")
            if not links:
                state["done"] = True
                ckpt.save(state)
                break

            for a in links:
                book_url = urljoin(catalog_url, a["href"])
                parts = [p for p in book_url.split("/") if p]
                slug = "_".join(parts[-2:]) if len(parts) >= 2 else parts[-1]
                slug = slug.replace(".html", "").replace("index", "").strip("_")
                # Windows MAX_PATH = 260; оставляем запас под путь + расширение
                if len(slug) > 80:
                    import hashlib
                    h = hashlib.md5(slug.encode("utf-8")).hexdigest()[:10]
                    slug = slug[:70] + "_" + h
                save_as = f"books/{slug}.html"
                if (Path(settings.raw_dir) / save_as).exists():
                    continue
                print(f"  [book] {save_as}", flush=True)
                fetcher.fetch(book_url, save_as=save_as)

            has_next = soup.select_one("li.next a") is not None
            if has_next:
                state["next_page"] = page + 1
            else:
                state["done"] = True
            ckpt.save(state)
    finally:
        fetcher.close()


if __name__ == "__main__":
    crawl_catalog()