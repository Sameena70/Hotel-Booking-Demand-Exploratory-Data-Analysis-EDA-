# Production Readiness Report — `hotel-booking-eda`

## 1. Project Audit Findings
- All modules under `src/` and `config/` use portable `pathlib.Path` references with no hardcoded developer-specific paths.
- No credentials, API keys, or secrets exist in the repository.
- `.gitignore` excludes `venv/`, `__pycache__/`, `logs/*.log`, `data/raw/*.csv`, and generated `outputs/`.

## 2. Dependency & Environment Verification
- `requirements.txt` specifies all required libraries (`pandas`, `numpy`, `matplotlib`, `seaborn`, `plotly`, `scipy`, `pytest`, `tabulate`).
- Tested in isolated `venv/` on Python 3.13.2.

## 3. CI Workflow & Docker Status
- **GitHub Actions CI:** `.github/workflows/ci.yml` created (`ubuntu-latest`, Python 3.13, `python -m pytest -v`). Remote execution has not been triggered because no GitHub remote is configured.
- **Docker:** `Dockerfile` and `.dockerignore` created; local container build/run is **unverified** because Docker is not installed on this machine.

## 4. Remaining Limitations
- Docker build/run and GitHub Actions remote execution remain unverified locally.
- Raw dataset (`hotel_bookings.csv`, ~16.07 MB) must be downloaded to `data/raw/` before running `python -m src.main`.
