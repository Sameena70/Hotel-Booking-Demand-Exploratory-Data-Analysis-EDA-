# Development History — Hotel Booking Demand EDA (`hotel-booking-eda`)

## 1. Project Initialization & Environment (Phases 1–2)
- Built from scratch at `C:\Users\Legion\Desktop\hotel-booking-eda` using Python 3.13.2 in a dedicated virtual environment (`venv/`).
- Dependencies pinned in `requirements.txt`: `pandas`, `numpy`, `matplotlib`, `seaborn`, `plotly`, `scipy`, `pytest`, `tabulate`.
- Local Git repository initialized with `.gitignore` excluding `venv/`, `__pycache__/`, `logs/*.log`, `data/raw/*.csv`, and generated `outputs/`.

## 2. Dataset Acquisition & Verification (Phase 3)
- **Dataset:** Hotel Booking Demand (Antonio, Almeida, & Nunes, 2019, *Data in Brief*, 22, 41–49).
- **Source URL:** `https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/data/2020/2020-02-11/hotels.csv`
- **Local File:** `data/raw/hotel_bookings.csv` (`16,855,599` bytes / ~16.07 MB; `119,390` rows × `32` columns; `SHA-256: 7C2AE42A7353905EA136E5C2287F17C92C5435826598BFBB8491C6F0C7B1FC06`).
- **Preservation:** Raw dataset is kept unmodified; no rows are deleted, imputed, or altered.

## 3. EDA, Descriptive Statistics & Findings (Phases 4–8)
- **Overall Bookings:** `119,390` total bookings; `44,224` canceled (`37.04%`).
- **Hotel Types:** City Hotel (`79,330` bookings, `41.73%` canceled) vs. Resort Hotel (`40,060` bookings, `27.76%` canceled).
- **Seasonality:** Volume peaks in July (`12,661`) and August (`13,877`), and dips in January (`5,929`), November (`6,794`), and December (`6,780`).
- **Deposit Types:** `Non Refund` (`14,587` bookings, `99.36%` canceled) vs. `No Deposit` (`104,641` bookings, `28.38%` canceled).
- **Missing Values:** `company` (`112,593` / `94.31%`), `agent` (`16,340` / `13.69%`), `country` (`488` / `0.41%`), `children` (`4` / `0.0034%`).
- **Duplicates & Anomalies:** `31,994` exact duplicate rows (`26.7979%`); `1` negative `adr` (`-6.38`); `1` extreme `adr > 1000` (`5400.0`); `180` zero-guest bookings; `715` zero-night stays; `3,148` bookings with `lead_time > 365` days (max `737`).

## 4. Modular Architecture (Phase 9)
- Clean single-responsibility modules under `src/`: `main.py`, `data_loader.py`, `data_quality.py`, `statistics_analyzer.py`, `advanced_statistics.py`, `eda_analyzer.py`, `visualizer.py`, `report_generator.py`, `logger.py`.
- Centralized `pathlib.Path` configuration in `config/settings.py`.

## 5. Automated Data Quality Framework (Phase 10)
- Implemented in `src/data_quality.py`, generating `outputs/quality/` (`schema_validation.csv`, `missing_value_report.csv`, `duplicate_report.csv`, `invalid_value_report.csv`, `data_quality_summary.csv`) and `outputs/reports/data_quality_report.md`.
- Schema validation confirmed all 32 expected columns present with 0 missing or unexpected columns.

## 6. Advanced Statistical Analysis (Phase 11)
- Implemented in `src/advanced_statistics.py`, generating `outputs/statistics/` (`skewness_kurtosis.csv`, `outlier_analysis.csv`, `categorical_association.csv`, `group_comparison_tests.csv`, `advanced_correlation_matrix.csv`) and `outputs/reports/advanced_statistical_report.md`.
- Methods: Skewness/kurtosis, IQR outlier bounds, Chi-square + Cramér's V, Mann-Whitney U, Kruskal-Wallis H, Benjamini-Hochberg FDR correction, and Spearman rank correlation.

## 7. Visualization & Reporting (Phase 12)
- 8 visualizations generated under `outputs/visualizations/` (`01_numerical_histograms.png` through `08_cancellation_by_segments_deposit.png`, including interactive `07_monthly_bookings_interactive.html`).
- Pairplot uses a deterministic random sample (`n=3000`, `RANDOM_SEED=42`).

## 8. Testing & Performance Engineering (Phase 13)
- Stage-level `time.perf_counter()` instrumentation in `src/main.py`, generating `outputs/statistics/performance_metrics.csv` and `outputs/reports/performance_report.md`.
- Full pipeline execution time: `25.67 seconds` (exit code `0`).
- Automated test suite (`.\venv\Scripts\python.exe -m pytest -v`): **25 passed in 5.52s** across 5 test files.

## 9. Production-Oriented Delivery (Phase 14)
- Created `.github/workflows/ci.yml`, `Dockerfile`, and `.dockerignore`.
- Updated `README.md` and created `docs/production_readiness_report.md`.
- **Unverified Items:** Docker build/run (Docker not installed locally) and GitHub Actions remote execution (no GitHub remote configured).

## 10. Known Limitations
- Correlations and statistical tests are associative only (no causal claims).
- `adr` represents recorded Average Daily Rate and cannot be equated to actual realized hotel revenue.
- Elevate Labs Task 2 PDF is not present in the project directory, so exact PDF-wording compliance is pending.
