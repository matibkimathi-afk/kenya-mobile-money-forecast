"""Load the CBK mobile payments data and add derived indicators."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "cbk_mobile_payments.csv"

# Plain-English labels used in charts and the Tableau extract
LABELS = {
    "active_agents": "Active agents",
    "registered_accounts_mn": "Registered mobile money accounts (millions)",
    "agent_cico_volume_mn": "Agent cash-in/cash-out transactions (millions)",
    "agent_cico_value_ksh_bn": "Agent cash-in/cash-out value (KSh billions)",
    "value_per_txn_ksh": "Average value per cash-in/cash-out transaction (KSh)",
    "txn_per_agent": "Cash-in/cash-out transactions per agent per month",
    "value_per_account_ksh": "Cash-in/cash-out value per registered account per month (KSh)",
    "value_per_day_ksh_bn": "Cash-in/cash-out value per day (KSh billions)",
}


def load(path: Path = RAW) -> pd.DataFrame:
    """Monthly CBK series (March 2007 onwards) indexed by month start, plus derived ratios."""
    d = pd.read_csv(path, parse_dates=["date"]).set_index("date").sort_index().asfreq("MS")
    if d.isna().any().any():
        raise ValueError("Gaps in the monthly series - re-run scripts/fetch_cbk.py")
    d["value_per_txn_ksh"] = d["agent_cico_value_ksh_bn"] * 1e9 / (d["agent_cico_volume_mn"] * 1e6)
    d["txn_per_agent"] = d["agent_cico_volume_mn"] * 1e6 / d["active_agents"]
    d["value_per_account_ksh"] = d["agent_cico_value_ksh_bn"] * 1e9 / (d["registered_accounts_mn"] * 1e6)
    d["days_in_month"] = d.index.days_in_month
    d["value_per_day_ksh_bn"] = d["agent_cico_value_ksh_bn"] / d["days_in_month"]
    return d


def yearly(d: pd.DataFrame) -> pd.DataFrame:
    """Calendar-year summary. Stock measures use the December value; flows are summed."""
    y = d.resample("YE").agg({
        "active_agents": "last", "registered_accounts_mn": "last",
        "agent_cico_volume_mn": "sum", "agent_cico_value_ksh_bn": "sum",
        "txn_per_agent": "mean", "value_per_txn_ksh": "mean",
    })
    y["months"] = d["active_agents"].resample("YE").count()
    y.index = y.index.year
    y.index.name = "year"
    return y


def seasonal_index(d: pd.DataFrame, col: str, start="2015", end="2025") -> pd.Series:
    """Average ratio of each calendar month to its centred 12-month moving average."""
    ratio = (d[col] / d[col].rolling(12, center=True).mean()).loc[start:end]
    return ratio.groupby(ratio.index.month).mean()
