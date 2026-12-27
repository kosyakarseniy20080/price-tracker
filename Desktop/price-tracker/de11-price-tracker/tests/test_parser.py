from pathlib import Path

import pytest

from loader.validate import validate_price
from scraper.parser import parse_book_card

FIX = Path(__file__).parent / "fixtures"


def load(name: str) -> str:
    return (FIX / name).read_text(encoding="utf-8")


def test_parse_basic_fields():
    d = parse_book_card(load("book_card.html"))
    assert d["upc"] == "a897fe39b1053632"
    assert d["title"] == "A Light in the Attic"
    assert d["category"] == "Poetry"
    assert d["rating"] == 3
    assert d["stock"] == 22


def test_parse_price_format():
    d = parse_book_card(load("book_card.html"))
    assert d["raw_price"] == "£51.77"


def test_parse_empty_price():
    d = parse_book_card(load("book_card_no_price.html"))
    assert d["raw_price"] == ""


def test_parse_bad_price_text():
    d = parse_book_card(load("book_card_bad_price.html"))
    assert d["raw_price"] == "N/A"


def test_parse_out_of_stock():
    d = parse_book_card(load("book_card_out_of_stock.html"))
    assert d["stock"] == 0


@pytest.mark.parametrize(
    "raw,reason_part",
    [("", "empty"), ("N/A", "invalid"), ("free", "invalid"), ("—", "invalid")],
)
def test_validate_rejects(raw, reason_part):
    price, reason = validate_price(raw)
    assert price is None
    assert reason and reason_part in reason


def test_validate_accepts_valid():
    price, reason = validate_price("£51.77")
    assert reason is None
    assert str(price) == "51.77"