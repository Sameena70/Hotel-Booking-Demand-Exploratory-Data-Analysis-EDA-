"""Visualization generation using Matplotlib, Seaborn, and Plotly."""

import logging
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import seaborn as sns

sns.set_theme(style="whitegrid", context="notebook")


def plot_numerical_histograms(
    df: pd.DataFrame, features: list[str], out_dir: Path, logger: logging.Logger
) -> Path:
    """Plot histograms with KDE for numerical features."""
    available = [c for c in features if c in df.columns]
    ncols = 3
    nrows = (len(available) + ncols - 1) // ncols
    fig, axes = plt.subplots(nrows, ncols, figsize=(16, 4 * nrows))
    axes_flat = axes.flatten()

    for idx, col in enumerate(available):
        ax = axes_flat[idx]
        series = df[col].dropna()
        sns.histplot(series, bins=40, kde=True, ax=ax, color="#2b5c8f")
        ax.set_title(f"Distribution of {col}", fontsize=11, fontweight="bold")
        ax.set_xlabel(col)
        ax.set_ylabel("Frequency")

    for idx in range(len(available), len(axes_flat)):
        axes_flat[idx].set_visible(False)

    fig.suptitle("Numerical Feature Distributions (Histograms)", fontsize=14, fontweight="bold", y=1.01)
    fig.tight_layout()
    out_path = out_dir / "01_numerical_histograms.png"
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("Saved %s", out_path)
    return out_path


def plot_numerical_boxplots(
    df: pd.DataFrame, features: list[str], out_dir: Path, logger: logging.Logger
) -> Path:
    """Plot boxplots for numerical features to inspect spread and outliers."""
    available = [c for c in features if c in df.columns]
    ncols = 3
    nrows = (len(available) + ncols - 1) // ncols
    fig, axes = plt.subplots(nrows, ncols, figsize=(16, 3.8 * nrows))
    axes_flat = axes.flatten()

    for idx, col in enumerate(available):
        ax = axes_flat[idx]
        sns.boxplot(x=df[col].dropna(), ax=ax, color="#4c9f70", fliersize=2)
        ax.set_title(f"Boxplot of {col}", fontsize=11, fontweight="bold")
        ax.set_xlabel(col)

    for idx in range(len(available), len(axes_flat)):
        axes_flat[idx].set_visible(False)

    fig.suptitle("Numerical Feature Boxplots (Outlier Inspection)", fontsize=14, fontweight="bold", y=1.01)
    fig.tight_layout()
    out_path = out_dir / "02_numerical_boxplots.png"
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("Saved %s", out_path)
    return out_path


def plot_pairplot(
    df: pd.DataFrame,
    features: list[str],
    sample_size: int,
    seed: int,
    out_dir: Path,
    logger: logging.Logger,
) -> Path:
    """Plot pairplot on a documented random sample of numerical features."""
    available = [c for c in features if c in df.columns]
    cols = available + ["is_canceled"]
    sample_df = df[cols].dropna()
    if len(sample_df) > sample_size:
        sample_df = sample_df.sample(n=sample_size, random_state=seed)
    sample_df = sample_df.copy()
    sample_df["Cancellation Status"] = sample_df["is_canceled"].map({0: "Not Canceled", 1: "Canceled"})

    g = sns.pairplot(
        sample_df,
        vars=available,
        hue="Cancellation Status",
        palette={"Not Canceled": "#2b5c8f", "Canceled": "#d95f02"},
        plot_kws={"alpha": 0.45, "s": 18},
        diag_kind="kde",
    )
    g.fig.suptitle(
        f"Pairplot of Selected Numerical Features (Random Sample n={len(sample_df)})",
        y=1.02,
        fontsize=13,
        fontweight="bold",
    )
    out_path = out_dir / "03_numerical_pairplot.png"
    g.savefig(out_path, dpi=140, bbox_inches="tight")
    plt.close(g.fig)
    logger.info("Saved %s", out_path)
    return out_path


def plot_correlation_heatmap(
    corr_matrix: pd.DataFrame, out_dir: Path, logger: logging.Logger
) -> Path:
    """Plot Pearson correlation heatmap."""
    fig, ax = plt.subplots(figsize=(12, 10))
    sns.heatmap(
        corr_matrix,
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        center=0,
        linewidths=0.5,
        ax=ax,
        annot_kws={"size": 8},
    )
    ax.set_title("Pearson Correlation Matrix Heatmap", fontsize=14, fontweight="bold")
    fig.tight_layout()
    out_path = out_dir / "04_correlation_heatmap.png"
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("Saved %s", out_path)
    return out_path


def plot_booking_and_cancellation_patterns(
    df: pd.DataFrame, month_order: list[str], out_dir: Path, logger: logging.Logger
) -> Path:
    """Plot booking volume and cancellation rates by hotel and arrival month."""
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))

    # Left: Hotel type vs cancellation
    hotel_counts = df.groupby(["hotel", "is_canceled"]).size().reset_index(name="count")
    hotel_counts["Status"] = hotel_counts["is_canceled"].map({0: "Not Canceled", 1: "Canceled"})
    sns.barplot(
        data=hotel_counts,
        x="hotel",
        y="count",
        hue="Status",
        palette={"Not Canceled": "#2b5c8f", "Canceled": "#d95f02"},
        ax=axes[0],
    )
    axes[0].set_title("Bookings & Cancellations by Hotel Type", fontsize=12, fontweight="bold")
    axes[0].set_xlabel("Hotel Type")
    axes[0].set_ylabel("Number of Bookings")

    # Right: Monthly booking volume & cancellation rate
    df_m = df.copy()
    df_m["arrival_date_month"] = pd.Categorical(
        df_m["arrival_date_month"], categories=month_order, ordered=True
    )
    monthly = df_m.groupby("arrival_date_month", observed=False).agg(
        total=("is_canceled", "count"),
        cancel_rate=("is_canceled", lambda s: s.mean() * 100),
    ).reset_index()

    sns.barplot(data=monthly, x="arrival_date_month", y="total", color="#6baed6", ax=axes[1])
    axes[1].set_title("Monthly Arrival Volume & Cancellation Rate", fontsize=12, fontweight="bold")
    axes[1].set_xlabel("Arrival Month")
    axes[1].set_ylabel("Total Bookings", color="#2b5c8f")
    axes[1].tick_params(axis="x", rotation=45)

    ax2 = axes[1].twinx()
    ax2.plot(
        range(len(monthly)),
        monthly["cancel_rate"],
        color="#d95f02",
        marker="o",
        linewidth=2,
        label="Cancellation Rate (%)",
    )
    ax2.set_ylabel("Cancellation Rate (%)", color="#d95f02")
    ax2.set_ylim(0, 60)

    fig.tight_layout()
    out_path = out_dir / "05_booking_cancellation_patterns.png"
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("Saved %s", out_path)
    return out_path


def plot_lead_time_and_adr_by_cancellation(
    df: pd.DataFrame, out_dir: Path, logger: logging.Logger
) -> Path:
    """Compare lead_time and adr (filtered to <= 500 for readability) by cancellation status."""
    fig, axes = plt.subplots(1, 2, figsize=(15, 6))
    plot_df = df.copy()
    plot_df["Status"] = plot_df["is_canceled"].map({0: "Not Canceled", 1: "Canceled"})

    sns.boxplot(
        data=plot_df,
        x="Status",
        y="lead_time",
        hue="Status",
        palette={"Not Canceled": "#2b5c8f", "Canceled": "#d95f02"},
        legend=False,
        ax=axes[0],
    )
    axes[0].set_title("Lead Time by Cancellation Status", fontsize=12, fontweight="bold")
    axes[0].set_ylabel("Lead Time (Days)")

    adr_filtered = plot_df[(plot_df["adr"] >= 0) & (plot_df["adr"] <= 500)]
    sns.boxplot(
        data=adr_filtered,
        x="Status",
        y="adr",
        hue="Status",
        palette={"Not Canceled": "#2b5c8f", "Canceled": "#d95f02"},
        legend=False,
        ax=axes[1],
    )
    axes[1].set_title("ADR (0 to 500) by Cancellation Status", fontsize=12, fontweight="bold")
    axes[1].set_ylabel("Average Daily Rate (ADR)")

    fig.tight_layout()
    out_path = out_dir / "06_lead_time_adr_by_cancellation.png"
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("Saved %s", out_path)
    return out_path


def plot_interactive_monthly_plotly(
    df: pd.DataFrame, month_order: list[str], out_dir: Path, logger: logging.Logger
) -> Path:
    """Create an interactive Plotly HTML chart of monthly bookings by hotel."""
    df_m = df.copy()
    df_m["arrival_date_month"] = pd.Categorical(
        df_m["arrival_date_month"], categories=month_order, ordered=True
    )
    summary = (
        df_m.groupby(["arrival_date_month", "hotel"], observed=False)
        .agg(
            bookings=("is_canceled", "count"),
            cancellation_rate_pct=("is_canceled", lambda s: round(s.mean() * 100, 2)),
        )
        .reset_index()
    )
    fig = px.bar(
        summary,
        x="arrival_date_month",
        y="bookings",
        color="hotel",
        barmode="group",
        hover_data=["cancellation_rate_pct"],
        title="Interactive Monthly Bookings by Hotel Type (with Cancellation Rate %)",
        labels={
            "arrival_date_month": "Arrival Month",
            "bookings": "Number of Bookings",
            "hotel": "Hotel Type",
            "cancellation_rate_pct": "Cancellation Rate (%)",
        },
    )
    out_path = out_dir / "07_monthly_bookings_interactive.html"
    fig.write_html(str(out_path))
    logger.info("Saved %s", out_path)
    return out_path


def plot_cancellation_by_segments_and_deposit(
    df: pd.DataFrame, out_dir: Path, logger: logging.Logger
) -> Path:
    """Plot cancellation rates by market_segment, deposit_type, and customer_type."""
    out_dir.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 3, figsize=(18, 5.5))
    dims = [
        ("market_segment", "Cancellation Rate by Market Segment"),
        ("deposit_type", "Cancellation Rate by Deposit Type"),
        ("customer_type", "Cancellation Rate by Customer Type"),
    ]
    for ax, (col, title) in zip(axes, dims):
        if col not in df.columns or "is_canceled" not in df.columns or df.empty:
            ax.text(0.5, 0.5, "Insufficient Data", ha="center", va="center")
            ax.set_title(title)
            continue
        summary = (
            df.groupby(col, observed=False)["is_canceled"]
            .mean()
            .mul(100)
            .sort_values(ascending=False)
            .reset_index(name="cancel_rate_pct")
        )
        sns.barplot(data=summary, x=col, y="cancel_rate_pct", color="#2b5c8f", ax=ax)
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.set_xlabel(col)
        ax.set_ylabel("Cancellation Rate (%)")
        ax.set_ylim(0, 105)
        ax.tick_params(axis="x", rotation=35)

    fig.suptitle("Cancellation Patterns Across Segments & Deposit Types", fontsize=14, fontweight="bold", y=1.02)
    fig.tight_layout()
    out_path = out_dir / "08_cancellation_by_segments_deposit.png"
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("Saved %s", out_path)
    return out_path


def plot_adr_trends_by_hotel_and_month(
    df: pd.DataFrame, month_order: list[str], out_dir: Path, logger: logging.Logger
) -> Path:
    """Plot monthly median ADR trends by hotel type."""
    out_dir.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(12, 5.5))

    if {"arrival_date_month", "hotel", "adr"}.issubset(df.columns) and not df.empty:
        df_m = df.copy()
        df_m["arrival_date_month"] = pd.Categorical(
            df_m["arrival_date_month"], categories=month_order, ordered=True
        )
        summary = (
            df_m.groupby(["arrival_date_month", "hotel"], observed=False)["adr"]
            .median()
            .reset_index(name="median_adr")
        )
        sns.lineplot(
            data=summary,
            x="arrival_date_month",
            y="median_adr",
            hue="hotel",
            marker="o",
            linewidth=2.2,
            palette={"City Hotel": "#2b5c8f", "Resort Hotel": "#d95f02"},
            ax=ax,
        )
    ax.set_title("Monthly Median ADR by Hotel Type", fontsize=13, fontweight="bold")
    ax.set_xlabel("Arrival Month")
    ax.set_ylabel("Median ADR (Currency Units)")
    ax.tick_params(axis="x", rotation=35)

    fig.tight_layout()
    out_path = out_dir / "09_adr_trends_by_hotel_month.png"
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("Saved %s", out_path)
    return out_path


def plot_repeat_guest_and_special_requests(
    df: pd.DataFrame, out_dir: Path, logger: logging.Logger
) -> Path:
    """Plot cancellation rates by repeat-guest status and special requests count."""
    out_dir.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))

    if {"is_repeated_guest", "is_canceled"}.issubset(df.columns) and not df.empty:
        rep = (
            df.groupby("is_repeated_guest", observed=False)["is_canceled"]
            .mean()
            .mul(100)
            .reset_index(name="cancel_rate_pct")
        )
        rep["Guest Type"] = rep["is_repeated_guest"].map({0: "First-Time Guest", 1: "Repeat Guest"})
        sns.barplot(data=rep, x="Guest Type", y="cancel_rate_pct", color="#2b5c8f", ax=axes[0])
        axes[0].set_title("Cancellation Rate: First-Time vs Repeat Guests", fontsize=11, fontweight="bold")
        axes[0].set_xlabel("Guest Type")
        axes[0].set_ylabel("Cancellation Rate (%)")
        axes[0].set_ylim(0, 50)

    if {"total_of_special_requests", "is_canceled"}.issubset(df.columns) and not df.empty:
        req = (
            df.groupby("total_of_special_requests", observed=False)["is_canceled"]
            .mean()
            .mul(100)
            .reset_index(name="cancel_rate_pct")
        )
        sns.barplot(
            data=req,
            x="total_of_special_requests",
            y="cancel_rate_pct",
            color="#4c9f70",
            ax=axes[1],
        )
        axes[1].set_title("Cancellation Rate by Number of Special Requests", fontsize=11, fontweight="bold")
        axes[1].set_xlabel("Total Special Requests")
        axes[1].set_ylabel("Cancellation Rate (%)")
        axes[1].set_ylim(0, 60)

    fig.suptitle("Guest Loyalty & Special Requests vs Cancellation Rate", fontsize=13, fontweight="bold", y=1.02)
    fig.tight_layout()
    out_path = out_dir / "10_repeat_guest_and_special_requests.png"
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("Saved %s", out_path)
    return out_path


def plot_booking_behavior_heatmap(
    df: pd.DataFrame, month_order: list[str], out_dir: Path, logger: logging.Logger
) -> Path:
    """Plot a heatmap of cancellation rate (%) by hotel type and arrival month."""
    out_dir.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(13, 4.5))

    if {"hotel", "arrival_date_month", "is_canceled"}.issubset(df.columns) and not df.empty:
        df_m = df.copy()
        df_m["arrival_date_month"] = pd.Categorical(
            df_m["arrival_date_month"], categories=month_order, ordered=True
        )
        pivot = (
            df_m.pivot_table(
                index="hotel",
                columns="arrival_date_month",
                values="is_canceled",
                aggfunc="mean",
                observed=False,
            )
            * 100
        )
        sns.heatmap(
            pivot,
            annot=True,
            fmt=".1f",
            cmap="YlOrRd",
            linewidths=0.5,
            cbar_kws={"label": "Cancellation Rate (%)"},
            ax=ax,
        )
    ax.set_title("Cancellation Rate (%) Heatmap: Hotel Type × Arrival Month", fontsize=13, fontweight="bold")
    ax.set_xlabel("Arrival Month")
    ax.set_ylabel("Hotel Type")

    fig.tight_layout()
    out_path = out_dir / "11_booking_behavior_heatmap.png"
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("Saved %s", out_path)
    return out_path


def plot_stay_duration_by_hotel(
    df: pd.DataFrame, out_dir: Path, logger: logging.Logger
) -> Path:
    """Plot total stay nights (<=14 nights) and lead time by hotel type."""
    out_dir.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))

    if {"hotel", "stays_in_weekend_nights", "stays_in_week_nights", "lead_time"}.issubset(df.columns) and not df.empty:
        work_df = df.copy()
        work_df["total_nights"] = work_df["stays_in_weekend_nights"] + work_df["stays_in_week_nights"]
        stay_filtered = work_df[work_df["total_nights"] <= 14]
        sns.boxplot(
            data=stay_filtered,
            x="hotel",
            y="total_nights",
            hue="hotel",
            palette={"City Hotel": "#2b5c8f", "Resort Hotel": "#d95f02"},
            legend=False,
            ax=axes[0],
        )
        axes[0].set_title("Total Stay Duration (<=14 Nights) by Hotel", fontsize=11, fontweight="bold")
        axes[0].set_xlabel("Hotel Type")
        axes[0].set_ylabel("Total Nights")

        sns.boxplot(
            data=work_df,
            x="hotel",
            y="lead_time",
            hue="hotel",
            palette={"City Hotel": "#2b5c8f", "Resort Hotel": "#d95f02"},
            legend=False,
            ax=axes[1],
        )
        axes[1].set_title("Lead Time Distribution by Hotel", fontsize=11, fontweight="bold")
        axes[1].set_xlabel("Hotel Type")
        axes[1].set_ylabel("Lead Time (Days)")

    fig.suptitle("Stay Duration & Lead Time Comparison Across Hotel Types", fontsize=13, fontweight="bold", y=1.02)
    fig.tight_layout()
    out_path = out_dir / "12_stay_duration_and_lead_time_by_hotel.png"
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("Saved %s", out_path)
    return out_path


def plot_yoy_and_lead_time_cohorts(
    df: pd.DataFrame, out_dir: Path, logger: logging.Logger
) -> Path:
    """Plot Year-over-Year cancellation rate by hotel and lead-time cohort cancellation rates."""
    out_dir.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(15, 5.5))

    if {"arrival_date_year", "hotel", "is_canceled"}.issubset(df.columns) and not df.empty:
        yoy = (
            df.groupby(["arrival_date_year", "hotel"], observed=False)["is_canceled"]
            .mean()
            .mul(100)
            .reset_index(name="cancel_rate_pct")
        )
        sns.barplot(
            data=yoy,
            x="arrival_date_year",
            y="cancel_rate_pct",
            hue="hotel",
            palette={"City Hotel": "#2b5c8f", "Resort Hotel": "#d95f02"},
            ax=axes[0],
        )
        axes[0].set_title("Year-over-Year Cancellation Rate by Hotel", fontsize=11, fontweight="bold")
        axes[0].set_xlabel("Arrival Year")
        axes[0].set_ylabel("Cancellation Rate (%)")
        axes[0].set_ylim(0, 55)

    if {"lead_time", "is_canceled"}.issubset(df.columns) and not df.empty:
        bins = [-1, 7, 30, 90, 180, 365, 10000]
        labels = ["0-7d", "8-30d", "31-90d", "91-180d", "181-365d", ">365d"]
        df_c = df.copy()
        df_c["cohort"] = pd.cut(df_c["lead_time"], bins=bins, labels=labels)
        cohort = (
            df_c.groupby("cohort", observed=False)["is_canceled"]
            .mean()
            .mul(100)
            .reset_index(name="cancel_rate_pct")
        )
        sns.barplot(data=cohort, x="cohort", y="cancel_rate_pct", color="#4c9f70", ax=axes[1])
        axes[1].set_title("Cancellation Rate by Lead-Time Cohort", fontsize=11, fontweight="bold")
        axes[1].set_xlabel("Lead Time Bucket")
        axes[1].set_ylabel("Cancellation Rate (%)")
        axes[1].set_ylim(0, 75)

    fig.suptitle("Year-over-Year & Lead-Time Cohort Cancellation Analysis", fontsize=13, fontweight="bold", y=1.02)
    fig.tight_layout()
    out_path = out_dir / "13_yoy_and_lead_time_cohorts.png"
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("Saved %s", out_path)
    return out_path
