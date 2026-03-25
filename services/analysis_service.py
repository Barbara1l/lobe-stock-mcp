from services.akshare_service import get_stock_market_context
from services.searxng_service import get_stock_news_context
from services.stock_resolver import resolve_stock_symbol

def build_stock_analysis_context(symbol: str, name: str = "") -> dict:
    resolved = resolve_stock_symbol(name or symbol)
    if not resolved.get("success"):
        resolved = {
            "success": True,
            "symbol": symbol,
            "name": name,
            "market": "CN-A"
        }

    final_symbol = resolved.get("symbol", symbol)
    final_name = resolved.get("name", name)

    market_ctx = get_stock_market_context(final_symbol)
    news_ctx = get_stock_news_context(final_symbol, final_name)

    return {
        "success": True,
        "stock": {
            "symbol": final_symbol,
            "name": final_name,
            "market": "CN-A"
        },
        "market_context": market_ctx,
        "news_context": news_ctx,
        "analysis_hint": {
            "task": "请基于技术面和新闻面生成 A 股盘后分析报告",
            "report_sections": [
                "一句话核心结论",
                "技术面分析",
                "消息面分析",
                "风险点",
                "明日观察点",
                "结论"
            ]
        }
    }