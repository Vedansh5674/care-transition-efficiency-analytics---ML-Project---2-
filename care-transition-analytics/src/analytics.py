"""Small reusable calculations for aggregate dashboard summaries."""

import pandas as pd
import numpy as np
from scipy import stats

INDICATORS = [
    "Children apprehended and placed in CBP custody*",
    "Children in CBP custody",
    "Children transferred out of CBP custody",
    "Children in HHS Care",
    "Children discharged from HHS Care",
]


def observed_date_range(frame: pd.DataFrame) -> tuple[pd.Timestamp, pd.Timestamp]:
    dates = pd.to_datetime(frame["Date"], errors="coerce").dropna()
    if dates.empty:
        raise ValueError("No valid observed dates are available")
    return dates.min(), dates.max()


def latest_value(frame: pd.DataFrame, column: str) -> float:
    """Return the last observed value for a measure, skipping unavailable values."""
    ordered = frame.sort_values("Date")
    values = pd.to_numeric(ordered[column], errors="coerce").dropna()
    return float(values.iloc[-1]) if not values.empty else float("nan")


def filter_dates(frame: pd.DataFrame, start, end) -> pd.DataFrame:
    """Filter observed rows only; never synthesize unreported dates."""
    dates = pd.to_datetime(frame["Date"], errors="coerce")
    start = pd.Timestamp(start)
    end = pd.Timestamp(end)
    return frame.loc[dates.between(start, end)].copy()


def rolling_frame(frame: pd.DataFrame, column: str) -> pd.DataFrame:
    """Rolling statistics over observed rows; no calendar dates are synthesized."""
    out = frame.sort_values("Date")[["Date", column]].copy()
    out["7-observation average"] = out[column].rolling(7, min_periods=3).mean()
    out["30-observation average"] = out[column].rolling(30, min_periods=10).mean()
    return out


def detect_anomalies(frame: pd.DataFrame, column: str, window: int = 15) -> pd.DataFrame:
    """Return observed rows flagged by global IQR, rolling z-score, or rolling MAD."""
    out = frame.sort_values("Date")[["Date", column]].copy()
    values = pd.to_numeric(out[column], errors="coerce")
    q1, q3 = values.quantile([.25, .75]); iqr = q3 - q1
    out["IQR anomaly"] = (values < q1 - 1.5 * iqr) | (values > q3 + 1.5 * iqr)
    prior = values.shift(1)
    mean = prior.rolling(window, min_periods=max(5, window // 2)).mean()
    std = prior.rolling(window, min_periods=max(5, window // 2)).std()
    out["Rolling z-score"] = ((values - mean) / std).abs() > 3
    med = prior.rolling(window, min_periods=max(5, window // 2)).median()
    mad = prior.rolling(window, min_periods=max(5, window // 2)).apply(lambda x: np.median(np.abs(x - np.median(x))), raw=True)
    rz = .6745 * (values - med) / mad.replace(0, np.nan)
    out["Rolling MAD"] = rz.abs() > 3.5
    out["Flag reasons"] = out[["IQR anomaly", "Rolling z-score", "Rolling MAD"]].apply(lambda r: ", ".join(r.index[r]), axis=1)
    return out[out["Flag reasons"].ne("")]


def correlation_results(frame: pd.DataFrame, columns: list[str]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Pairwise Pearson and Spearman correlations with p-values from SciPy."""
    corr = frame[columns].corr(method="pearson")
    pvals = pd.DataFrame(np.nan, index=columns, columns=columns)
    for a in columns:
        for b in columns:
            if a == b:
                pvals.loc[a, b] = 0.0
                continue
            pair = frame[[a,b]].dropna()
            if len(pair) >= 3 and pair[a].nunique() > 1 and pair[b].nunique() > 1:
                pvals.loc[a,b] = stats.pearsonr(pair[a], pair[b]).pvalue
    return corr, pvals


def change_points(frame: pd.DataFrame, column: str, min_segment: int = 12) -> pd.DataFrame:
    """One-break mean-shift scan, selecting maximum reduction in SSE."""
    d = frame[["Date", column]].dropna().sort_values("Date").reset_index(drop=True)
    y = d[column].to_numpy(dtype=float)
    if len(y) < 2 * min_segment: return pd.DataFrame()
    base = ((y-y.mean())**2).sum()
    candidates = []
    for i in range(min_segment, len(y)-min_segment+1):
        left, right = y[:i], y[i:]
        sse = ((left-left.mean())**2).sum()+((right-right.mean())**2).sum()
        candidates.append((base-sse, i))
    gain, i = max(candidates)
    return pd.DataFrame([{"Date": d.loc[i,"Date"], "Before mean": y[:i].mean(), "After mean": y[i:].mean(), "Before n": i, "After n":len(y)-i, "SSE reduction": gain/base if base else 0}])
