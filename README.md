# lobe-stock-mcp

一个用于 LobeChat 的 A 股单股分析 MCP Server。

## 当前目标

实现一个在 Lobe 中可调用的股票分析工作流：

- 输入一个 A 股股票代码或名称
- 解析标的
- 获取盘后行情与技术面上下文（AKShare）
- 获取相关新闻上下文（SearXNG）
- 输出适合 LLM 进一步生成分析报告的结构化结果

## 技术栈

- Python
- FastMCP
- AKShare
- Requests
- Pandas

## 计划中的 MCP Tools

- `resolve_a_stock_symbol`
- `get_a_stock_market_context`
- `get_a_stock_news_context`
- `build_a_stock_analysis_context`

## 环境变量

复制 `.env.example` 为 `.env`：

```bash
cp .env.example .env