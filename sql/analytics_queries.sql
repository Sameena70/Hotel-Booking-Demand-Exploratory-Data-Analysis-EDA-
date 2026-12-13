-- 1. Top Market Segments by Booking Volume & Cancellation Rate per Year
SELECT
    arrival_date_year,
    market_segment,
    COUNT(*) AS total_bookings,
    ROUND(AVG(is_canceled) * 100.0, 2) AS cancellation_rate_pct,
    ROUND(AVG(adr), 2) AS mean_adr
FROM hotel_bookings
GROUP BY arrival_date_year, market_segment
ORDER BY arrival_date_year, total_bookings DESC;

-- 2. Top 10 Countries by Booking Volume
SELECT
    COALESCE(country, 'Unknown') AS country,
    COUNT(*) AS total_bookings,
    ROUND(AVG(is_canceled) * 100.0, 2) AS cancellation_rate_pct,
    ROUND(AVG(adr), 2) AS mean_adr
FROM hotel_bookings
GROUP BY COALESCE(country, 'Unknown')
ORDER BY total_bookings DESC
LIMIT 10;
