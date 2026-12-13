"""Unit tests for Phase 11 advanced statistical analysis."""

import logging

import numpy as np
import pandas as pd
import pytest

from src.advanced_statistics import (
    compute_categorical_associations,
    compute_group_comparisons,
    compute_iqr_outliers,
    compute_skewness_kurtosis,
    compute_spearman_correlation,
)


@pytest.fixture
def adv_df() -> pd.DataFrame:
    """Create a synthetic DataFrame for testing advanced statistics."""
    return pd.DataFrame({
        "lead_time": [10, 12, 15, 18, 20, 22, 25, 300, 14, 16],
        "adr": [80.0, 85.0, 90.0, 95.0, 100.0, 105.0, 110.0, 115.0, 120.0, np.nan],
        "constant_col": [5, 5, 5, 5, 5, 5, 5, 5, 5, 5],
        "is_canceled": [0, 0, 0, 0, 0, 1, 1, 1, 1, 1],
        "hotel": [
            "City Hotel", "City Hotel", "City Hotel", "City Hotel", "City Hotel",
            "Resort Hotel", "Resort Hotel", "Resort Hotel", "Resort Hotel", "Resort Hotel",
        ],
        "customer_type": [
            "Transient", "Transient", "Contract", "Contract", "Group",
            "Transient", "Transient", "Contract", "Group", "Group",
        ],
    })


def test_skewness_kurtosis_handles_constant_and_missing(adv_df: pd.DataFrame) -> None:
    logger = logging.getLogger("test_skew")
    res = compute_skewness_kurtosis(adv_df, ["lead_time", "adr", "constant_col"], logger)
    assert res.loc[res["feature"] == "lead_time", "note"].iloc[0] == "OK"
    assert res.loc[res["feature"] == "adr", "count"].iloc[0] == 9
    assert pd.isna(res.loc[res["feature"] == "constant_col", "skewness"].iloc[0])


def test_iqr_outliers_detects_extreme_value(adv_df: pd.DataFrame) -> None:
    logger = logging.getLogger("test_iqr")
    res = compute_iqr_outliers(adv_df, ["lead_time"], logger)
    assert res.loc[0, "outlier_count"] == 1
    assert res.loc[0, "outlier_pct"] == 10.0


def test_categorical_associations_chi2_and_cramers_v(adv_df: pd.DataFrame) -> None:
    logger = logging.getLogger("test_chi2")
    res = compute_categorical_associations(adv_df, [("hotel", "is_canceled")], logger)
    assert len(res) == 1
    assert res.loc[0, "cramers_v"] > 0.5
    assert "p_value_bh_fdr" in res.columns


def test_group_comparisons_and_fdr(adv_df: pd.DataFrame) -> None:
    logger = logging.getLogger("test_group")
    res = compute_group_comparisons(adv_df, logger)
    assert "Mann-Whitney U" in res["test_used"].values
    assert "Kruskal-Wallis H" in res["test_used"].values
    assert "p_value_bh_fdr" in res.columns


def test_spearman_correlation(adv_df: pd.DataFrame) -> None:
    logger = logging.getLogger("test_spearman")
    corr = compute_spearman_correlation(adv_df, ["lead_time", "adr"], logger)
    assert corr.loc["lead_time", "lead_time"] == 1.0
    assert "is_canceled" in corr.columns
