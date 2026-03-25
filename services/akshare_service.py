import time
import akshare as ak
from utils.indicators import (
    add_moving_averages,
    calc_price_change_pct,
    analyze_trend,
    analyze_volume,
    calc_support_resistance,
)

def get_stock_market_context(symbol: str) -> dict:
    last_error = None

    for _ in range(3):
        try:
            df = ak.stock_zh_a_hist(
                symbol=symbol,
                period="daily",
                adjust="qfq"
            )

            if df is None or df.empty:
                return {
                    "success": False,
                    "error": f"未获取到股票 {symbol} 的行情数据"
                }

            df = df.rename(columns={
                "日期": "date",
                "开盘": "open",
                "收盘": "close",
                "最高": "high",
                "最低": "low",
                "成交量": "volume",
                "成交额": "amount",
                "换手率": "turnover_rate",
            })

            df = add_moving_averages(df)

            latest = df.iloc[-1]
            prev = df.iloc[-2] if len(df) >= 2 else None

            close_price = float(latest["close"])
            prev_close = float(prev["close"]) if prev is not None else None
            ma5 = float(latest["ma5"]) if not _is_nan(latest["ma5"]) else None
            ma10 = float(latest["ma10"]) if not _is_nan(latest["ma10"]) else None
            ma20 = float(latest["ma20"]) if not _is_nan(latest["ma20"]) else None

            avg_20_volume = None
            recent_20 = df.tail(20)
            if not recent_20.empty:
                avg_20_volume = float(recent_20["volume"].mean())

            sr = calc_support_resistance(df, window=20)

            return {
                "success": True,
                "symbol": symbol,
                "latest_trade_date": str(latest["date"]),
                "market_data": {
                    "close": close_price,
                    "prev_close": prev_close,
                    "change_pct_vs_prev_close": calc_price_change_pct(close_price, prev_close),
                    "open": float(latest["open"]),
                    "high": float(latest["high"]),
                    "low": float(latest["low"]),
                    "volume": float(latest["volume"]),
                    "amount": float(latest["amount"]),
                    "turnover_rate": float(latest["turnover_rate"]) if not _is_nan(latest["turnover_rate"]) else None,
                },
                "technical_indicators": {
                    "ma5": ma5,
                    "ma10": ma10,
                    "ma20": ma20,
                    "support": sr["support"],
                    "resistance": sr["resistance"],
                },
                "technical_summary": {
                    "trend": analyze_trend(close_price, ma5, ma10, ma20),
                    "volume_signal": analyze_volume(
                        float(latest["volume"]) if not _is_nan(latest["volume"]) else None,
                        avg_20_volume
                    ),
                }
            }

        except Exception as e:
            last_error = str(e)
            time.sleep(1)

    return {
        "success": False,
        "error": f"获取行情失败: {last_error}"
    }

def _is_nan(value):
    try:
        return value != value
    except Exception:
        return False