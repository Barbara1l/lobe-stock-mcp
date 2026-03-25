import time
import akshare as ak
import pandas as pd

from utils.symbols import (
    get_exchange_from_code,
    is_stock_code,
    normalize_stock_code,
    normalize_stock_name,
)
from utils.silence import silence_stdio

_STOCK_LIST_CACHE = {
    "loaded_at": 0.0,
    "data": None,
}
_CACHE_TTL_SECONDS = 60 * 60


def _safe_match_by_name(stock_df: pd.DataFrame, query: str) -> pd.DataFrame:
    normalized_query = normalize_stock_name(query)
    matched = stock_df[stock_df["name_normalized"] == normalized_query]

    if matched.empty:
        matched = stock_df[
            stock_df["name_normalized"].astype(str).str.contains(normalized_query, na=False, regex=False)
        ]

    return matched


def _load_stock_list() -> pd.DataFrame:
    now = time.time()
    cached_df = _STOCK_LIST_CACHE["data"]
    if cached_df is not None and now - _STOCK_LIST_CACHE["loaded_at"] < _CACHE_TTL_SECONDS:
        return cached_df

    last_error = None
    for _ in range(3):
        try:
            with silence_stdio():
                stock_df = ak.stock_info_a_code_name()
            if stock_df is None or stock_df.empty:
                raise ValueError("stock_info_a_code_name returned empty data")

            stock_df = stock_df.rename(columns={"code": "code", "name": "name"}).copy()
            stock_df["code"] = stock_df["code"].astype(str).str.zfill(6)
            stock_df["name"] = stock_df["name"].astype(str)
            stock_df["name_normalized"] = stock_df["name"].map(normalize_stock_name)

            _STOCK_LIST_CACHE["loaded_at"] = time.time()
            _STOCK_LIST_CACHE["data"] = stock_df
            return stock_df
        except Exception as exc:
            last_error = str(exc)
            time.sleep(1)

    raise RuntimeError(last_error or "failed to load stock list")


def _build_success_payload(symbol: str, name: str = "", resolved_by: str = "") -> dict:
    return {
        "success": True,
        "symbol": symbol,
        "name": name,
        "market": "CN-A",
        "exchange": get_exchange_from_code(symbol),
        "resolved_by": resolved_by,
    }


def resolve_stock_symbol(query: str) -> dict:
    query = (query or "").strip()

    if not query:
        return {
            "success": False,
            "error": "query 不能为空"
        }

    normalized_code = normalize_stock_code(query)
    if is_stock_code(normalized_code):
        try:
            stock_df = _load_stock_list()
            matched = stock_df[stock_df["code"] == normalized_code]
            if not matched.empty:
                row = matched.iloc[0]
                return _build_success_payload(
                    symbol=str(row["code"]).zfill(6),
                    name=str(row["name"]),
                    resolved_by="stock_info_a_code_name",
                )
        except Exception:
            pass

        return _build_success_payload(
            symbol=normalized_code,
            resolved_by="code_pattern",
        )

    try:
        stock_df = _load_stock_list()
        matched = _safe_match_by_name(stock_df, query)
        if matched.empty:
            return {
                "success": False,
                "error": f"未找到与 {query} 匹配的 A 股股票"
            }

        row = matched.iloc[0]
        return _build_success_payload(
            symbol=str(row["code"]).zfill(6),
            name=str(row["name"]),
            resolved_by="stock_info_a_code_name",
        )
    except Exception as exc:
        return {
            "success": False,
            "error": f"解析股票失败: {str(exc)}"
        }
