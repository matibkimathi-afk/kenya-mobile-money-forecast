"""Forecasting: rolling-origin backtests and the final 12-month forecast.

Approach
--------
* Model the log of value (or volume) PER DAY. Dividing by days in the month removes the
  calendar effect (February looks weak only because it is short); the log makes growth
  multiplicative and keeps forecasts positive.
* Exogenous dummies: December (festive-season spike) and March-June 2020 (COVID shock).
* Candidates are compared on 4 rolling origins, each forecasting the next 12 months.
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.statespace.sarimax import SARIMAX

H = 12
TRAIN_START = "2015-01-01"
ORIGINS = pd.to_datetime(["2022-09-01", "2023-09-01", "2024-09-01", "2025-09-01"])


def exog(idx: pd.DatetimeIndex) -> pd.DataFrame:
    return pd.DataFrame({
        "december": (idx.month == 12).astype(float),
        "covid_shock": ((idx >= "2020-03-01") & (idx <= "2020-06-01")).astype(float),
    }, index=idx)


def to_log_per_day(s: pd.Series) -> pd.Series:
    return np.log(s / s.index.days_in_month.values)


def from_log_per_day(x, idx: pd.DatetimeIndex) -> np.ndarray:
    return np.exp(np.asarray(x)) * idx.days_in_month.values


def future_index(last: pd.Timestamp, h: int = H) -> pd.DatetimeIndex:
    return pd.date_range(last + pd.offsets.MonthBegin(1), periods=h, freq="MS")


# --------------------------------------------------------------- candidate models
def _naive(y, idx):            # next months = last month's daily rate
    return np.repeat(y.iloc[-1], len(idx))


def _seasonal_naive(y, idx):   # same daily rate as the same month last year
    return np.array([y.loc[t - pd.DateOffset(years=1)] for t in idx])


def _ets(y, idx):              # Holt-Winters, damped trend + additive seasonality on log scale
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m = ExponentialSmoothing(y, trend="add", damped_trend=True, seasonal="add",
                                 seasonal_periods=12).fit()
    return m.forecast(len(idx)).values


def _sarima(order, seasonal_order=(0, 0, 0, 0)):
    def f(y, idx):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            m = SARIMAX(y, exog=exog(y.index), order=order, seasonal_order=seasonal_order).fit(disp=False)
        return m.forecast(len(idx), exog=exog(idx)).values
    return f


CANDIDATES = {
    "Naive (last month's daily rate)": _naive,
    "Seasonal naive (same month last year)": _seasonal_naive,
    "Holt-Winters (ETS)": _ets,
    "SARIMA (1,1,1)(0,1,1)12": _sarima((1, 1, 1), (0, 1, 1, 12)),
    "ARIMA (2,1,0) + December & COVID effects": _sarima((2, 1, 0)),
}
CHOSEN = "ARIMA (2,1,0) + December & COVID effects"
CHOSEN_ORDER = (2, 1, 0)


def backtest(s: pd.Series) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (summary by model, per-origin errors). Error = MAPE over the 12 months."""
    y_all = to_log_per_day(s.loc[TRAIN_START:])
    rows = []
    for name, fn in CANDIDATES.items():
        for org in ORIGINS:
            idx = future_index(org)
            if idx[-1] > s.index[-1]:
                continue
            pred = from_log_per_day(fn(y_all.loc[:org], idx), idx)
            act = s.reindex(idx).values
            rows.append({"model": name, "origin": org.strftime("%b %Y"),
                         "mape": float(np.mean(np.abs(pred - act) / act) * 100)})
    detail = pd.DataFrame(rows)
    summary = (detail.groupby("model")["mape"].agg(["mean", "max"])
               .rename(columns={"mean": "Average error (MAPE %)", "max": "Worst origin (MAPE %)"})
               .sort_values("Average error (MAPE %)").round(2))
    return summary, detail


def final_forecast(s: pd.Series, h: int = H) -> pd.DataFrame:
    """Fit the chosen model on all data from TRAIN_START and forecast h months with 80%/95% intervals."""
    y = to_log_per_day(s.loc[TRAIN_START:])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m = SARIMAX(y, exog=exog(y.index), order=CHOSEN_ORDER).fit(disp=False)
    idx = future_index(s.index[-1], h)
    fc = m.get_forecast(h, exog=exog(idx))
    out = pd.DataFrame({"forecast": from_log_per_day(fc.predicted_mean, idx)}, index=idx)
    for level, alpha in [(80, 0.20), (95, 0.05)]:
        ci = fc.conf_int(alpha=alpha)
        out[f"lower_{level}"] = from_log_per_day(ci.iloc[:, 0], idx)
        out[f"upper_{level}"] = from_log_per_day(ci.iloc[:, 1], idx)
    out.index.name = "date"
    return out
