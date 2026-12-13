"""Dataset loading and initial inspection utilities."""

import logging
from pathlib import Path
from typing import Any

import pandas as pd


def load_raw_dataset(filepath: Path, logger: logging.Logger) -> pd.DataFrame:
    """Load the raw hotel bookings CSV without modifying the source file."""
    if not filepath.exists():
        raise FileNotFoundError(
            f"Raw dataset not found at {filepath}. "
            "See README.md for dataset acquisition instructions."
        )
    logger.info("Loading raw dataset from %s", filepath)
    df = pd.read_csv(filepath, low_memory=False)
    if df.empty:
        raise ValueError(f"Loaded dataset from {filepath} is empty.")
    logger.info("Dataset loaded: %d rows, %d columns", df.shape[0], df.shape[1])
    return df


def inspect_dataset(df: pd.DataFrame, logger: logging.Logger) -> dict[str, Any]:
    """Inspect dimensions, column names, data types, missing values, and duplicates."""
    missing_counts = df.isnull().sum()
    missing_pct = (missing_counts / len(df)) * 100
    missing_df = (
        pd.DataFrame({
            "column": missing_counts.index,
            "dtype": df.dtypes.astype(str).values,
            "missing_count": missing_counts.values,
            "missing_pct": missing_pct.round(4).values,
            "non_null_count": df.notnull().sum().values,
            "unique_count": df.nunique(dropna=True).values,
        })
        .sort_values(by="missing_count", ascending=False)
        .reset_index(drop=True)
    )

    duplicate_rows = int(df.duplicated().sum())
    info: dict[str, Any] = {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "column_names": list(df.columns),
        "duplicate_rows": duplicate_rows,
        "memory_mb": round(float(df.memory_usage(deep=True).sum()) / (1024 * 1024), 2),
        "schema_summary": missing_df,
    }
    logger.info(
        "Inspection complete: %d rows, %d cols, %d exact duplicate rows, %.2f MB in memory",
        info["rows"],
        info["columns"],
        duplicate_rows,
        info["memory_mb"],
    )
    return info
