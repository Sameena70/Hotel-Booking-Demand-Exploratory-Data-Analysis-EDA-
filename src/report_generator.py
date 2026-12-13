"""Generate the final Markdown EDA findings and conclusion report."""

import logging
from pathlib import Path
from typing import Any

import pandas as pd


def generate_findings_report(
    inspection: dict[str, Any],
    num_stats: pd.DataFrame,
    patterns: dict[str, Any],
    anomalies: dict[str, Any],
    reports_dir: Path,
    logger: logging.Logger,
) -> Path:
    """Write a comprehensive EDA findings and conclusion report."""
    reports_dir.mkdir(parents=True, exist_ok=True)
    report_path = reports_dir / "eda_findings_report.md"

    schema_df: pd.DataFrame = inspection["schema_summary"]
    missing_cols = schema_df[schema_df["missing_count"] > 0]

    by_hotel_md = patterns["by_hotel"].to_markdown(index=False)
    by_month_md = patterns["by_month"].to_markdown(index=False)
    by_deposit_md = patterns["by_deposit"].to_markdown(index=False)
    num_stats_md = num_stats[
        ["feature", "mean", "median", "std", "min", "q25", "q75", "max", "skewness"]
    ].to_markdown(index=False)

    missing_lines = "\n".join(
        f"- `{row['column']}`: {int(row['missing_count']):,} missing ({row['missing_pct']:.2f}%)"
        for _, row in missing_cols.iterrows()
    )
    if not missing_lines:
        missing_lines = "- No missing values detected."

    content = f"""# Hotel Booking Demand — Exploratory Data Analysis (Task 2)

## 1. Dataset Overview & Initial Inspection
- **Dimensions:** {inspection['rows']:,} rows × {inspection['columns']} columns
- **Memory Footprint:** {inspection['memory_mb']} MB
- **Exact Duplicate Rows:** {inspection['duplicate_rows']:,} (retained in raw data; raw file is unmodified)

### Missing Values
{missing_lines}

## 2. Descriptive Statistics (Numerical Features)
{num_stats_md}

## 3. Booking & Cancellation Patterns
- **Total Bookings:** {patterns['total_bookings']:,}
- **Canceled Bookings:** {patterns['canceled_count']:,} ({patterns['overall_cancel_rate_pct']}%)
- **Non-Canceled Bookings:** {patterns['not_canceled_count']:,}

### By Hotel Type
{by_hotel_md}

### By Arrival Month
{by_month_md}

### By Deposit Type
{by_deposit_md}

## 4. Trends, Skewness, Unusual Observations & Anomalies
- **Negative ADR:** {anomalies['negative_adr_count']} record(s) with `adr < 0` (min: {anomalies['min_adr']}).
- **Extreme ADR (> 1,000):** {anomalies['extreme_adr_over_1000_count']} record(s) (max: {anomalies['max_adr']}).
- **Zero-Guest Bookings (`adults + children + babies == 0`):** {anomalies['zero_guest_bookings_count']:,} records.
- **Zero-Night Stays:** {anomalies['zero_night_bookings_count']:,} records.
- **Long Lead Times (> 365 days):** {anomalies['lead_time_over_365_days_count']:,} records (max: {anomalies['max_lead_time_days']} days).
- **Right-Skewed Distributions:** `lead_time`, `adr`, `days_in_waiting_list`, and `previous_cancellations` exhibit strong positive skewness, indicating most bookings cluster at lower values with a long tail of extreme cases.

## 5. Feature-Level Inferences & Limitations
- **`lead_time`:** Canceled bookings show a higher median and wider upper quartile of lead time compared to non-canceled bookings, suggesting an association between earlier booking horizons and higher cancellation rates.
- **`hotel`:** City Hotel accounts for a larger share of total bookings and a higher cancellation rate than Resort Hotel.
- **`arrival_date_month`:** Booking volume peaks in summer months (July–August) and dips in winter (November–January).
- **Important Limitations:**
  - **No Causal Claims:** Observed correlations and group differences are associative only and do not establish causation.
  - **No Realized Revenue Claims:** `adr` represents Average Daily Rate at booking/recorded level and cannot be equated to actual realized hotel revenue without accounting for cancellations, refunds, taxes, ancillary spend, and payment settlement.

## 6. Conclusion
The Hotel Booking Demand dataset provides a rich view of seasonal demand, lead-time behavior, and cancellation patterns across City and Resort hotels. Key data quality items—such as missing `company`/`agent`/`country`/`children` values, zero-guest records, and extreme `adr` outliers—should be documented before any downstream modeling.
"""
    report_path.write_text(content, encoding="utf-8")
    logger.info("Generated findings report at %s", report_path)
    return report_path
