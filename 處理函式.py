import pandas as pd

COL = "血糖"
TIME_COL = "時間"


def tir(frame, low=70, high=180):
    """回傳血糖在 low-high（含兩端）之間的百分比，取到小數第一位。"""
    if frame is None or len(frame) == 0:
        return None
    g = pd.to_numeric(frame[COL], errors="coerce").dropna()
    if len(g) == 0:
        return None
    return round(float(g.between(low, high, inclusive="both").mean() * 100), 1)


def split_day_night(frame, time_col=TIME_COL, night_hours=(0, 1, 2, 3, 4, 5)):
    """依小時拆成夜間與白天，並回傳排除筆數（缺時間或非數值血糖）。"""
    if frame is None or len(frame) == 0:
        return frame, frame, 0

    total = len(frame)
    work = frame.copy()
    work[time_col] = pd.to_datetime(work[time_col], errors="coerce")
    work[COL] = pd.to_numeric(work[COL], errors="coerce")

    valid = work.dropna(subset=[time_col, COL]).copy()
    excluded = total - len(valid)

    is_night = valid[time_col].dt.hour.isin(night_hours)
    return valid[is_night].copy(), valid[~is_night].copy(), excluded


def summarize_period(frame, low=70, high=180):
    """算單一時段的筆數、平均、標準差、低/中/高血糖比例與加總檢核。"""
    if frame is None or len(frame) == 0:
        return {
            "count": 0,
            "mean": None,
            "std": None,
            "low_pct": None,
            "tir_pct": None,
            "high_pct": None,
            "sum_check": None,
        }

    g = pd.to_numeric(frame[COL], errors="coerce").dropna()
    n = len(g)
    if n == 0:
        return {
            "count": 0,
            "mean": None,
            "std": None,
            "low_pct": None,
            "tir_pct": None,
            "high_pct": None,
            "sum_check": None,
        }

    low_pct = round(float((g < low).mean() * 100), 1)
    tir_pct = round(float((g.between(low, high, inclusive="both")).mean() * 100), 1)
    high_pct = round(float((g > high).mean() * 100), 1)

    return {
        "count": n,
        "mean": round(float(g.mean()), 1),
        "std": round(float(g.std(ddof=1)), 1) if n > 1 else 0.0,
        "low_pct": low_pct,
        "tir_pct": tir_pct,
        "high_pct": high_pct,
        "sum_check": round(low_pct + tir_pct + high_pct, 1),
    }
