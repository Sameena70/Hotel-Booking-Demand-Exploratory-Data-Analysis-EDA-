"""Exploratory analysis of booking patterns, cancellations, and anomalies."""

import json
import logging
from pathlib import Path
from typing import Any

import pandas as pd


def analyze_booking_patterns(
    df: pd.DataFrame, month_order: list[str], logger: logging.Logger
) -> dict[str, Any]:
    """Analyze overall booking and cancellation patterns across key dimensions."""
    total_bookings = len(df)
    canceled_count = int(df["is_canceled"].sum())
    overall_cancel_rate = round(float(df["is_canceled"].mean() * 100), 2)

    by_hotel = (
        df.groupby("hotel", observed=False)
        .agg(
            bookings=("is_canceled", "count"),
            cancellations=("is_canceled", "sum"),
            cancellation_rate_pct=("is_canceled", lambda s: round(s.mean() * 100, 2)),
            mean_lead_time=("lead_time", lambda s: round(s.mean(), 2)),
            median_adr=("adr", lambda s: round(s.median(), 2)),
        )
        .reset_index()
    )

    df_month = df.copy()
    df_month["arrival_date_month"] = pd.Categorical(
        df_month["arrival_date_month"], categories=month_order, ordered=True
    )
    by_month = (
        df_month.groupby("arrival_date_month", observed=False)
        .agg(
            bookings=("is_canceled", "count"),
            cancellations=("is_canceled", "sum"),
            cancellation_rate_pct=("is_canceled", lambda s: round(s.mean() * 100, 2)),
            median_adr=("adr", lambda s: round(s.median(), 2)),
        )
        .reset_index()
    )

    by_deposit = (
        df.groupby("deposit_type", observed=False)
        .agg(
            bookings=("is_canceled", "count"),
            cancellation_rate_pct=("is_canceled", lambda s: round(s.mean() * 100, 2)),
        )
        .reset_index()
    )

    by_segment = (
        df.groupby("market_segment", observed=False)
        .agg(
            bookings=("is_canceled", "count"),
            cancellation_rate_pct=("is_canceled", lambda s: round(s.mean() * 100, 2)),
        )
        .sort_values(by="bookings", ascending=False)
        .reset_index()
    )

    logger.info(
        "Booking patterns analyzed: %d total, %d canceled (%.2f%%)",
        total_bookings,
        canceled_count,
        overall_cancel_rate,
    )
    return {
        "total_bookings": total_bookings,
        "canceled_count": canceled_count,
        "not_canceled_count": total_bookings - canceled_count,
        "overall_cancel_rate_pct": overall_cancel_rate,
        "by_hotel": by_hotel,
        "by_month": by_month,
        "by_deposit": by_deposit,
        "by_segment": by_segment,
    }


def detect_anomalies(df: pd.DataFrame, logger: logging.Logger) -> dict[str, Any]:
    """Identify unusual observations, outliers, and data anomalies."""
    neg_adr = int((df["adr"] < 0).sum())
    extreme_adr = int((df["adr"] > 1000).sum())
    max_adr = float(df["adr"].max())
    min_adr = float(df["adr"].min())

    total_guests = df["adults"] + df["children"].fillna(0) + df["babies"]
    zero_guests = int((total_guests == 0).sum())

    total_nights = df["stays_in_weekend_nights"] + df["stays_in_week_nights"]
    zero_nights = int((total_nights == 0).sum())

    high_lead_time = int((df["lead_time"] > 365).sum())
    max_lead_time = int(df["lead_time"].max())

    anomalies = {
        "negative_adr_count": neg_adr,
        "extreme_adr_over_1000_count": extreme_adr,
        "min_adr": min_adr,
        "max_adr": max_adr,
        "zero_guest_bookings_count": zero_guests,
        "zero_night_bookings_count": zero_nights,
        "lead_time_over_365_days_count": high_lead_time,
        "max_lead_time_days": max_lead_time,
    }
    logger.info("Anomalies detected: %s", anomalies)
    return anomalies


def save_eda_summaries(
    patterns: dict[str, Any],
    anomalies: dict[str, Any],
    stats_dir: Path,
    logger: logging.Logger,
) -> None:
    """Save booking pattern tables and anomaly summary to outputs/statistics."""
    stats_dir.mkdir(parents=True, exist_ok=True)
    patterns["by_hotel"].to_csv(stats_dir / "bookings_by_hotel.csv", index=False)
    patterns["by_month"].to_csv(stats_dir / "bookings_by_month.csv", index=False)
    patterns["by_deposit"].to_csv(stats_dir / "bookings_by_deposit.csv", index=False)
    patterns["by_segment"].to_csv(stats_dir / "bookings_by_segment.csv", index=False)

    with open(stats_dir / "anomalies_summary.json", "w", encoding="utf-8") as f:
        json.dump(anomalies, f, indent=2)
    logger.info("Saved EDA pattern and anomaly summaries to %s", stats_dir)


def analyze_yoy_and_cohorts(
    df: pd.DataFrame, stats_dir: Path, logger: logging.Logger
) -> dict[str, pd.DataFrame]:
    """Analyze Year-over-Year (2015-2017) trends and lead-time cohorts."""
    stats_dir.mkdir(parents=True, exist_ok=True)
    yoy_df = (
        df.groupby(["arrival_date_year", "hotel"], observed=False)
        .agg(
            bookings=("is_canceled", "count"),
            cancellations=("is_canceled", "sum"),
            cancellation_rate_pct=("is_canceled", lambda s: round(s.mean() * 100, 2)),
            median_adr=("adr", lambda s: round(s.median(), 2)),
            median_lead_time=("lead_time", lambda s: round(s.median(), 1)),
        )
        .reset_index()
    )

    bins = [-1, 7, 30, 90, 180, 365, 10000]
    labels = ["0-7d", "8-30d", "31-90d", "91-180d", "181-365d", ">365d"]
    df_c = df.copy()
    df_c["lead_time_cohort"] = pd.cut(df_c["lead_time"], bins=bins, labels=labels)
    cohort_df = (
        df_c.groupby("lead_time_cohort", observed=False)
        .agg(
            bookings=("is_canceled", "count"),
            cancellation_rate_pct=("is_canceled", lambda s: round(s.mean() * 100, 2)),
            median_adr=("adr", lambda s: round(s.median(), 2)),
        )
        .reset_index()
    )

    yoy_df.to_csv(stats_dir / "yoy_trends.csv", index=False)
    cohort_df.to_csv(stats_dir / "lead_time_cohorts.csv", index=False)
    logger.info("Saved YoY trends and lead-time cohorts to %s", stats_dir)
    return {"yoy": yoy_df, "cohorts": cohort_df}
