<div align="center">

# Hotel Booking Demand EDA

**A modular, reproducible Python Exploratory Data Analysis (EDA) pipeline and interactive Streamlit dashboard for the Hotel Booking Demand dataset (`119,390` rows × `32` columns).**

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=flat-square&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-150458?style=flat-square&logo=pandas&logoColor=white)
![Seaborn](https://img.shields.io/badge/Seaborn-Visualization-4C72B0?style=flat-square)
![Plotly](https://img.shields.io/badge/Plotly-Interactive-3F4F75?style=flat-square&logo=plotly&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-Automated%20Tests-0A9EDC?style=flat-square&logo=pytest&logoColor=white)

</div>

---

## Table of Contents
- [Project Overview](#project-overview)
- [Key Analytical Findings](#key-analytical-findings)
- [Visualization Gallery](#visualization-gallery)
- [Technical Architecture](#technical-architecture)
- [Statistical Methods & Data Quality](#statistical-methods--data-quality)
- [Installation & Execution](#installation--execution)
- [Docker & CI Status](#docker--ci-status)
- [Limitations](#limitations)
- [Documentation & Reports](#documentation--reports)

---

## Project Overview
This project performs a structured, non-destructive Exploratory Data Analysis on the **Hotel Booking Demand** dataset (Antonio, Almeida, & Nunes, 2019, *Data in Brief*, 22, 41–49). Built purely with modular Python scripts (`.py`) and a Streamlit dashboard—with **no machine learning models**—it investigates:
1. Booking volume, seasonality, and Year-over-Year (`2015`–`2017`) trends across City and Resort hotels.
2. Cancellation patterns across lead-time cohorts, deposit types, market segments, and guest loyalty.
3. Data quality issues including missing values, exact duplicates, and extreme `adr` outliers.

---

## Key Analytical Findings
*All findings below are associative observations from `outputs/reports/eda_findings_report.md` and `outputs/statistics/`—not causal claims.*

| Area | Key Observation |
| :--- | :--- |
| **Overall Cancellation Rate** | **44,224** of **119,390** bookings (**37.04%**) were canceled. |
| **Hotel Type** | City Hotel accounts for **79,330** bookings (**41.73%** canceled) vs. Resort Hotel **40,060** bookings (**27.76%** canceled). |
| **Seasonality** | Booking volume peaks in **July** (**12,661**) and **August** (**13,877**), and dips in **January** (**5,929**). |
| **Deposit Type** | `Non Refund` bookings show a **99.36%** cancellation rate (**14,587** bookings) vs. `No Deposit` at **28.38%** (**104,641** bookings). |
| **Data Quality & Anomalies** | **31,994** exact duplicate rows (`26.80%`); missing values in `company` (`94.31%`), `agent` (`13.69%`), `country` (`0.41%`), `children` (`0.0034%`); `1` negative `adr` (`-6.38`); `1` extreme `adr` (`5,400.0`). |

---

## Visualization Gallery

<table>
  <tr>
    <td align="center" width="50%">
      <strong>Booking &amp; Cancellation Patterns</strong><br>
      <img src="outputs/visualizations/05_booking_cancellation_patterns.png" alt="Booking and Cancellation Patterns" width="100%"><br>
      <sub>Hotel-type volume and monthly arrival volume vs. cancellation rate.</sub>
    </td>
    <td align="center" width="50%">
      <strong>Cancellation by Segment &amp; Deposit</strong><br>
      <img src="outputs/visualizations/08_cancellation_by_segments_deposit.png" alt="Cancellation by Segment and Deposit" width="100%"><br>
      <sub>Cancellation rates across market segments, deposit types, and customer types.</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <strong>Hotel × Month Cancellation Heatmap</strong><br>
      <img src="outputs/visualizations/11_booking_behavior_heatmap.png" alt="Booking Behavior Heatmap" width="100%"><br>
      <sub>2D cancellation rate (%) heatmap across hotel types and arrival months.</sub>
    </td>
    <td align="center" width="50%">
      <strong>YoY &amp; Lead-Time Cohorts</strong><br>
      <img src="outputs/visualizations/13_yoy_and_lead_time_cohorts.png" alt="YoY and Lead-Time Cohorts" width="100%"><br>
      <sub>Year-over-Year (2015–2017) and lead-time bucket cancellation rates.</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <strong>Monthly Median ADR Trends</strong><br>
      <img src="outputs/visualizations/09_adr_trends_by_hotel_month.png" alt="ADR Trends by Hotel and Month" width="100%"><br>
      <sub>Seasonal median ADR comparison between City and Resort hotels.</sub>
    </td>
    <td align="center" width="50%">
      <strong>Guest Loyalty &amp; Special Requests</strong><br>
      <img src="outputs/visualizations/10_repeat_guest_and_special_requests.png" alt="Repeat Guest and Special Requests" width="100%"><br>
      <sub>Cancellation rates by repeat-guest status and special request count.</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <strong>Correlation Matrix Heatmap</strong><br>
      <img src="outputs/visualizations/04_correlation_heatmap.png" alt="Correlation Heatmap" width="100%"><br>
      <sub>Pearson correlation matrix across numerical booking features.</sub>
    </td>
    <td align="center" width="50%">
      <strong>Lead Time &amp; ADR by Cancellation</strong><br>
      <img src="outputs/visualizations/06_lead_time_adr_by_cancellation.png" alt="Lead Time and ADR by Cancellation" width="100%"><br>
      <sub>Distribution comparison of lead time and ADR (0–500) by cancellation status.</sub>
    </td>
  </tr>
</table>

<details>
<summary><strong>Additional Distributions &amp; Interactive Chart</strong> (click to expand)</summary>

- `outputs/visualizations/01_numerical_histograms.png` — Histograms with KDE for 13 numerical features.
- `outputs/visualizations/02_numerical_boxplots.png` — Boxplots for outlier inspection.
- `outputs/visualizations/03_numerical_pairplot.png` — Pairplot on a deterministic random sample (`n=3000`, `seed=42`).
- `outputs/visualizations/12_stay_duration_and_lead_time_by_hotel.png` — Stay duration (`<=14` nights) and lead time by hotel.
- **Interactive Plotly Chart:** [07_monthly_bookings_interactive.html](outputs/visualizations/07_monthly_bookings_interactive.html)

</details>

---

## Technical Architecture

```mermaid
flowchart LR
    A["Raw CSV (hotel_bookings.csv)"] --> B["data_loader.py"]
    B --> C["data_quality.py"]
    B --> D["statistics_analyzer.py &amp; advanced_statistics.py"]
    B --> E["eda_analyzer.py (Patterns &amp; YoY Cohorts)"]
    D --> F["visualizer.py (13 Charts)"]
    E --> F
    C --> G["report_generator.py (4 Markdown Reports)"]
    D --> G
    E --> G
```

<details>
<summary><strong>Project Directory Structure</strong> (click to expand)</summary>

```text
hotel-booking-eda/
├── .github/workflows/ci.yml
├── config/settings.py
├── dashboard/app.py          # Interactive Streamlit dashboard
├── data/
│   ├── raw/                  # Unmodified hotel_bookings.csv (~16.07 MB, gitignored)
│   └── processed/
├── docs/                     # Verification, history & readiness docs
├── logs/                     # Pipeline execution logs
├── outputs/
│   ├── quality/              # 5 data quality CSVs
│   ├── reports/              # 4 Markdown reports
│   ├── statistics/           # Descriptive, advanced stats, YoY, & performance CSVs
│   └── visualizations/       # 12 PNGs & 1 interactive Plotly HTML
├── src/                      # Modular Python pipeline
├── tests/                    # 25 automated pytest unit tests
├── Dockerfile
├── .dockerignore
├── .gitignore
├── README.md
└── requirements.txt
```

</details>

---

## Statistical Methods & Data Quality
- **Data Quality (`src/data_quality.py`):** Schema validation (32 columns), missing-value audit, exact duplicate audit (`31,994` rows retained), and 18 domain invalid-value checks.
- **Descriptive & Advanced Statistics (`src/statistics_analyzer.py`, `src/advanced_statistics.py`):** Skewness/kurtosis, IQR outlier bounds, Chi-square + Cramér's V, Mann-Whitney U (rank-biserial *r*), Kruskal-Wallis H (epsilon-squared), Benjamini-Hochberg FDR correction, and Pearson/Spearman correlations.
- **Performance (`src/main.py`):** Stage-level `time.perf_counter()` timing saved to `outputs/statistics/performance_metrics.csv`.

---

## Installation & Execution

### Windows (PowerShell)
```powershell
cd C:\Users\Legion\Desktop\hotel-booking-eda
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 1. Run the complete EDA pipeline
.\venv\Scripts\python.exe -m src.main

# 2. Launch the interactive Streamlit dashboard
.\venv\Scripts\streamlit.exe run dashboard\app.py

# 3. Run the automated test suite (25 tests)
.\venv\Scripts\python.exe -m pytest -v
```

---

## Docker & CI Status
- **Docker:** `Dockerfile` and `.dockerignore` are included; local container build/run is **unverified** (Docker is not installed on this Windows machine).
- **GitHub Actions CI:** `.github/workflows/ci.yml` runs `python -m pytest -v` on `ubuntu-latest` (Python 3.13); remote execution is **unverified** (no GitHub remote configured).

---

## Actionable Business Recommendations
*Grounded in observed associative patterns (non-causal):*
1. **Lead-Time Overbooking Buffers:** Bookings made `31–90+` days in advance show substantially higher cancellation rates; revenue management should apply tiered overbooking buffers by lead-time cohort.
2. **Deposit & Segment Policy Review:** `Non Refund` bookings (`99.36%` canceled) and `Online TA` / `Groups` segments warrant targeted confirmation reminders or staged deposit policies.
3. **Engagement via Special Requests:** Bookings with `0` special requests cancel at higher rates than those with `1+` requests; proactive pre-arrival engagement (room preferences, check-in options) may help identify committed guests.

---

## Limitations
- Correlations and statistical tests are associative only (no causal claims).
- `adr` represents recorded Average Daily Rate and cannot be equated to actual realized hotel revenue.
- Raw dataset (`~16.07 MB`) is excluded from Git via `.gitignore` and must be downloaded from the documented source URL.

---

## Documentation & Reports
- **Project Docs:** [Dataset Verification](docs/dataset_verification.md) · [Development History](docs/development_history.md) · [Production Readiness Report](docs/production_readiness_report.md)
- **Analytical Reports:** [EDA Findings Report](outputs/reports/eda_findings_report.md) · [Data Quality Report](outputs/reports/data_quality_report.md) · [Advanced Statistical Report](outputs/reports/advanced_statistical_report.md) · [Performance Report](outputs/reports/performance_report.md)
