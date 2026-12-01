# Building the Tableau Public dashboard

This guide builds a one-page dashboard from `data/tableau/mobile_money_tableau.csv`. It takes about 45–60 minutes the first time.

**Dashboard layout**

```
┌──────────────────────────────────────────────────────────────┐
│ Kenya Mobile Money — agent cash-in/cash-out                  │
│ [KPI: value latest month] [KPI: YoY %] [KPI: agents] [KPI: accounts] │
├───────────────────────────────────┬──────────────────────────┤
│ 1. Value + 12-month forecast      │ 2. Transactions per agent│
│    (actual, forecast, 80% range)  │    (the squeeze)         │
├───────────────────────────────────┼──────────────────────────┤
│ 3. Seasonality: value per day     │ 4. Accounts vs agents    │
│    by month                       │    growth                │
└───────────────────────────────────┴──────────────────────────┘
  Filter: Year (range)    Source: Central Bank of Kenya
```

---

## 0. Set up (one time)

1. Create a free account at **https://public.tableau.com** → *Sign Up*.
2. Either download **Tableau Public** (the free desktop app) or use **Create → Web Authoring** in the browser. The steps below work in both.

## 1. Connect the data

1. *Connect → Text file* → choose `mobile_money_tableau.csv`.
2. On the Data Source tab, check the types (click the icon above each column):
   - `date` → **Date**
   - `year`, `month` → **Number (whole)**, then right-click → *Convert to Dimension*
   - `row_type`, `month_name` → **String**
   - everything else → **Number (decimal)**
3. Click **Sheet 1** to start building.

> Each row is one month. Rows with `row_type = Actual` hold the CBK figures. The 12 rows with `row_type = Forecast` hold only the forecast columns. September 2026 (the last actual month) also holds a forecast value, so the forecast line joins the actual line without a gap.

## 2. Calculated fields

Create these with *Analysis → Create Calculated Field*:

| Name | Formula |
|---|---|
| `Value (actual)` | `[agent_cico_value_ksh_bn]` |
| `Value YoY %` | `([agent_cico_value_ksh_bn] / LOOKUP(SUM([agent_cico_value_ksh_bn]), -12) - 1)` — set *Compute using: date* and format as percentage |
| `Is latest month` | `[date] = {MAX(IF [row_type] = "Actual" THEN [date] END)}` |

## 3. Sheet "Forecast": value with 12-month forecast

1. Drag `date` to **Columns**, then right-click it and choose **Month (continuous, green)**: *Month* with the year, e.g. "May 2015".
2. Drag `Value (actual)` to **Rows**.
3. Drag `value_ksh_bn_forecast`, `value_ksh_bn_lower_80` and `value_ksh_bn_upper_80` onto the same axis (drop them on the y-axis when you see the two-ruler icon). Tableau switches to **Measure Values**.
4. Drag **Measure Names** to **Color**. Set the colours to:
   - actual = dark grey
   - forecast = blue
   - lower/upper 80 = light blue
5. Click the lower/upper lines in the legend → *Format* → dashed line, thinner.
6. Filter `date` to **2022 onwards** so the forecast is readable (drag `date` to Filters → *Range of dates*).
7. Title: **"Cash through agents: flat, with a widening range of outcomes"**.

*Optional, more advanced:* shade the 80% range instead of showing two lines. Put `value_ksh_bn_lower_80` on a second axis as an **Area** mark, use `upper − lower` as a stacked area, and set the bottom area to transparent. Synchronise the axes.

## 4. Sheet "Squeeze": transactions per agent

1. `date` (continuous month) → **Columns**; `txn_per_agent` → **Rows**.
2. Filter `row_type` = **Actual**, and `date` from **2015**.
3. Add a 12-month average: right-click `txn_per_agent` on Rows → *Quick Table Calculation → Moving Average*, then *Edit* → previous **11** values, include current.
4. Title: **"Each agent handles a third fewer cash transactions than in 2023"**.

## 5. Sheet "Seasonality": value per day by month

1. `month_name` → **Columns**. Sort it by `month` (right-click → *Sort* → *Field* → `month` → ascending).
2. `value_per_day_ksh_bn` → **Rows**, aggregated as **Average**.
3. Filter `year` 2015–2025 and `row_type` = Actual.
4. Bar chart. Highlight December: drag a calculated field `[month] = 12` to **Color** (True = orange, False = blue).
5. Title: **"December is the real peak (value per day)"**.

> Using value *per day* stops February looking weak just because it is short. This is the same point the notebook makes.

## 6. Sheet "Growth": accounts and agents

Make two small charts rather than one chart with two axes, which is easy to misread:
1. `date` → Columns; `registered_accounts_mn` → Rows (blue line).
2. Duplicate the sheet and swap in `active_agents` (green line).
3. Filter `row_type` = Actual.

## 7. KPI tiles

For each KPI make a sheet with the measure on **Text**, and filter `Is latest month` = **True**:
- `agent_cico_value_ksh_bn` → format `KSh #,##0 "bn"`
- `Value YoY %` (needs all rows in the view for LOOKUP. Instead of filtering, use `LAST() = 0` as a table-calculation filter.)
- `active_agents` → `#,##0`
- `registered_accounts_mn` → `0.0 "M"`

Make the text large (28 pt) and add a small label above each.

## 8. Assemble the dashboard

1. *Dashboard → New Dashboard*. Size: **Automatic** or **1200 × 900**.
2. Add a **Text** object at the top with the title and the subtitle *"Agent cash-in/cash-out, Central Bank of Kenya data, forecast to Sep 2027"*.
3. Drag the KPI sheets into a horizontal container, then lay out the four charts in a 2 × 2 grid.
4. Show the `year` filter from one chart → *Apply to worksheets → All using this data source*.
5. Add a footer text: *"Source: Central Bank of Kenya Mobile Payments statistics. Values are nominal KSh. Forecast: ARIMA model on log value per day; see GitHub for method."* plus your GitHub link.

## 9. Publish

1. *File → Save to Tableau Public*, named **"Kenya Mobile Money – Trends and Forecast"**.
2. On your Tableau Public profile, open the viz → *Edit details* → add a description and the GitHub repo link.
3. Copy the share link and paste it into this repo's README, replacing the line `Tableau dashboard: link coming soon`.

## Style tips

- Use one colour per measure, consistently across sheets (value = blue, agents = green).
- Use light gridlines and remove chart borders: *Format → Borders / Lines*.
- Put the insight in each chart title, not just a label: "Each agent handles a third fewer…" beats "Transactions per agent".
