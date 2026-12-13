"""Unit tests for Phase 12 automated visualization and reporting."""

import logging

import pandas as pd
import pytest

from config import settings
from src.data_loader import inspect_dataset
from src.eda_analyzer import analyze_booking_patterns, detect_anomalies
from src.report_generator import generate_findings_report
from src.statistics_analyzer import compute_numerical_statistics
from src.visualizer import (
    plot_cancellation_by_segments_and_deposit,
    plot_numerical_histograms,
)


@pytest.fixture
def viz_df() -> pd.DataFrame:
    return pd.DataFrame({
        "hotel": ["City Hotel", "Resort Hotel", "City Hotel", "Resort Hotel"],
        "is_canceled": [1, 0, 1, 0],
        "lead_time": [50, 10, 120, 5],
        "adr": [100.0, 150.0, 80.0, 120.0],
        "arrival_date_month": ["July", "August", "January", "July"],
        "stays_in_weekend_nights": [1, 2, 1, 1],
        "stays_in_week_nights": [2, 3, 1, 2],
        "adults": [2, 2, 1, 2],
        "children": [0.0, 1.0, 0.0, 0.0],
        "babies": [0, 0, 0, 0],
        "previous_cancellations": [0, 0, 1, 0],
        "previous_bookings_not_canceled": [0, 1, 0, 0],
        "booking_changes": [0, 1, 0, 0],
        "days_in_waiting_list": [0, 0, 0, 0],
        "required_car_parking_spaces": [0, 1, 0, 0],
        "total_of_special_requests": [1, 2, 0, 1],
        "deposit_type": ["No Deposit", "No Deposit", "Non Refund", "No Deposit"],
        "market_segment": ["Online TA", "Direct", "Groups", "Online TA"],
        "customer_type": ["Transient", "Transient", "Contract", "Group"],
    })


def test_plot_cancellation_by_segments_and_deposit(viz_df: pd.DataFrame, tmp_path) -> None:
    logger = logging.getLogger("test_viz_seg")
    out_dir = tmp_path / "viz_out"
    path = plot_cancellation_by_segments_and_deposit(viz_df, out_dir, logger)
    assert path.exists()
    assert out_dir.exists()


def test_plot_handles_empty_df_safely(tmp_path) -> None:
    logger = logging.getLogger("test_viz_empty")
    empty_df = pd.DataFrame(columns=["hotel", "is_canceled"])
    path = plot_cancellation_by_segments_and_deposit(empty_df, tmp_path / "empty_viz", logger)
    assert path.exists()


def test_plot_numerical_histograms(viz_df: pd.DataFrame, tmp_path) -> None:
    logger = logging.getLogger("test_viz_hist")
    path = plot_numerical_histograms(viz_df, ["lead_time", "adr"], tmp_path, logger)
    assert path.exists()


def test_generate_findings_report_sections(viz_df: pd.DataFrame, tmp_path) -> None:
    logger = logging.getLogger("test_rep")
    inspection = inspect_dataset(viz_df, logger)
    num_stats = compute_numerical_statistics(viz_df, ["lead_time", "adr"], logger)
    patterns = analyze_booking_patterns(viz_df, settings.MONTH_ORDER, logger)
    anomalies = detect_anomalies(viz_df, logger)
    rep_path = generate_findings_report(
        inspection, num_stats, patterns, anomalies, tmp_path / "reports", logger
    )
    assert rep_path.exists()
    text = rep_path.read_text(encoding="utf-8")
    assert "Dataset Overview" in text
    assert "Descriptive Statistics" in text
    assert "Booking & Cancellation Patterns" in text
    assert "Important Limitations" in text
