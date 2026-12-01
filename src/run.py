"""Run the full analysis: charts, backtests, forecasts, Tableau extract and key numbers.

    python -m src.run
"""
from __future__ import annotations

import json

import pandas as pd

from . import forecast as F
from . import plots as P
from .data import ROOT, load, seasonal_index, yearly

FIG = ROOT / "reports" / "figures"
REP = ROOT / "reports"
TAB = ROOT / "data" / "tableau"


def build_tableau_extract(d: pd.DataFrame, fc_val: pd.DataFrame, fc_vol: pd.DataFrame) -> pd.DataFrame:
    """One wide monthly table: actual rows (2007 onwards) followed by 12 forecast rows."""
    act = d.drop(columns=["days_in_month"]).copy()
    act["row_type"] = "Actual"
    fut = pd.DataFrame(index=fc_val.index)
    fut["row_type"] = "Forecast"
    for src, prefix in [(fc_val, "value_ksh_bn"), (fc_vol, "volume_mn")]:
        for c in src.columns:
            fut[f"{prefix}_{c}"] = src[c]
    out = pd.concat([act, fut]).sort_index()
    out.index.name = "date"
    out["active_agents"] = out["active_agents"].astype("Int64")
    out.insert(0, "year", out.index.year)
    out.insert(1, "month", out.index.month)
    out.insert(2, "month_name", out.index.strftime("%b"))
    # Line that joins the last actual month to the forecast, so Tableau draws a continuous line
    last = d.index[-1]
    out.loc[last, "value_ksh_bn_forecast"] = d.loc[last, "agent_cico_value_ksh_bn"]
    out.loc[last, "volume_mn_forecast"] = d.loc[last, "agent_cico_volume_mn"]
    return out.round(4)


def main() -> dict:
    for p in (FIG, TAB):
        p.mkdir(parents=True, exist_ok=True)
    d = load()
    last = d.index[-1]
    y = yearly(d)

    # ---------------- descriptive charts
    P.growth(d, FIG / "01_growth_accounts_agents.png")
    P.value_trend(d, FIG / "02_cash_value_trend.png")
    P.squeeze(d, FIG / "03_per_agent_per_account.png")
    si_total = seasonal_index(d, "agent_cico_value_ksh_bn")
    si_day = seasonal_index(d, "value_per_day_ksh_bn")
    P.seasonality(si_total, si_day, FIG / "04_seasonality.png")

    # ---------------- backtests
    bt_val, bt_val_detail = F.backtest(d["agent_cico_value_ksh_bn"])
    bt_vol, _ = F.backtest(d["agent_cico_volume_mn"])
    P.backtest_bars(bt_val, F.CHOSEN, FIG / "05_backtest_value.png")
    bt_val_detail.to_csv(REP / "backtest_value_by_origin.csv", index=False)

    # ---------------- forecasts
    fc_val = F.final_forecast(d["agent_cico_value_ksh_bn"])
    fc_vol = F.final_forecast(d["agent_cico_volume_mn"])
    P.fan(d["agent_cico_value_ksh_bn"], fc_val,
          f"Agent cash-in/cash-out value: 12-month forecast to {fc_val.index[-1]:%b %Y}",
          "KSh billions per month", FIG / "06_forecast_value.png")
    P.fan(d["agent_cico_volume_mn"], fc_vol,
          f"Agent cash-in/cash-out transactions: 12-month forecast to {fc_vol.index[-1]:%b %Y}",
          "Millions per month", FIG / "07_forecast_volume.png")
    fc = fc_val.add_prefix("value_ksh_bn_").join(fc_vol.add_prefix("volume_mn_")).round(2)
    fc.to_csv(REP / "forecast_12_months.csv")

    # ---------------- Tableau extract
    build_tableau_extract(d, fc_val, fc_vol).to_csv(TAB / "mobile_money_tableau.csv")

    # ---------------- key numbers (used in README)
    prev12 = d["agent_cico_value_ksh_bn"].iloc[-12:].sum()
    prev12_vol = d["agent_cico_volume_mn"].iloc[-12:].sum()
    yoy = lambda col: (d[col].iloc[-1] / d[col].iloc[-13] - 1) * 100
    dec23 = pd.Timestamp("2023-12-01")
    k = {
        "latest_month": f"{last:%B %Y}",
        "latest": {c: float(d[c].iloc[-1]) for c in ["active_agents", "registered_accounts_mn",
                                                      "agent_cico_volume_mn", "agent_cico_value_ksh_bn",
                                                      "txn_per_agent", "value_per_txn_ksh"]},
        "yoy_pct": {c: round(yoy(c), 1) for c in ["active_agents", "registered_accounts_mn",
                                                  "agent_cico_volume_mn", "agent_cico_value_ksh_bn"]},
        "annual_value_ksh_bn": {int(i): round(v, 1) for i, v in y["agent_cico_value_ksh_bn"].items() if y.loc[i, "months"] == 12},
        "agents_growth_since_dec2023_pct": round((d.loc[last, "active_agents"] / d.loc[dec23, "active_agents"] - 1) * 100, 1),
        "txn_per_agent_2023_avg": round(d.loc["2023", "txn_per_agent"].mean(), 0),
        "txn_per_agent_last12_avg": round(d["txn_per_agent"].iloc[-12:].mean(), 0),
        "seasonal_index_total": {int(m): round((v - 1) * 100, 1) for m, v in si_total.items()},
        "seasonal_index_per_day": {int(m): round((v - 1) * 100, 1) for m, v in si_day.items()},
        "backtest_value": bt_val.reset_index().to_dict(orient="records"),
        "backtest_volume": bt_vol.reset_index().to_dict(orient="records"),
        "forecast": {
            "period": f"{fc_val.index[0]:%b %Y} - {fc_val.index[-1]:%b %Y}",
            "value_total_ksh_bn": round(fc_val["forecast"].sum(), 1),
            "value_prev12_ksh_bn": round(prev12, 1),
            "value_change_pct": round((fc_val["forecast"].sum() / prev12 - 1) * 100, 1),
            "volume_total_mn": round(fc_vol["forecast"].sum(), 1),
            "volume_prev12_mn": round(prev12_vol, 1),
            "volume_change_pct": round((fc_vol["forecast"].sum() / prev12_vol - 1) * 100, 1),
            "value_last_month_80": [round(fc_val["lower_80"].iloc[-1], 1), round(fc_val["upper_80"].iloc[-1], 1)],
            "value_last_month_95": [round(fc_val["lower_95"].iloc[-1], 1), round(fc_val["upper_95"].iloc[-1], 1)],
            "value_last_month_point": round(fc_val["forecast"].iloc[-1], 1),
            "value_dec_point": round(fc_val.loc[fc_val.index.month == 12, "forecast"].iloc[0], 1),
        },
    }
    (REP / "key_numbers.json").write_text(json.dumps(k, indent=2))
    print(json.dumps(k, indent=2))
    return k


if __name__ == "__main__":
    main()
