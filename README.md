# PharmaPulse Analytics — Field Force Performance & Territory Intelligence

A self-contained analytics pipeline simulating the core work of a pharma **Field Excellence Operations** team — tracking rep performance, call activity, and target attainment across regions — using SQL, Python (pandas), and data-driven product thinking.

Built on a real pharmaceutical sales dataset (Gottlieb-Cruickshank), with a synthetic target/quota layer and deliberately injected data-quality issues.

---

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the full pipeline (< 60 seconds)
python run_pipeline.py
```

That's it. The pipeline generates the SQLite database, runs all SQL queries, performs analysis, creates charts, and writes the summary report — all in one command.

---

## What This Project Does

| Step | What Happens | Output |
|------|-------------|--------|
| **Data Prep** | Loads 254K-row pharma CSV → normalizes into 4 relational tables → injects data-quality issues → loads into SQLite | `field_ops.db` |
| **SQL Queries** | 5 standalone queries: attainment %, activity volume, variance flags, region roll-ups, data quality checks | Executed by analysis layer |
| **Analysis** | 3-month rolling attainment, activity–sales correlation, IQR outlier detection | `output/*.csv` |
| **Visualizations** | 3 publication-quality charts (bar, line, scatter) | `output/*.png` |
| **Summary** | Auto-generated 1-page findings report with actual numbers | `output/summary.md` |

---

## Project Structure

```
├── README.md                  ← You are here
├── requirements.txt           ← Python dependencies (pandas, numpy, matplotlib, seaborn, sqlalchemy)
├── run_pipeline.py            ← Single entry point — runs everything
├── data_preparation.py        ← FR1/FR2: Load CSV → normalize → SQLite
├── analysis.py                ← FR4: Rolling avg, correlation, outlier detection
├── visualizations.py          ← FR5: 3 publication-quality charts
├── summary_generator.py       ← FR6: Auto-generated findings report
├── pharma-data.csv            ← Source dataset (254K rows, Gottlieb-Cruickshank)
├── sql/
│   ├── schema.sql             ← DDL for all 4 tables
│   ├── q1_target_attainment.sql  ← Attainment % per rep per month
│   ├── q2_activity_volume.sql    ← Visit/transaction count per rep per month
│   ├── q3_variance_flag.sql      ← Flag reps deviating from team average
│   ├── q4_region_rollup.sql      ← Team-level monthly aggregates
│   └── q5_data_quality.sql       ← NULL/duplicate/orphan FK checks
├── output/                    ← Generated outputs (created by pipeline)
│   ├── rolling_attainment.csv
│   ├── activity_sales_corr.csv
│   ├── outliers.csv
│   ├── data_quality_report.csv
│   ├── attainment_by_region.png
│   ├── attainment_trend.png
│   ├── activity_vs_sales.png
│   └── summary.md
└── field_ops.db               ← SQLite database (created by pipeline)
```

---

## Schema

```
┌──────────┐       ┌──────────┐       ┌──────────┐       ┌──────────┐
│   reps   │       │ targets  │       │ activity │       │  sales   │
├──────────┤       ├──────────┤       ├──────────┤       ├──────────┤
│ rep_id   │◄──┐   │ rep_id   │──►FK  │ rep_id   │──►FK  │ rep_id   │──►FK
│ name     │   │   │ month    │       │ visit_   │       │ month    │
│ manager  │   │   │ sales_   │       │   date   │       │ actual_  │
│ sales_   │   │   │  target  │       │ customer │       │  sales   │
│  team    │   │   └──────────┘       │ channel  │       │ total_   │
└──────────┘   │                      │ sub_chan  │       │  quantity│
               │                      │ product  │       │ num_txns │
               │                      │ prod_cls │       └──────────┘
               │                      └──────────┘
               └── Primary Key
```

**Data source:** Gottlieb-Cruickshank pharmaceutical dataset (public, CC0 license). Sales targets are derived from historical performance with controlled noise.

---

## SQL Queries Explained

| Query | Business Question | Key Technique |
|-------|-------------------|---------------|
| `q1_target_attainment` | Are reps hitting their sales targets? | JOIN + division with NULLIF guard |
| `q2_activity_volume` | How many customer visits per rep per month? | GROUP BY + COUNT DISTINCT |
| `q3_variance_flag` | Which reps are outliers vs. their team? | CTE chain + z-score computation |
| `q4_region_rollup` | How are teams performing overall? | Multi-table JOIN + aggregate |
| `q5_data_quality` | Is the data clean enough to trust? | UNION ALL of validation checks |

---

## Python Analysis

| Analysis | Method | Why It Matters |
|----------|--------|----------------|
| **Rolling attainment** | `pandas.rolling(3).mean()` | Smooths monthly noise; reveals true performance trends |
| **Activity–sales correlation** | Pearson r + scatter plot | Tests whether more visits → more sales (call plan ROI) |
| **Outlier detection** | IQR method (1.5×IQR) | Flags reps who need coaching or recognition |
| **Data quality audit** | SQL checks on nulls, dupes, orphans | Validates data before reporting to stakeholders |

---

## Design Decisions

1. **SQLite over Postgres/cloud** — Zero setup, single-file database, runs anywhere. Mirrors the "quick analysis on a laptop" reality of many ops teams.
2. **Derived targets (not random)** — Targets are computed from each rep's own historical average ± noise. This creates realistic attainment distributions where some reps are naturally above/below.
3. **Deliberate data-quality issues** — Injected nulls, duplicates, and orphaned FKs give the data-quality SQL query something real to catch. This mirrors real-world data problems.
4. **Pure scripts (not notebook)** — Easier to version-control, review, and run end-to-end. Every file has `if __name__ == '__main__':` for standalone testing.

---

## Interview Talking Points / JD Mapping

| JD Accountability | How This Project Addresses It |
|-------------------|-------------------------------|
| Dashboards/reports for HQ & field forces | Charts in `output/` mirror attainment/activity reporting |
| Perform analytics (trend, variance) | Rolling averages + variance-flag query (q3, analysis.py) |
| Automated data validation & quality checks | `q5_data_quality.sql` on deliberately dirty data |
| Support process documentation | This README + `output/summary.md` function as the report artifact |
| Leveraging technology/AI for automation | Automated, script-driven pipeline vs. manual spreadsheet analysis |

**Suggested framing:**
> *"I don't have field-ops or pharma experience, so I took a real pharmaceutical sales dataset and built a simulated reporting pipeline that mirrors what a field excellence team tracks — attainment, activity, variance, and data quality — using SQL and Python analytics."*

---

## Requirements

- Python 3.8+
- Dependencies: `pandas`, `numpy`, `matplotlib`, `seaborn`, `sqlalchemy`
- No cloud services, API keys, or paid tools required

---

## License

This project uses the Gottlieb-Cruickshank pharmaceutical dataset (CC0 / public domain). All analysis code is original work.
