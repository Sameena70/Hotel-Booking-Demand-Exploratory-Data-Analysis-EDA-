"""Main entry point for the Hotel Booking Demand EDA pipeline."""

import argparse
import sys
import time

import pandas as pd

from config import settings
from src.advanced_statistics import run_advanced_statistics
from src.data_loader import inspect_dataset, load_raw_dataset
from src.data_quality import run_data_quality_framework
from src.eda_analyzer import (
    analyze_booking_patterns,
    analyze_yoy_and_cohorts,
    detect_anomalies,
    save_eda_summaries,
)
from src.logger import setup_logger
from src.report_generator import generate_findings_report
from src.sql_analytics import run_sql_analytics
from src.statistics_analyzer import (
    compute_categorical_statistics,
    compute_correlation_matrix,
    compute_numerical_statistics,
    save_statistics,
)
from src.visualizer import (
    plot_adr_trends_by_hotel_and_month,
    plot_booking_and_cancellation_patterns,
    plot_booking_behavior_heatmap,
    plot_cancellation_by_segments_and_deposit,
    plot_correlation_heatmap,
    plot_interactive_monthly_plotly,
    plot_lead_time_and_adr_by_cancellation,
    plot_numerical_boxplots,
    plot_numerical_histograms,
    plot_pairplot,
    plot_repeat_guest_and_special_requests,
    plot_stay_duration_by_hotel,
    plot_yoy_and_lead_time_cohorts,
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments for selective pipeline execution."""
    parser = argparse.ArgumentParser(description="Hotel Booking Demand EDA Pipeline")
    parser.add_argument(
        "--stage",
        choices=["all", "quality", "stats", "viz"],
        default="all",
        help="Pipeline stage to run (default: all)",
    )
    parser.add_argument(
        "--sample-size",
        type=int,
        default=settings.PAIRPLOT_SAMPLE_SIZE,
        help=f"Pairplot random sample size (default: {settings.PAIRPLOT_SAMPLE_SIZE})",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Execute the Task 2 EDA pipeline (all or selected stage)."""
    args = parse_args(argv)
    logger = setup_logger(settings.LOGS_DIR)
    logger.info("Starting Hotel Booking Demand EDA pipeline (stage=%s)", args.stage)

    try:
        pipeline_start = time.perf_counter()
        timings = []

        settings.VIZ_DIR.mkdir(parents=True, exist_ok=True)
        settings.STATS_DIR.mkdir(parents=True, exist_ok=True)
        settings.REPORTS_DIR.mkdir(parents=True, exist_ok=True)

        # 1. Load & inspect raw dataset (kept unmodified)
        t0 = time.perf_counter()
        df = load_raw_dataset(settings.RAW_DATA_PATH, logger)
        inspection = inspect_dataset(df, logger)
        timings.append({"stage": "data_loading_and_inspection", "duration_sec": round(time.perf_counter() - t0, 4)})

        # 1b. Automated Data Quality Framework
        if args.stage in ("all", "quality"):
            t0 = time.perf_counter()
            run_data_quality_framework(
                df,
                settings.EXPECTED_COLUMNS,
                settings.NON_NEGATIVE_COLUMNS,
                settings.MONTH_ORDER,
                settings.QUALITY_DIR,
                settings.REPORTS_DIR,
                logger,
            )
            timings.append({"stage": "data_quality_checks", "duration_sec": round(time.perf_counter() - t0, 4)})

        if args.stage == "quality":
            logger.info("Quality stage completed.")
            return 0

        # 2. Descriptive statistics & correlation matrix
        t0 = time.perf_counter()
        num_stats = compute_numerical_statistics(df, settings.NUMERICAL_FEATURES, logger)
        cat_stats = compute_categorical_statistics(df, settings.CATEGORICAL_FEATURES, logger)
        corr_matrix = compute_correlation_matrix(df, settings.NUMERICAL_FEATURES, logger)
        save_statistics(
            inspection["schema_summary"],
            num_stats,
            corr_matrix,
            cat_stats,
            settings.STATS_DIR,
            logger,
        )
        timings.append({"stage": "descriptive_statistics", "duration_sec": round(time.perf_counter() - t0, 4)})

        # 2b. Phase 11 Advanced Statistical Analysis
        t0 = time.perf_counter()
        run_advanced_statistics(
            df, settings.NUMERICAL_FEATURES, settings.STATS_DIR, settings.REPORTS_DIR, logger
        )
        timings.append({"stage": "advanced_statistics", "duration_sec": round(time.perf_counter() - t0, 4)})

        # 3. Booking/cancellation patterns & anomalies
        t0 = time.perf_counter()
        patterns = analyze_booking_patterns(df, settings.MONTH_ORDER, logger)
        anomalies = detect_anomalies(df, logger)
        save_eda_summaries(patterns, anomalies, settings.STATS_DIR, logger)
        analyze_yoy_and_cohorts(df, settings.STATS_DIR, logger)
        run_sql_analytics(df, settings.BASE_DIR / "sql" / "analytics_queries.sql", settings.STATS_DIR, logger)
        timings.append({"stage": "eda_patterns_and_anomalies", "duration_sec": round(time.perf_counter() - t0, 4)})

        # 4. Visualizations
        t0 = time.perf_counter()
        plot_numerical_histograms(df, settings.NUMERICAL_FEATURES, settings.VIZ_DIR, logger)
        plot_numerical_boxplots(df, settings.NUMERICAL_FEATURES, settings.VIZ_DIR, logger)
        plot_pairplot(
            df,
            settings.PAIRPLOT_FEATURES,
            args.sample_size,
            settings.RANDOM_SEED,
            settings.VIZ_DIR,
            logger,
        )
        plot_correlation_heatmap(corr_matrix, settings.VIZ_DIR, logger)
        plot_booking_and_cancellation_patterns(df, settings.MONTH_ORDER, settings.VIZ_DIR, logger)
        plot_lead_time_and_adr_by_cancellation(df, settings.VIZ_DIR, logger)
        plot_interactive_monthly_plotly(df, settings.MONTH_ORDER, settings.VIZ_DIR, logger)
        plot_cancellation_by_segments_and_deposit(df, settings.VIZ_DIR, logger)
        plot_adr_trends_by_hotel_and_month(df, settings.MONTH_ORDER, settings.VIZ_DIR, logger)
        plot_repeat_guest_and_special_requests(df, settings.VIZ_DIR, logger)
        plot_booking_behavior_heatmap(df, settings.MONTH_ORDER, settings.VIZ_DIR, logger)
        plot_stay_duration_by_hotel(df, settings.VIZ_DIR, logger)
        plot_yoy_and_lead_time_cohorts(df, settings.VIZ_DIR, logger)
        timings.append({"stage": "visualization_generation", "duration_sec": round(time.perf_counter() - t0, 4)})

        # 5. Final findings report
        t0 = time.perf_counter()
        generate_findings_report(
            inspection, num_stats, patterns, anomalies, settings.REPORTS_DIR, logger
        )
        timings.append({"stage": "report_generation", "duration_sec": round(time.perf_counter() - t0, 4)})

        total_sec = round(time.perf_counter() - pipeline_start, 4)
        timings.append({"stage": "total_pipeline", "duration_sec": total_sec})

        perf_df = pd.DataFrame(timings)
        perf_df.to_csv(settings.STATS_DIR / "performance_metrics.csv", index=False)
        perf_report = (
            "# Pipeline Performance Report (Phase 13)\n\n"
            f"- **Total Execution Time:** {total_sec} seconds\n\n"
            "## Stage Breakdown\n"
            f"{perf_df.to_markdown(index=False)}\n"
        )
        (settings.REPORTS_DIR / "performance_report.md").write_text(perf_report, encoding="utf-8")

        logger.info("EDA pipeline completed successfully in %.2f seconds.", total_sec)
        return 0
    except Exception:
        logger.exception("EDA pipeline failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
