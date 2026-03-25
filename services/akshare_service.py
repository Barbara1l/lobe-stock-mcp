from datetime import datetime, timedelta
import time
import akshare as ak
import pandas as pd

from utils.indicators import (
    add_moving_averages,
    calc_price_change_pct,
    analyze_trend,
    analyze_volume,
    calc_support_resistance,
)
from utils.silence import silence_stdio
from utils.symbols import is_stock_code, normalize_stock_code, to_akshare_symbol


def _market_date_range(lookback_days: int = 180) -> tuple[str, str]:
    end = datetime.now()
    start = end - timedelta(days=max(lookback_days, 60))
    return start.strftime("%Y%m%d"), end.strftime("%Y%m%d")


def _normalize_market_df(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    if "turnover_rate" not in df.columns:
        df["turnover_rate"] = pd.NA

    if "date" not in df.columns:
        raise ValueError("missing date column")

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    for column in ["open", "close", "high", "low", "volume", "amount", "turnover_rate"]:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    df = df.dropna(subset=["date", "open", "close", "high", "low"])
    df = df.sort_values("date").reset_index(drop=True)
    return df


def _fetch_market_df_from_sina(symbol: str) -> tuple[pd.DataFrame, dict]:
    start_date, end_date = _market_date_range()
    ak_symbol = to_akshare_symbol(symbol)

    with silence_stdio():
        df = ak.stock_zh_a_daily(
            symbol=ak_symbol,
            start_date=start_date,
            end_date=end_date,
            adjust="qfq",
        )
    if df is None or df.empty:
        raise ValueError("stock_zh_a_daily returned empty data")

    df = df.copy()
    if "date" not in df.columns:
        df = df.reset_index()

    if "turnover" in df.columns:
        df["turnover_rate"] = pd.to_numeric(df["turnover"], errors="coerce") * 100

    df = _normalize_market_df(df)
    return df, {
        "provider": "akshare.stock_zh_a_daily",
        "provider_family": "sina",
        "symbol_used": ak_symbol,
        "date_range": {
            "start": start_date,
            "end": end_date,
        },
        "volume_unit": "shares",
    }


def _fetch_market_df_from_eastmoney(symbol: str) -> tuple[pd.DataFrame, dict]:
    start_date, end_date = _market_date_range()
    with silence_stdio():
        df = ak.stock_zh_a_hist(
            symbol=symbol,
            period="daily",
            start_date=start_date,
            end_date=end_date,
            adjust="qfq",
        )
    if df is None or df.empty:
        raise ValueError("stock_zh_a_hist returned empty data")

    df = df.rename(columns={
        "日期": "date",
        "开盘": "open",
        "收盘": "close",
        "最高": "high",
        "最低": "low",
        "成交量": "volume",
        "成交额": "amount",
        "换手率": "turnover_rate",
    }).copy()

    if "volume" in df.columns:
        df["volume"] = pd.to_numeric(df["volume"], errors="coerce") * 100

    df = _normalize_market_df(df)
    return df, {
        "provider": "akshare.stock_zh_a_hist",
        "provider_family": "eastmoney",
        "symbol_used": symbol,
        "date_range": {
            "start": start_date,
            "end": end_date,
        },
        "volume_unit": "shares",
    }


def _to_float(value, digits: int | None = None):
    if _is_nan(value):
        return None
    result = float(value)
    if digits is not None:
        return round(result, digits)
    return result


def _build_market_context(symbol: str, df: pd.DataFrame, data_source: dict, provider_errors: list[dict]) -> dict:
    if df is None or df.empty:
        return {
            "success": False,
            "error": f"未获取到股票 {symbol} 的行情数据"
        }

    df = add_moving_averages(df)

    latest = df.iloc[-1]
    prev = df.iloc[-2] if len(df) >= 2 else None

    close_price = _to_float(latest["close"])
    prev_close = _to_float(prev["close"]) if prev is not None else None
    ma5 = _to_float(latest["ma5"])
    ma10 = _to_float(latest["ma10"])
    ma20 = _to_float(latest["ma20"])

    avg_20_volume = None
    recent_20 = df.tail(20)
    recent_20_volume = recent_20["volume"].dropna()
    if not recent_20_volume.empty:
        avg_20_volume = float(recent_20_volume.mean())

    sr = calc_support_resistance(df, window=20)

    return {
        "success": True,
        "symbol": symbol,
        "latest_trade_date": latest["date"].strftime("%Y-%m-%d"),
        "market_data": {
            "close": close_price,
            "prev_close": prev_close,
            "change_pct_vs_prev_close": calc_price_change_pct(close_price, prev_close),
            "open": _to_float(latest["open"]),
            "high": _to_float(latest["high"]),
            "low": _to_float(latest["low"]),
            "volume": _to_float(latest["volume"]),
            "volume_unit": data_source.get("volume_unit", "shares"),
            "amount": _to_float(latest["amount"]),
            "amount_currency": "CNY",
            "turnover_rate": _to_float(latest["turnover_rate"], digits=2),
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
                _to_float(latest["volume"]),
                avg_20_volume
            ),
        },
        "data_source": data_source,
        "provider_errors": provider_errors,
    }

def get_stock_market_context(symbol: str) -> dict:
    normalized_symbol = normalize_stock_code(symbol)
    if not is_stock_code(normalized_symbol):
        return {
            "success": False,
            "error": f"无效的股票代码: {symbol}"
        }

    provider_errors = []
    providers = [
        _fetch_market_df_from_sina,
        _fetch_market_df_from_eastmoney,
    ]

    for fetcher in providers:
        try:
            df, data_source = fetcher(normalized_symbol)
            return _build_market_context(
                symbol=normalized_symbol,
                df=df,
                data_source=data_source,
                provider_errors=provider_errors,
            )
        except Exception as exc:
            provider_errors.append({
                "provider": fetcher.__name__,
                "error": str(exc),
            })
            time.sleep(1)

    return {
        "success": False,
        "symbol": normalized_symbol,
        "error": "获取行情失败，所有 AKShare 数据源均不可用",
        "provider_errors": provider_errors,
    }

def _is_nan(value):
    try:
        return value != value
    except Exception:
        return False
