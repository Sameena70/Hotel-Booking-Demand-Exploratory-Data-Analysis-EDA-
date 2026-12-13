"""Edge-case, error-handling, and reliability tests (Phase 13)."""

import logging

import pandas as pd
import pytest

from src.advanced_statistics import compute_group_comparisons, compute_skewness_kurtosis
from src.data_loader import inspect_dataset, load_raw_dataset


def test_load_empty_csv_raises_value_error(tmp_path) -> None:
    logger = logging.getLogger("test_empty_csv")
    empty_file = tmp_path / "empty.csv"
    empty_file.write_text("col1,col2\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_raw_dataset(empty_file, logger)


def test_inspect_empty_dataframe() -> None:
    logger = logging.getLogger("test_empty_df")
    df = pd.DataFrame({"a": pd.Series(dtype="int64"), "b": pd.Series(dtype="str")})
    info = inspect_dataset(df, logger)
    assert info["rows"] == 0
    assert info["columns"] == 2
    assert info["duplicate_rows"] == 0


def test_skewness_kurtosis_insufficient_sample_size() -> None:
    logger = logging.getLogger("test_small_sample")
    df = pd.DataFrame({"lead_time": [10, 20]})
    res = compute_skewness_kurtosis(df, ["lead_time"], logger)
    assert res.loc[0, "note"] == "Insufficient variance or sample size"
    assert pd.isna(res.loc[0, "skewness"])


def test_group_comparisons_single_group_returns_insufficient() -> None:
    logger = logging.getLogger("test_single_group")
    df = pd.DataFrame({
        "lead_time": [10, 20, 30],
        "is_canceled": [0, 0, 0],
        "adr": [100.0, 110.0, 120.0],
        "hotel": ["City Hotel", "City Hotel", "City Hotel"],
        "customer_type": ["Transient", "Transient", "Transient"],
    })
    res = compute_group_comparisons(df, logger)
    assert (res["test_used"] == "INSUFFICIENT_GROUPS").all()
