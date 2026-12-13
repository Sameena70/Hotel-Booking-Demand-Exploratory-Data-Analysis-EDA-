"""Configuration settings for Hotel Booking EDA (Task 2)."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
RAW_DATA_PATH = DATA_DIR / "raw" / "hotel_bookings.csv"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

OUTPUTS_DIR = BASE_DIR / "outputs"
VIZ_DIR = OUTPUTS_DIR / "visualizations"
STATS_DIR = OUTPUTS_DIR / "statistics"
QUALITY_DIR = OUTPUTS_DIR / "quality"
REPORTS_DIR = OUTPUTS_DIR / "reports"
LOGS_DIR = BASE_DIR / "logs"

# Dataset source metadata
DATASET_URL = (
    "https://raw.githubusercontent.com/rfordatascience/tidytuesday/"
    "master/data/2020/2020-02-11/hotels.csv"
)
DATASET_CITATION = (
    "Antonio, N., Almeida, A., & Nunes, L. (2019). "
    "Hotel booking demand datasets. Data in Brief, 22, 41-49."
)

# Month ordering for chronological analysis
MONTH_ORDER = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]

# Key numerical columns for distributions, boxplots, and correlations
NUMERICAL_FEATURES = [
    "lead_time",
    "adr",
    "stays_in_weekend_nights",
    "stays_in_week_nights",
    "adults",
    "children",
    "babies",
    "previous_cancellations",
    "previous_bookings_not_canceled",
    "booking_changes",
    "days_in_waiting_list",
    "required_car_parking_spaces",
    "total_of_special_requests",
]

# Sensible subset for pairplot (to keep rendering readable and fast)
PAIRPLOT_FEATURES = [
    "lead_time",
    "adr",
    "stays_in_week_nights",
    "total_of_special_requests",
    "previous_cancellations",
]
PAIRPLOT_SAMPLE_SIZE = 3000
RANDOM_SEED = 42

# Key categorical columns
CATEGORICAL_FEATURES = [
    "hotel",
    "is_canceled",
    "arrival_date_month",
    "meal",
    "market_segment",
    "distribution_channel",
    "reserved_room_type",
    "deposit_type",
    "customer_type",
]

EXPECTED_COLUMNS = [
    "hotel", "is_canceled", "lead_time", "arrival_date_year",
    "arrival_date_month", "arrival_date_week_number", "arrival_date_day_of_month",
    "stays_in_weekend_nights", "stays_in_week_nights", "adults", "children",
    "babies", "meal", "country", "market_segment", "distribution_channel",
    "is_repeated_guest", "previous_cancellations", "previous_bookings_not_canceled",
    "reserved_room_type", "assigned_room_type", "booking_changes", "deposit_type",
    "agent", "company", "days_in_waiting_list", "customer_type", "adr",
    "required_car_parking_spaces", "total_of_special_requests",
    "reservation_status", "reservation_status_date",
]

NON_NEGATIVE_COLUMNS = [
    "lead_time",
    "stays_in_weekend_nights",
    "stays_in_week_nights",
    "adults",
    "children",
    "babies",
    "previous_cancellations",
    "previous_bookings_not_canceled",
    "booking_changes",
    "days_in_waiting_list",
    "required_car_parking_spaces",
    "total_of_special_requests",
]
