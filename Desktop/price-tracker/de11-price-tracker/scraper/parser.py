import re
from bs4 import BeautifulSoup

PRICE_RE = re.compile(r"^£\s*([0-9]+\.[0-9]{2})$")
RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


def parse_book_card(html: str) -> dict:
    soup = BeautifulSoup(html, "lxml")
    product = soup.select_one("article.product_page") or soup

    h1 = product.select_one("h1")
    title = h1.get_text(strip=True) if h1 else ""

    table: dict[str, str] = {}
    for tr in product.select("table.table-striped tr"):
        th = tr.find("th")
        td = tr.find("td")
        if th and td:
            table[th.get_text(strip=True)] = td.get_text(strip=True)

    upc = table.get("UPC")

    # категория — в хлебных крошках, 3-й li
    category = None
    crumbs = soup.select("ul.breadcrumb li a")
    if len(crumbs) >= 3:
        category = crumbs[2].get_text(strip=True)

    price_el = product.select_one("p.price_color")
    raw_price = price_el.get_text(strip=True) if price_el else ""

    rating_el = product.select_one("p.star-rating")
    rating = 0
    if rating_el:
        for cls in rating_el.get("class", []):
            if cls in RATING_MAP:
                rating = RATING_MAP[cls]
                break

    stock_el = product.select_one("p.instock.availability")
    stock = 0
    if stock_el:
        m = re.search(r"(\d+)", stock_el.get_text(" ", strip=True))
        if m:
            stock = int(m.group(1))

    return {
        "upc": upc,
        "title": title,
        "category": category,
        "raw_price": raw_price,
        "rating": rating,
        "stock": stock,
    }