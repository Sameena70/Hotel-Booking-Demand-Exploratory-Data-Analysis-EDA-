"""Interactive Streamlit Dashboard for Hotel Booking Demand EDA."""

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from config.settings import MONTH_ORDER, RAW_DATA_PATH

st.set_page_config(
    page_title="Hotel Booking Demand EDA Dashboard",
    layout="wide",
)


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(RAW_DATA_PATH, low_memory=False)
    df["arrival_date_month"] = pd.Categorical(
        df["arrival_date_month"], categories=MONTH_ORDER, ordered=True
    )
    return df


def main() -> None:
    st.title("Hotel Booking Demand — Interactive EDA Dashboard")
    st.caption("Non-destructive exploratory view of 119,390 raw booking records (2015–2017).")

    if not RAW_DATA_PATH.exists():
        st.error(f"Dataset not found at {RAW_DATA_PATH}. Run data acquisition first.")
        return

    df = load_data()

    # Sidebar filters
    st.sidebar.header("Filters")
    hotels = st.sidebar.multiselect(
        "Hotel Type", sorted(df["hotel"].unique()), default=sorted(df["hotel"].unique())
    )
    years = st.sidebar.multiselect(
        "Arrival Year", sorted(df["arrival_date_year"].unique()), default=sorted(df["arrival_date_year"].unique())
    )
    deposits = st.sidebar.multiselect(
        "Deposit Type", sorted(df["deposit_type"].unique()), default=sorted(df["deposit_type"].unique())
    )
    segments = st.sidebar.multiselect(
        "Market Segment", sorted(df["market_segment"].unique()), default=sorted(df["market_segment"].unique())
    )

    filtered = df[
        df["hotel"].isin(hotels)
        & df["arrival_date_year"].isin(years)
        & df["deposit_type"].isin(deposits)
        & df["market_segment"].isin(segments)
    ]

    if filtered.empty:
        st.warning("No records match the selected filters.")
        return

    # KPI Row
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Bookings", f"{len(filtered):,}")
    c2.metric("Cancellation Rate", f"{filtered['is_canceled'].mean() * 100:.2f}%")
    c3.metric("Median ADR", f"{filtered['adr'].median():.2f}")
    c4.metric("Median Lead Time", f"{filtered['lead_time'].median():.0f} days")

    st.divider()

    # Row 1: Monthly Volume & Cancellation Rate
    col_left, col_right = st.columns(2)

    monthly = (
        filtered.groupby(["arrival_date_month", "hotel"], observed=False)
        .agg(bookings=("is_canceled", "count"), cancel_rate=("is_canceled", lambda s: round(s.mean() * 100, 2)))
        .reset_index()
    )
    fig_month = px.bar(
        monthly,
        x="arrival_date_month",
        y="bookings",
        color="hotel",
        barmode="group",
        hover_data=["cancel_rate"],
        title="Monthly Booking Volume by Hotel Type",
        labels={"arrival_date_month": "Month", "bookings": "Bookings", "hotel": "Hotel"},
    )
    col_left.plotly_chart(fig_month, use_container_width=True)

    seg_df = (
        filtered.groupby("market_segment", observed=False)["is_canceled"]
        .mean()
        .mul(100)
        .round(2)
        .reset_index(name="cancel_rate_pct")
        .sort_values("cancel_rate_pct", ascending=False)
    )
    fig_seg = px.bar(
        seg_df,
        x="market_segment",
        y="cancel_rate_pct",
        title="Cancellation Rate (%) by Market Segment",
        labels={"market_segment": "Market Segment", "cancel_rate_pct": "Cancellation Rate (%)"},
    )
    col_right.plotly_chart(fig_seg, use_container_width=True)

    # Row 2: Lead time distribution
    sample_lt = filtered[["lead_time", "is_canceled"]].copy()
    if len(sample_lt) > 10000:
        sample_lt = sample_lt.sample(n=10000, random_state=42)
    sample_lt["Status"] = sample_lt["is_canceled"].map({0: "Not Canceled", 1: "Canceled"})
    fig_lt = px.box(
        sample_lt,
        x="Status",
        y="lead_time",
        color="Status",
        title="Lead Time Distribution by Cancellation Status (Sample <= 10,000)",
        labels={"lead_time": "Lead Time (Days)"},
    )
    st.plotly_chart(fig_lt, use_container_width=True)


if __name__ == "__main__":
    main()
