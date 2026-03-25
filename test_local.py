from services.stock_resolver import resolve_stock_symbol
from services.akshare_service import get_stock_market_context
from services.analysis_service import build_stock_analysis_context

print("测试股票解析（代码）:")
print(resolve_stock_symbol("600519"))

print("\n测试股票解析（带交易所前缀）:")
print(resolve_stock_symbol("sh600519"))

print("\n测试股票解析（名称）:")
print(resolve_stock_symbol("贵州茅台"))

print("\n测试行情上下文:")
print(get_stock_market_context("600519"))

print("\n测试聚合分析上下文:")
print(build_stock_analysis_context("600519", "贵州茅台"))
