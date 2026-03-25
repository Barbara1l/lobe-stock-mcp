import re
import time
import akshare as ak

def _safe_match_by_name(stock_df, query: str):
    matched = stock_df[stock_df["名称"] == query]

    if matched.empty:
        matched = stock_df[stock_df["名称"].astype(str).str.contains(query, na=False)]

    return matched

def resolve_stock_symbol(query: str) -> dict:
    query = (query or "").strip()

    if not query:
        return {
            "success": False,
            "error": "query 不能为空"
        }

    if re.fullmatch(r"\d{6}", query):
        return {
            "success": True,
            "symbol": query,
            "name": "",
            "market": "CN-A"
        }

    last_error = None

    for _ in range(3):
        try:
            stock_df = ak.stock_zh_a_spot_em()
            matched = _safe_match_by_name(stock_df, query)

            if matched.empty:
                return {
                    "success": False,
                    "error": f"未找到与 {query} 匹配的 A 股股票"
                }

            row = matched.iloc[0]
            return {
                "success": True,
                "symbol": str(row["代码"]).zfill(6),
                "name": str(row["名称"]),
                "market": "CN-A"
            }

        except Exception as e:
            last_error = str(e)
            time.sleep(1)

    return {
        "success": False,
        "error": f"解析股票失败: {last_error}"
    }