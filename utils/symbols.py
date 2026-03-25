import re


_CODE_RE = re.compile(r"^\d{6}$")
_PREFIX_RE = re.compile(r"^(SH|SZ|BJ)(\d{6})$", re.IGNORECASE)
_SUFFIX_RE = re.compile(r"^(\d{6})\.(SH|SZ|BJ)$", re.IGNORECASE)


def normalize_stock_code(value: str) -> str:
    query = (value or "").strip().upper()
    if not query:
        return ""

    prefix_match = _PREFIX_RE.fullmatch(query)
    if prefix_match:
        return prefix_match.group(2)

    suffix_match = _SUFFIX_RE.fullmatch(query)
    if suffix_match:
        return suffix_match.group(1)

    if _CODE_RE.fullmatch(query):
        return query

    return query


def is_stock_code(value: str) -> bool:
    return bool(_CODE_RE.fullmatch((value or "").strip()))


def get_exchange_from_code(code: str) -> str:
    normalized = normalize_stock_code(code)
    if not is_stock_code(normalized):
        return ""

    if normalized.startswith(("5", "6", "9")):
        return "SH"
    if normalized.startswith(("0", "1", "2", "3")):
        return "SZ"
    if normalized.startswith(("4", "8")):
        return "BJ"

    return ""


def to_akshare_symbol(code: str) -> str:
    normalized = normalize_stock_code(code)
    exchange = get_exchange_from_code(normalized)
    return f"{exchange.lower()}{normalized}" if exchange else normalized


def normalize_stock_name(value: str) -> str:
    return re.sub(r"\s+", "", (value or "")).upper()
