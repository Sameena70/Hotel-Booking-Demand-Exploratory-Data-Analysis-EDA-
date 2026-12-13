"""Descriptive statistics and feature-level summary computations."""

import logging
from pathlib import Path

import pandas as pd


def compute_numerical_statistics(
    df: pd.DataFrame, features: list[str], logger: logging.Logger
) -> pd.DataFrame:
    """Compute mean, median, std, quartiles, min, max, skewness, and kurtosis."""
    available = [col for col in features if col in df.columns]
    desc = df[available].describe(percentiles=[0.25, 0.5, 0.75]).T
    desc = desc.rename(columns={"50%": "median", "25%": "q25", "75%": "q75"})
    desc["skewness"] = df[available].skew(numeric_only=True)
    desc["kurtosis"] = df[available].kurtosis(numeric_only=True)
    desc["missing"] = df[available].isnull().sum()
    desc = desc.reset_index().rename(columns={"index": "feature"})
    cols = [
        "feature", "count", "missing", "mean", "median", "std",
        "min", "q25", "q75", "max", "skewness", "kurtosis",
    ]
    result = desc[cols].round(4)
    logger.info("Computed numerical descriptive statistics for %d features", len(available))
    return result


def compute_categorical_statistics(
    df: pd.DataFrame, features: list[str], logger: logging.Logger
) -> dict[str, pd.DataFrame]:
    """Compute value counts and percentages for categorical features."""
    summaries: dict[str, pd.DataFrame] = {}
    for col in features:
        if col not in df.columns:
            continue
        counts = df[col].fillna("Missing").value_counts()
        pcts = (counts / len(df) * 100).round(2)
        summaries[col] = pd.DataFrame({
            col: counts.index,
            "count": counts.values,
            "percentage": pcts.values,
        })
    logger.info("Computed categorical summaries for %d features", len(summaries))
    return summaries


def compute_correlation_matrix(
    df: pd.DataFrame, features: list[str], logger: logging.Logger
) -> pd.DataFrame:
    """Compute Pearson correlation matrix for numerical features."""
    available = [col for col in features if col in df.columns]
    if "is_canceled" in df.columns and "is_canceled" not in available:
        available = ["is_canceled"] + available
    corr = df[available].corr(method="pearson").round(4)
    logger.info("Computed Pearson correlation matrix (%dx%d)", corr.shape[0], corr.shape[1])
    return corr


def save_statistics(
    schema_df: pd.DataFrame,
    num_stats: pd.DataFrame,
    corr_matrix: pd.DataFrame,
    cat_stats: dict[str, pd.DataFrame],
    stats_dir: Path,
    logger: logging.Logger,
) -> None:
    """Persist computed statistics tables to CSV."""
    stats_dir.mkdir(parents=True, exist_ok=True)
    schema_df.to_csv(stats_dir / "schema_and_missing_values.csv", index=False)
    num_stats.to_csv(stats_dir / "numerical_descriptive_stats.csv", index=False)
    corr_matrix.to_csv(stats_dir / "correlation_matrix.csv")

    cat_combined = []
    for col, cdf in cat_stats.items():
        temp = cdf.copy()
        temp.insert(0, "feature", col)
        temp = temp.rename(columns={col: "category"})
        cat_combined.append(temp)
    if cat_combined:
        pd.concat(cat_combined, ignore_index=True).to_csv(
            stats_dir / "categorical_value_counts.csv", index=False
        )
    logger.info("Saved statistical outputs to %s", stats_dir)
