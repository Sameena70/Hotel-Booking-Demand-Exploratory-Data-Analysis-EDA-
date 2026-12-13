"""Unit tests for the automated data quality framework (Phase 10)."""

import logging

import pandas as pd
import pytest

from config import settings
from src.data_quality import (
    analyze_duplicates,
    analyze_missing_values,
    check_invalid_values,
    run_data_quality_framework,
    validate_schema,
)


@pytest.fixture
def synthetic_df() -> pd.DataFrame:
    """Create a small synthetic DataFrame with known quality issues."""
    return pd.DataFrame({
        "hotel": ["City Hotel", "City Hotel", "Resort Hotel"],
        "is_canceled": [0, 0, 2],
        "lead_time": [10, 10, -5],
        "arrival_date_month": ["July", "July", "InvalidMonth"],
        "stays_in_weekend_nights": [1, 1, 0],
        "stays_in_week_nights": [2, 2, 0],
        "adults": [2, 2, 0],
        "children": [0.0, 0.0, None],
        "babies": [0, 0, 0],
        "adr": [100.0, 100.0, -10.0],
    })


def test_validate_schema_detects_missing_and_unexpected(synthetic_df: pd.DataFrame) -> None:
    logger = logging.getLogger("test_dq_schema")
    expected = ["hotel", "is_canceled", "missing_col"]
    res = validate_schema(synthetic_df, expected, logger)
    assert res.loc[res["column"] == "missing_col", "status"].iloc[0] == "FAIL"
    assert "WARN" in res["status"].values


def test_analyze_missing_values(synthetic_df: pd.DataFrame) -> None:
    logger = logging.getLogger("test_dq_missing")
    res = analyze_missing_values(synthetic_df, logger)
    child_row = res[res["column"] == "children"].iloc[0]
    assert child_row["missing_count"] == 1
    assert child_row["high_missingness"] == True


def test_analyze_duplicates(synthetic_df: pd.DataFrame) -> None:
    logger = logging.getLogger("test_dq_dups")
    res = analyze_duplicates(synthetic_df, logger)
    assert res["exact_duplicate_rows"].iloc[0] == 1
    assert res["status"].iloc[0] == "WARN"


def test_check_invalid_values(synthetic_df: pd.DataFrame) -> None:
    logger = logging.getLogger("test_dq_invalid")
    res = check_invalid_values(
        synthetic_df, ["lead_time"], settings.MONTH_ORDER, logger
    )
    assert res.loc[res["check_name"] == "negative_lead_time", "invalid_count"].iloc[0] == 1
    assert res.loc[res["check_name"] == "negative_adr", "invalid_count"].iloc[0] == 1
    assert res.loc[res["check_name"] == "invalid_is_canceled", "invalid_count"].iloc[0] == 1
    assert res.loc[res["check_name"] == "invalid_arrival_date_month", "invalid_count"].iloc[0] == 1


def test_run_data_quality_framework_outputs(synthetic_df: pd.DataFrame, tmp_path) -> None:
    logger = logging.getLogger("test_dq_run")
    q_dir = tmp_path / "quality"
    r_dir = tmp_path / "reports"
    result = run_data_quality_framework(
        synthetic_df,
        list(synthetic_df.columns),
        ["lead_time"],
        settings.MONTH_ORDER,
        q_dir,
        r_dir,
        logger,
    )
    assert (q_dir / "data_quality_summary.csv").exists()
    assert (q_dir / "schema_validation.csv").exists()
    assert (q_dir / "missing_value_report.csv").exists()
    assert (q_dir / "duplicate_report.csv").exists()
    assert (q_dir / "invalid_value_report.csv").exists()
    assert result["report_path"].exists()
