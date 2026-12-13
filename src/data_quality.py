"""Automated data quality validation framework for Hotel Booking Demand."""

import logging
from pathlib import Path
from typing import Any

import pandas as pd


def validate_schema(
    df: pd.DataFrame, expected_columns: list[str], logger: logging.Logger
) -> pd.DataFrame:
    """Validate expected columns, missing/unexpected columns, and data types."""
    actual_cols = list(df.columns)
    missing_cols = [c for c in expected_columns if c not in actual_cols]
    unexpected_cols = [c for c in actual_cols if c not in expected_columns]

    rows = []
    for col in expected_columns:
        present = col in actual_cols
        rows.append({
            "column": col,
            "expected": True,
            "present": present,
            "dtype": str(df[col].dtype) if present else "MISSING",
            "status": "PASS" if present else "FAIL",
        })
    for col in unexpected_cols:
        rows.append({
            "column": col,
            "expected": False,
            "present": True,
            "dtype": str(df[col].dtype),
            "status": "WARN",
        })

    schema_df = pd.DataFrame(rows)
    logger.info(
        "Schema validation: %d expected, %d missing, %d unexpected",
        len(expected_columns),
        len(missing_cols),
        len(unexpected_cols),
    )
    return schema_df


def analyze_missing_values(df: pd.DataFrame, logger: logging.Logger) -> pd.DataFrame:
    """Compute missing-value counts, percentages, and severity flags without imputation."""
    total_rows = len(df)
    missing_counts = df.isnull().sum()
    missing_pct = (missing_counts / total_rows * 100) if total_rows > 0 else 0.0

    report_df = pd.DataFrame({
        "column": missing_counts.index,
        "missing_count": missing_counts.values,
        "missing_pct": missing_pct.round(4).values,
        "high_missingness": (missing_pct > 5.0).values,
    }).sort_values(by="missing_count", ascending=False).reset_index(drop=True)

    high_cols = report_df[report_df["high_missingness"]]["column"].tolist()
    logger.info("Missing-value analysis complete. High-missingness (>5%%) columns: %s", high_cols)
    return report_df


def analyze_duplicates(df: pd.DataFrame, logger: logging.Logger) -> pd.DataFrame:
    """Detect exact duplicate rows without removing them."""
    total_rows = len(df)
    dup_count = int(df.duplicated().sum())
    dup_pct = round((dup_count / total_rows * 100), 4) if total_rows > 0 else 0.0

    dup_df = pd.DataFrame([{
        "total_rows": total_rows,
        "exact_duplicate_rows": dup_count,
        "duplicate_pct": dup_pct,
        "status": "WARN" if dup_count > 0 else "PASS",
    }])
    logger.info("Duplicate analysis: %d exact duplicates (%.4f%%)", dup_count, dup_pct)
    return dup_df


def check_invalid_values(
    df: pd.DataFrame,
    non_negative_cols: list[str],
    month_order: list[str],
    logger: logging.Logger,
) -> pd.DataFrame:
    """Check domain-specific invalid or unusual values without modifying data."""
    checks: list[dict[str, Any]] = []

    for col in non_negative_cols:
        if col in df.columns:
            neg_count = int((df[col].dropna() < 0).sum())
            checks.append({
                "check_name": f"negative_{col}",
                "column": col,
                "invalid_count": neg_count,
                "status": "FAIL" if neg_count > 0 else "PASS",
                "details": f"Count of {col} < 0",
            })

    if "adr" in df.columns:
        neg_adr = int((df["adr"].dropna() < 0).sum())
        extreme_adr = int((df["adr"].dropna() > 1000).sum())
        checks.append({
            "check_name": "negative_adr",
            "column": "adr",
            "invalid_count": neg_adr,
            "status": "FAIL" if neg_adr > 0 else "PASS",
            "details": "Count of adr < 0",
        })
        checks.append({
            "check_name": "extreme_adr_over_1000",
            "column": "adr",
            "invalid_count": extreme_adr,
            "status": "WARN" if extreme_adr > 0 else "PASS",
            "details": "Count of adr > 1000 (unusual outlier)",
        })

    if {"adults", "children", "babies"}.issubset(df.columns):
        total_guests = df["adults"].fillna(0) + df["children"].fillna(0) + df["babies"].fillna(0)
        zero_guests = int((total_guests == 0).sum())
        checks.append({
            "check_name": "zero_guest_bookings",
            "column": "adults,children,babies",
            "invalid_count": zero_guests,
            "status": "WARN" if zero_guests > 0 else "PASS",
            "details": "Bookings with 0 total guests",
        })

    if {"stays_in_weekend_nights", "stays_in_week_nights"}.issubset(df.columns):
        total_nights = df["stays_in_weekend_nights"].fillna(0) + df["stays_in_week_nights"].fillna(0)
        zero_nights = int((total_nights == 0).sum())
        checks.append({
            "check_name": "zero_night_stays",
            "column": "stays_in_weekend_nights,stays_in_week_nights",
            "invalid_count": zero_nights,
            "status": "WARN" if zero_nights > 0 else "PASS",
            "details": "Bookings with 0 total nights",
        })

    if "is_canceled" in df.columns:
        invalid_cancel = int((~df["is_canceled"].isin([0, 1])).sum())
        checks.append({
            "check_name": "invalid_is_canceled",
            "column": "is_canceled",
            "invalid_count": invalid_cancel,
            "status": "FAIL" if invalid_cancel > 0 else "PASS",
            "details": "Values outside {0, 1}",
        })

    if "arrival_date_month" in df.columns:
        invalid_month = int((~df["arrival_date_month"].isin(month_order)).sum())
        checks.append({
            "check_name": "invalid_arrival_date_month",
            "column": "arrival_date_month",
            "invalid_count": invalid_month,
            "status": "FAIL" if invalid_month > 0 else "PASS",
            "details": "Month names outside January-December",
        })

    invalid_df = pd.DataFrame(checks)
    logger.info("Invalid-value checks completed (%d checks)", len(invalid_df))
    return invalid_df


def run_data_quality_framework(
    df: pd.DataFrame,
    expected_columns: list[str],
    non_negative_cols: list[str],
    month_order: list[str],
    quality_dir: Path,
    reports_dir: Path,
    logger: logging.Logger,
) -> dict[str, Any]:
    """Run all data quality checks, save CSV outputs, and generate Markdown report."""
    quality_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    schema_df = validate_schema(df, expected_columns, logger)
    missing_df = analyze_missing_values(df, logger)
    dup_df = analyze_duplicates(df, logger)
    invalid_df = check_invalid_values(df, non_negative_cols, month_order, logger)

    schema_fail = int((schema_df["status"] == "FAIL").sum())
    invalid_fail = int((invalid_df["status"] == "FAIL").sum())
    invalid_warn = int((invalid_df["status"] == "WARN").sum())
    total_checks = len(schema_df) + len(invalid_df) + 1
    total_failed = schema_fail + invalid_fail
    overall_status = "PASS_WITH_WARNINGS" if total_failed == 0 and invalid_warn > 0 else (
        "FAIL" if total_failed > 0 else "PASS"
    )

    summary_df = pd.DataFrame([{
        "rows": len(df),
        "columns": df.shape[1],
        "overall_status": overall_status,
        "total_checks": total_checks,
        "checks_passed": total_checks - total_failed,
        "checks_failed": total_failed,
        "warnings": invalid_warn + (1 if int(dup_df["exact_duplicate_rows"].iloc[0]) > 0 else 0),
    }])

    schema_df.to_csv(quality_dir / "schema_validation.csv", index=False)
    missing_df.to_csv(quality_dir / "missing_value_report.csv", index=False)
    dup_df.to_csv(quality_dir / "duplicate_report.csv", index=False)
    invalid_df.to_csv(quality_dir / "invalid_value_report.csv", index=False)
    summary_df.to_csv(quality_dir / "data_quality_summary.csv", index=False)

    report_path = reports_dir / "data_quality_report.md"
    report_content = f"""# Automated Data Quality Report — Hotel Booking Demand

## 1. Overall Quality Summary
- **Dimensions:** {len(df):,} rows × {df.shape[1]} columns
- **Overall Status:** `{overall_status}`
- **Total Checks:** {total_checks} | **Passed:** {total_checks - total_failed} | **Failed:** {total_failed} | **Warnings:** {summary_df['warnings'].iloc[0]}

## 2. Schema Validation
- Expected columns: {len(expected_columns)}
- Missing columns: {schema_fail}

## 3. Missing-Value Summary (Top Columns)
{missing_df[missing_df['missing_count'] > 0].to_markdown(index=False)}

## 4. Duplicate-Record Summary
{dup_df.to_markdown(index=False)}

## 5. Invalid & Unusual Value Checks
{invalid_df[invalid_df['invalid_count'] > 0].to_markdown(index=False)}

## 6. Raw-Data Preservation
No rows were removed, imputed, or modified. All findings are reported non-destructively.
"""
    report_path.write_text(report_content, encoding="utf-8")
    logger.info("Data quality outputs saved to %s and %s", quality_dir, report_path)

    return {
        "summary": summary_df,
        "schema": schema_df,
        "missing": missing_df,
        "duplicates": dup_df,
        "invalid": invalid_df,
        "report_path": report_path,
    }
