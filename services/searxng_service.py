import os
import requests
from datetime import datetime

def _build_queries(symbol: str, name: str = ""):
    queries = []
    if name:
        queries.append(f"{name} 新闻")
        queries.append(f"{symbol} {name} 公告")
        queries.append(f"{name} 行业 新闻")
    else:
        queries.append(f"{symbol} 股票 新闻")
        queries.append(f"{symbol} 公告")
    return queries

def get_stock_news_context(symbol: str, name: str = "") -> dict:
    base_url = os.getenv("SEARXNG_BASE_URL", "").strip()
    timeout = int(os.getenv("SEARXNG_TIMEOUT", "20"))
    max_results = int(os.getenv("NEWS_MAX_RESULTS", "5"))

    if not base_url:
        return {
            "success": False,
            "error": "未配置 SEARXNG_BASE_URL"
        }

    queries = _build_queries(symbol, name)
    collected = []
    seen_urls = set()

    try:
        for q in queries:
            resp = requests.get(
                f"{base_url.rstrip('/')}/search",
                params={
                    "q": q,
                    "format": "json",
                    "language": "zh-CN"
                },
                timeout=timeout
            )
            resp.raise_for_status()
            data = resp.json()

            for item in data.get("results", []):
                url = item.get("url")
                if not url or url in seen_urls:
                    continue

                seen_urls.add(url)
                collected.append({
                    "title": item.get("title", ""),
                    "url": url,
                    "content": item.get("content", ""),
                    "source": item.get("engine", ""),
                    "published_at": item.get("publishedDate") or "",
                    "query": q
                })

                if len(collected) >= max_results:
                    break

            if len(collected) >= max_results:
                break

        return {
            "success": True,
            "symbol": symbol,
            "name": name,
            "generated_at": datetime.now().isoformat(),
            "news_items": collected,
            "summary": f"共获取到 {len(collected)} 条相关新闻"
        }

    except Exception as e:
        return {
            "success": False,
            "error": f"获取新闻失败: {str(e)}"
        }