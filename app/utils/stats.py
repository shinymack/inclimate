import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.tsa.stl._stl import STL


def rolling_mean(series: pd.Series, window: int = 10) -> pd.Series:
    return series.rolling(window=window, min_periods=window // 2).mean()


def compute_ols(years: np.ndarray, values: np.ndarray):
    mask = ~np.isnan(values)
    if mask.sum() < 5:
        return float("nan"), float("nan"), float("nan")
    slope, intercept, r, *_ = stats.linregress(years[mask], values[mask])
    return slope, intercept, r ** 2


def bootstrap_ci(residuals, projection, n_boot=1000, confidence=0.95):
    alpha = 1 - confidence
    samples = np.array([
        projection + np.random.choice(residuals, size=len(projection), replace=True)
        for _ in range(n_boot)
    ])
    lower = np.percentile(samples, 100 * (alpha / 2), axis=0)
    upper = np.percentile(samples, 100 * (1 - alpha / 2), axis=0)
    return lower, upper


def decompose_daily(series: pd.Series, period: int = 365):
    """
    Proper iterative STL decomposition (robust=True handles outlier heat spikes).
    Requires DatetimeIndex, no missing dates, length >= 2 * period.
    Returns STLFit with .trend, .seasonal, .resid attributes.
    """
    return STL(series, period=period, robust=True).fit()
