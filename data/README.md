# Data

## `cbk_mobile_payments.csv`
Monthly mobile payments statistics published by the **Central Bank of Kenya**:
https://www.centralbank.go.ke/national-payments-system/mobile-payments/

Coverage: March 2007 to September 2026 (235 months). Collected 1 December 2026. Refresh with `python scripts/fetch_cbk.py`.

| Column | CBK name | Unit |
|---|---|---|
| `date` | Year + Month | first day of the month |
| `active_agents` | Active Agents | count |
| `registered_accounts_mn` | Total Registered Mobile Money Accounts | millions |
| `agent_cico_volume_mn` | Total Agent Cash in Cash Out (Volume) | millions of transactions |
| `agent_cico_value_ksh_bn` | Total Agent Cash in Cash Out (Value) | KSh billions, nominal |

**Scope:** the volume and value columns count cash deposited or withdrawn at agents, not every mobile money payment.

**Known quirks** (kept as published): registered accounts dip sharply for one month in Jan 2019 and Jun 2019. Active agents jump 22.5% in Mar 2026, then fall 12% in Apr 2026.

## `tableau/mobile_money_tableau.csv`
Used by the published dashboard: https://public.tableau.com/app/profile/benson.kimathi/viz/KenyaMobileMoney-TrendsandForecast/KenyaMobileMoneyMoreAgentsLessCashCBKdataMar2007-Sep2026forecasttoSep2027

Built by `python -m src.run`. One row per month: the CBK columns, derived ratios (`value_per_txn_ksh`, `txn_per_agent`, `value_per_account_ksh`, `value_per_day_ksh_bn`), and, for the 12 forecast months, the forecast with 80% and 95% ranges for value and volume. `row_type` is `Actual` or `Forecast`.
