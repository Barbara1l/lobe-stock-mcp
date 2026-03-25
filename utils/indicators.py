import pandas as pd

def add_moving_averages(df: pd.DataFrame, windows=(5, 10, 20)):
    df = df.copy()
    for w in windows:
        df[f"ma{w}"] = df["close"].rolling(w).mean()
    return df

def calc_price_change_pct(current, previous):
    if previous in (0, None):
        return None
    try:
        return round((current - previous) / previous * 100, 2)
    except Exception:
        return None

def analyze_trend(latest_close, ma5, ma10, ma20):
    if any(v is None for v in [latest_close, ma5, ma10, ma20]):
        return "趋势数据不足"

    if latest_close > ma5 > ma10 > ma20:
        return "短中期均线多头排列，趋势偏强"
    if latest_close < ma5 < ma10 < ma20:
        return "短中期均线空头排列，趋势偏弱"
    if latest_close > ma20:
        return "股价位于中期均线上方，整体偏强"
    if latest_close < ma20:
        return "股价位于中期均线下方，整体偏弱"
    return "趋势震荡，方向暂不明确"

def analyze_volume(latest_volume, avg_20_volume):
    if latest_volume is None or avg_20_volume in (None, 0):
        return "成交量数据不足"

    ratio = latest_volume / avg_20_volume
    if ratio >= 1.5:
        return f"成交量明显放大，约为20日均量的 {ratio:.2f} 倍"
    if ratio >= 1.1:
        return f"成交量小幅放大，约为20日均量的 {ratio:.2f} 倍"
    if ratio <= 0.7:
        return f"成交量明显缩小，仅为20日均量的 {ratio:.2f} 倍"
    return f"成交量基本平稳，约为20日均量的 {ratio:.2f} 倍"

def calc_support_resistance(df: pd.DataFrame, window=20):
    recent = df.tail(window)
    if recent.empty:
        return {"support": None, "resistance": None}

    support = round(float(recent["low"].min()), 2)
    resistance = round(float(recent["high"].max()), 2)
    return {
        "support": support,
        "resistance": resistance
    }