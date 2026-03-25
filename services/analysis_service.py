from services.akshare_service import get_stock_market_context
from services.searxng_service import get_stock_news_context
from services.stock_resolver import resolve_stock_symbol
from utils.symbols import is_stock_code, normalize_stock_code

def build_stock_analysis_context(symbol: str, name: str = "") -> dict:
    resolved = resolve_stock_symbol(name or symbol)
    warnings = []

    if resolved.get("success"):
        final_symbol = resolved.get("symbol", normalize_stock_code(symbol))
        final_name = resolved.get("name", name)
    else:
        final_symbol = normalize_stock_code(symbol)
        final_name = name
        if not is_stock_code(final_symbol):
            return {
                "success": False,
                "error": resolved.get("error") or "无法解析股票代码"
            }
        warnings.append(resolved.get("error", "股票名称解析失败，已回退为代码模式"))

    market_ctx = get_stock_market_context(final_symbol)
    news_ctx = get_stock_news_context(final_symbol, final_name)
    overall_success = bool(market_ctx.get("success") or news_ctx.get("success"))

    response = {
        "success": overall_success,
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

    if warnings:
        response["warnings"] = warnings

    if not overall_success:
        response["error"] = "未能获取有效的市场或新闻上下文"

    return response
