import os
from dotenv import load_dotenv
from fastmcp import FastMCP

from services.stock_resolver import resolve_stock_symbol
from services.akshare_service import get_stock_market_context
from services.searxng_service import get_stock_news_context
from services.analysis_service import build_stock_analysis_context

load_dotenv()

mcp = FastMCP("lobe-stock-mcp")

@mcp.tool
def resolve_a_stock_symbol(query: str) -> dict:
    """
    解析 A 股股票代码或名称，返回标准股票信息。
    输入示例：
    - 600519
    - 贵州茅台
    """
    return resolve_stock_symbol(query)

@mcp.tool
def get_a_stock_market_context(symbol: str) -> dict:
    """
    获取 A 股股票的盘后行情与技术面上下文。
    输入示例：
    - 600519
    """
    return get_stock_market_context(symbol)

@mcp.tool
def get_a_stock_news_context(symbol: str, name: str = "") -> dict:
    """
    获取 A 股股票相关新闻上下文，底层使用 SearXNG。
    输入示例：
    - symbol: 600519
    - name: 贵州茅台
    """
    return get_stock_news_context(symbol=symbol, name=name)

@mcp.tool
def build_a_stock_analysis_context(symbol: str, name: str = "") -> dict:
    """
    聚合股票技术面与新闻面，输出适合 LLM 进一步分析的结构化上下文。
    """
    return build_stock_analysis_context(symbol=symbol, name=name)

if __name__ == "__main__":
    mcp.run()