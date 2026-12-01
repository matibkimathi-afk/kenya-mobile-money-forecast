# Kenya Mobile Money: Trends and a 12-Month Forecast

**Kenya now has 97 million registered mobile money accounts and 569,000 agents, yet the cash moving through those agents has stopped growing. What's happening, and what should we expect over the next 12 months?**

This is a time series analysis and forecast built on 19 years of official Central Bank of Kenya data (March 2007 – September 2026), with a dataset ready for a Tableau dashboard.

**[▶ Interactive Tableau dashboard](https://public.tableau.com/app/profile/benson.kimathi/viz/KenyaMobileMoney-TrendsandForecast/KenyaMobileMoneyMoreAgentsLessCashCBKdataMar2007-Sep2026forecasttoSep2027)**

![12-month forecast](reports/figures/06_forecast_value.png)

## Key findings

1. **Cash through agents has plateaued.** The value of agent cash-in/cash-out grew about **16% a year from 2015 to 2022** (KSh 2.8 trillion to 7.9 trillion). Since then the changes have been +0.6% (2023), +9.4% (2024) and **−5.3% (2025)**. These are nominal figures, so the fall in real terms is larger.
2. **The agent squeeze.** Active agents rose **76% since December 2023**, but cash transactions grew only 6.5%. The average agent now handles about **407 cash transactions a month, down from 615 in 2023**, a one-third drop. Agents earn commission per transaction, so this signals pressure on agent income.
3. **Less cash per account.** Cash moved per registered account has fallen to about **KSh 7,500 a month**, while accounts keep growing (+11.5% year on year). A plausible explanation, which this data can't prove on its own: more money now stays digital instead of being cashed out.
4. **December is the only real seasonal peak** (about **+6% per day** above trend). February looks weak in monthly totals (−4%), but per day it is above average (+3%). The "dip" is just a short month.
5. **Forecast:** roughly **flat at about KSh 735 billion a month**, peaking near **KSh 800 billion in December 2026**. That totals about **KSh 9.0 trillion for Oct 2026 – Sep 2027**. By September 2027 the 80% range is **KSh 615–880 billion a month**.

![The squeeze](reports/figures/03_per_agent_per_account.png)

## Forecasting method

| Step | What I did | Why |
|---|---|---|
| Target | Log of value **per day** (and volume per day) | Removes the calendar effect of short and long months; logs keep forecasts positive and growth proportional |
| Training window | January 2015 onwards | The early hyper-growth years (2007–2014) behave differently |
| Known effects | December dummy (festive peak) and a March–June 2020 dummy (COVID shock) | Captures real effects without a full seasonal model |
| Candidates | Naive, seasonal naive, Holt-Winters, seasonal ARIMA, ARIMA + effects | Always compare with simple baselines |
| Testing | **Rolling-origin backtest**: fit up to Sep 2022 / 2023 / 2024 / 2025, forecast the next 12 unseen months each time | The forecasts are scored on months the model hasn't seen |
| Output | 12-month forecast with 80% and 95% ranges | Gives a range of likely outcomes, not just one number |

![Backtest](reports/figures/05_backtest_value.png)

| Model (value) | Average error (MAPE) | Worst period |
|---|---|---|
| **ARIMA (2,1,0) + December & COVID effects** | **4.6%** | 7.2% |
| Naive (last month's daily rate) | 4.8% | 7.2% |
| Seasonal naive (same month last year) | 6.0% | 10.5% |
| Holt-Winters (ETS) | 6.3% | 11.7% |
| SARIMA (1,1,1)(0,1,1)12 | 8.1% | 13.9% |

**The chosen model beats the simple "same as last month" baseline only narrowly.** Once calendar effects are removed, the series behaves almost like a random walk. Trend-based models did *worse* because they carried the old growth into the plateau. The main value of the model is therefore its **uncertainty range**, not a sharper single number. For transaction volume, Holt-Winters scores slightly better (2.8% vs 3.1%). I kept one method for both series so the results are consistent.

## More charts

| | |
|---|---|
| ![Growth](reports/figures/01_growth_accounts_agents.png) | ![Value trend](reports/figures/02_cash_value_trend.png) |
| ![Seasonality](reports/figures/04_seasonality.png) | ![Volume forecast](reports/figures/07_forecast_volume.png) |

## Project structure

```
├── data/
│   ├── cbk_mobile_payments.csv        # CBK monthly data (Mar 2007 – Sep 2026)
│   ├── tableau/mobile_money_tableau.csv  # Ready for Tableau: actuals + forecast + ranges
│   └── README.md                      # Data dictionary, source, known quirks
├── notebooks/mobile_money_analysis.ipynb  # Full analysis with commentary (start here)
├── src/
│   ├── data.py       # Loading + derived indicators
│   ├── forecast.py   # Candidate models, backtests, final forecast
│   ├── plots.py      # Charts
│   └── run.py        # Runs everything: python -m src.run
├── scripts/fetch_cbk.py               # Refresh the data from the CBK website
├── reports/
│   ├── figures/                       # All charts
│   ├── forecast_12_months.csv         # Forecast with 80% / 95% ranges
│   ├── backtest_value_by_origin.csv
│   └── key_numbers.json               # Every figure quoted in this README
└── docs/tableau_dashboard_guide.md    # Step-by-step dashboard build
```

## Run it yourself

```bash
git clone https://github.com/matibkimathi-afk/kenya-mobile-money-forecast.git
cd kenya-mobile-money-forecast
pip install -r requirements-dev.txt

python -m src.run                 # charts, backtests, forecast, Tableau extract (~10 seconds)
python scripts/fetch_cbk.py       # optional: pull the newest months from CBK, then re-run
```

## Limitations

- **Scope:** CBK's table covers **cash deposited or withdrawn at agents**, not all mobile money payments. A move to cashless payments looks like a "decline" here even if mobile money use is rising.
- **Nominal values:** no inflation adjustment yet. Adding KNBS CPI is the next step.
- **No causes modelled:** fee changes, taxes, regulation or new products could break the pattern. The model only extrapolates history.
- **Reporting quirks:** a few months in the CBK table look misreported (documented in `data/README.md`).
- **A short "new normal":** only about 3 years of plateau data exist, so the ranges may be too narrow if the structure is still shifting.

## Tools

Python · pandas · statsmodels (ARIMA, Holt-Winters) · matplotlib · Jupyter · Tableau Public

---

**Benson Mati Kimathi**, Data Analyst · [GitHub](https://github.com/matibkimathi-afk) · See also: [Bank customer churn prediction (live app)](https://kimathi-bank-churn.streamlit.app)

*Data: Central Bank of Kenya, Mobile Payments statistics (public). Analysis and forecasts are the author's own.*
