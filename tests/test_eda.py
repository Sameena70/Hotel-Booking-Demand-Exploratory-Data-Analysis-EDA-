"""Unit tests for Hotel Booking Demand EDA modules."""

import logging

import pandas as pd
import pytest

from config import settings
from src.data_loader import inspect_dataset, load_raw_dataset
from src.eda_analyzer import analyze_booking_patterns, detect_anomalies
from src.statistics_analyzer import (
    compute_categorical_statistics,
    compute_correlation_matrix,
    compute_numerical_statistics,
)


@pytest.fixture
def sample_df() -> pd.DataFrame:
    """Create a small synthetic DataFrame mimicking the hotel bookings schema."""
    return pd.DataFrame({
        "hotel": ["City Hotel", "Resort Hotel", "City Hotel", "Resort Hotel"],
        "is_canceled": [1, 0, 1, 0],
        "lead_time": [120, 10, 400, 5],
        "adr": [100.0, 150.0, -5.0, 1200.0],
        "arrival_date_month": ["July", "August", "January", "July"],
        "stays_in_weekend_nights": [1, 2, 0, 1],
        "stays_in_week_nights": [2, 3, 0, 2],
        "adults": [2, 2, 0, 1],
        "children": [0.0, 1.0, 0.0, 0.0],
        "babies": [0, 0, 0, 0],
        "previous_cancellations": [0, 0, 1, 0],
        "previous_bookings_not_canceled": [0, 1, 0, 0],
        "booking_changes": [0, 1, 0, 0],
        "days_in_waiting_list": [0, 0, 10, 0],
        "required_car_parking_spaces": [0, 1, 0, 0],
        "total_of_special_requests": [1, 2, 0, 1],
        "deposit_type": ["No Deposit", "No Deposit", "Non Refund", "No Deposit"],
        "market_segment": ["Online TA", "Direct", "Groups", "Online TA"],
    })


def test_inspect_dataset(sample_df: pd.DataFrame) -> None:
    logger = logging.getLogger("test_inspect")
    info = inspect_dataset(sample_df, logger)
    assert info["rows"] == 4
    assert info["columns"] == len(sample_df.columns)
    assert info["duplicate_rows"] == 0


def test_load_raw_dataset_missing_file(tmp_path) -> None:
    logger = logging.getLogger("test_missing")
    with pytest.raises(FileNotFoundError):
        load_raw_dataset(tmp_path / "nonexistent.csv", logger)


def test_compute_numerical_statistics(sample_df: pd.DataFrame) -> None:
    logger = logging.getLogger("test_num_stats")
    stats = compute_numerical_statistics(sample_df, ["lead_time", "adr"], logger)
    assert list(stats["feature"]) == ["lead_time", "adr"]
    assert "median" in stats.columns
    assert "q25" in stats.columns
    assert "q75" in stats.columns


def test_compute_categorical_statistics(sample_df: pd.DataFrame) -> None:
    logger = logging.getLogger("test_cat_stats")
    cat_stats = compute_categorical_statistics(sample_df, ["hotel"], logger)
    assert "hotel" in cat_stats
    assert cat_stats["hotel"]["count"].sum() == 4


def test_compute_correlation_matrix(sample_df: pd.DataFrame) -> None:
    logger = logging.getLogger("test_corr")
    corr = compute_correlation_matrix(sample_df, ["lead_time", "adr"], logger)
    assert "is_canceled" in corr.columns
    assert corr.loc["lead_time", "lead_time"] == 1.0


def test_analyze_booking_patterns(sample_df: pd.DataFrame) -> None:
    logger = logging.getLogger("test_patterns")
    patterns = analyze_booking_patterns(sample_df, settings.MONTH_ORDER, logger)
    assert patterns["total_bookings"] == 4
    assert patterns["canceled_count"] == 2
    assert patterns["overall_cancel_rate_pct"] == 50.0


def test_detect_anomalies(sample_df: pd.DataFrame) -> None:
    logger = logging.getLogger("test_anomalies")
    anomalies = detect_anomalies(sample_df, logger)
    assert anomalies["negative_adr_count"] == 1
    assert anomalies["extreme_adr_over_1000_count"] == 1
    assert anomalies["zero_guest_bookings_count"] == 1
    assert anomalies["zero_night_bookings_count"] == 1
    assert anomalies["lead_time_over_365_days_count"] == 1
