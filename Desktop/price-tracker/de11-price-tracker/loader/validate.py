from decimal import Decimal, InvalidOperation
from scraper.parser import PRICE_RE

def validate_price(raw: str) -> tuple[Decimal | None, str | None]:
    if raw is None or raw.strip() == "":
        return None, "empty_price"
    m = PRICE_RE.match(raw.strip())
    if not m:
        return None, f"invalid_price_format: {raw!r}"
    try:
        return Decimal(m.group(1)), None
    except InvalidOperation:
        return None, f"decimal_error: {raw!r}"