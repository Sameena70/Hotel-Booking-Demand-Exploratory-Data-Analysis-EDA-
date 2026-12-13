# Phase 3: Dataset Verification Report — Hotel Booking Demand

## 1. Dataset Source & Attribution
- **Dataset Name:** Hotel Booking Demand
- **Original Authors / Citation:** Nuno Antonio, Ana de Almeida, and Luis Nunes (2019), *"Hotel booking demand datasets"*, Data in Brief, Volume 22, Pages 41–49.
- **Acquisition URL:** `https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/data/2020/2020-02-11/hotels.csv`
- **Original Filename (local):** `data/raw/hotel_bookings.csv`
- **File Format:** CSV (UTF-8)
- **Licensing / Redistribution:** Publicly distributed for research and educational use via Data in Brief / TidyTuesday. Excluded from Git tracking via `.gitignore` due to file size (~16.07 MB).

## 2. File Integrity
- **File Path:** `data/raw/hotel_bookings.csv`
- **File Size:** 16,855,599 bytes (~16.07 MB)
- **Last Modified:** `2026-12-13 17:24:37`
- **SHA-256:** `7C2AE42A7353905EA136E5C2287F17C92C5435826598BFBB8491C6F0C7B1FC06`
- **Readability:** Verified readable via `src.data_loader.load_raw_dataset()`.

## 3. Dataset Dimensions
- **Rows:** 119,390
- **Columns:** 32
- **Memory Footprint (in-memory):** 93.90 MB

## 4. Schema & Feature Inventory
All 32 expected columns are present:
- **Target / Booking Status:** `is_canceled`, `reservation_status`, `reservation_status_date`
- **Hotel & Dates:** `hotel`, `lead_time`, `arrival_date_year`, `arrival_date_month`, `arrival_date_week_number`, `arrival_date_day_of_month`
- **Stay & Guests:** `stays_in_weekend_nights`, `stays_in_week_nights`, `adults`, `children`, `babies`
- **Commercial / Channel:** `meal`, `country`, `market_segment`, `distribution_channel`, `reserved_room_type`, `assigned_room_type`, `deposit_type`, `agent`, `company`, `customer_type`, `adr`
- **History & Requests:** `is_repeated_guest`, `previous_cancellations`, `previous_bookings_not_canceled`, `booking_changes`, `days_in_waiting_list`, `required_car_parking_spaces`, `total_of_special_requests`

## 5. Data Types
- **Numerical (`int64` / `float64`):** `is_canceled`, `lead_time`, `arrival_date_year`, `arrival_date_week_number`, `arrival_date_day_of_month`, `stays_in_weekend_nights`, `stays_in_week_nights`, `adults`, `children`, `babies`, `is_repeated_guest`, `previous_cancellations`, `previous_bookings_not_canceled`, `booking_changes`, `agent`, `company`, `days_in_waiting_list`, `adr`, `required_car_parking_spaces`, `total_of_special_requests`
- **Categorical / String (`str`):** `hotel`, `arrival_date_month`, `meal`, `country`, `market_segment`, `distribution_channel`, `reserved_room_type`, `assigned_room_type`, `deposit_type`, `customer_type`, `reservation_status`, `reservation_status_date`

## 6. Missing-Value Summary
Only 4 columns contain missing values:
- `company`: 112,593 missing (94.3069%)
- `agent`: 16,340 missing (13.6862%)
- `country`: 488 missing (0.4087%)
- `children`: 4 missing (0.0034%)

All other 28 columns have 0 missing values.

## 7. Duplicate-Record Summary
- **Exact Duplicate Rows:** 31,994 rows.
- **Handling:** Retained in the raw dataset; not deleted or deduplicated.

## 8. Validation Results
Measured unusual/edge-case observations (retained without modification):
- `adr < 0`: 1 record (min `-6.38`)
- `adr > 1000`: 1 record (max `5400.0`)
- Zero-guest bookings (`adults + children + babies == 0`): 180 records
- Zero-night stays (`stays_in_weekend_nights + stays_in_week_nights == 0`): 715 records
- `lead_time > 365` days: 3,148 records (max `737` days)

## 9. Raw-Data Preservation Confirmation
- `data/raw/hotel_bookings.csv` has **not** been modified, overwritten, or filtered.
- No rows were dropped, imputed, or altered.

## 10. Known Limitations
- `agent` and `company` are numeric IDs stored as `float64` due to missing values.
- `reservation_status_date` is stored as a string (`YYYY-MM-DD`) and not parsed as `datetime64` in the raw load.
- `adr` reflects recorded Average Daily Rate and cannot be equated to actual realized hotel revenue.
