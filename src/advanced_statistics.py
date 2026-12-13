"""Advanced statistical analysis for Hotel Booking Demand (Phase 11)."""

import logging
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats


def compute_skewness_kurtosis(
    df: pd.DataFrame, features: list[str], logger: logging.Logger
) -> pd.DataFrame:
    """Compute skewness and kurtosis safely, handling missing values and constant columns."""
    rows = []
    for col in features:
        if col not in df.columns:
            continue
        series = df[col].dropna()
        if len(series) < 3 or series.nunique() <= 1:
            rows.append({
                "feature": col,
                "count": len(series),
                "skewness": np.nan,
                "kurtosis": np.nan,
                "note": "Insufficient variance or sample size",
            })
        else:
            rows.append({
                "feature": col,
                "count": len(series),
                "skewness": round(float(stats.skew(series, bias=False)), 4),
                "kurtosis": round(float(stats.kurtosis(series, bias=False)), 4),
                "note": "OK",
            })
    result = pd.DataFrame(rows)
    logger.info("Computed skewness and kurtosis for %d features", len(result))
    return result


def compute_iqr_outliers(
    df: pd.DataFrame, features: list[str], logger: logging.Logger
) -> pd.DataFrame:
    """Compute IQR-based outlier bounds, counts, and percentages without removing data."""
    rows = []
    for col in features:
        if col not in df.columns:
            continue
        series = df[col].dropna()
        if series.empty:
            continue
        q1 = float(series.quantile(0.25))
        q3 = float(series.quantile(0.75))
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        outliers = int(((series < lower) | (series > upper)).sum())
        pct = round(outliers / len(series) * 100, 4)
        rows.append({
            "feature": col,
            "q1": round(q1, 4),
            "q3": round(q3, 4),
            "iqr": round(iqr, 4),
            "lower_bound": round(lower, 4),
            "upper_bound": round(upper, 4),
            "outlier_count": outliers,
            "outlier_pct": pct,
        })
    result = pd.DataFrame(rows)
    logger.info("Computed IQR outlier analysis for %d features", len(result))
    return result


def compute_categorical_associations(
    df: pd.DataFrame,
    pairs: list[tuple[str, str]],
    logger: logging.Logger,
) -> pd.DataFrame:
    """Run Chi-square tests of independence and compute Cramer's V."""
    rows = []
    p_values = []
    for col1, col2 in pairs:
        if col1 not in df.columns or col2 not in df.columns:
            continue
        ct = pd.crosstab(df[col1], df[col2])
        if ct.shape[0] < 2 or ct.shape[1] < 2 or ct.values.sum() == 0:
            rows.append({
                "feature_1": col1,
                "feature_2": col2,
                "chi2_stat": np.nan,
                "dof": 0,
                "p_value": np.nan,
                "cramers_v": np.nan,
                "min_expected_freq": np.nan,
                "assumption_ok": False,
            })
            p_values.append(1.0)
            continue

        chi2, p_val, dof, expected = stats.chi2_contingency(ct)
        n = ct.values.sum()
        min_dim = min(ct.shape[0] - 1, ct.shape[1] - 1)
        cramers_v = float(np.sqrt(chi2 / (n * min_dim))) if min_dim > 0 and n > 0 else 0.0
        min_exp = float(expected.min())
        rows.append({
            "feature_1": col1,
            "feature_2": col2,
            "chi2_stat": round(float(chi2), 4),
            "dof": int(dof),
            "p_value": float(p_val),
            "cramers_v": round(cramers_v, 4),
            "min_expected_freq": round(min_exp, 4),
            "assumption_ok": bool(min_exp >= 5.0),
        })
        p_values.append(float(p_val))

    res = pd.DataFrame(rows)
    if len(res) > 0 and res["p_value"].notna().all():
        res["p_value_bh_fdr"] = stats.false_discovery_control(res["p_value"].values, method="bh")
    logger.info("Completed %d categorical association tests", len(res))
    return res


def compute_group_comparisons(
    df: pd.DataFrame, logger: logging.Logger
) -> pd.DataFrame:
    """Run non-parametric group comparison tests with Benjamini-Hochberg correction."""
    comparisons = [
        ("lead_time", "is_canceled"),
        ("adr", "hotel"),
        ("lead_time", "hotel"),
        ("adr", "customer_type"),
    ]
    rows = []
    for num_col, group_col in comparisons:
        if num_col not in df.columns or group_col not in df.columns:
            continue
        sub = df[[num_col, group_col]].dropna()
        groups = [g[num_col].values for _, g in sub.groupby(group_col, observed=False) if len(g) > 0]
        if len(groups) < 2:
            rows.append({
                "numeric_feature": num_col,
                "group_feature": group_col,
                "test_used": "INSUFFICIENT_GROUPS",
                "statistic": np.nan,
                "p_value": np.nan,
                "effect_size": np.nan,
                "effect_size_type": "N/A",
            })
            continue

        if len(groups) == 2:
            u_stat, p_val = stats.mannwhitneyu(groups[0], groups[1], alternative="two-sided")
            n1, n2 = len(groups[0]), len(groups[1])
            rank_biserial = 1.0 - (2.0 * u_stat) / (n1 * n2)
            rows.append({
                "numeric_feature": num_col,
                "group_feature": group_col,
                "test_used": "Mann-Whitney U",
                "statistic": round(float(u_stat), 4),
                "p_value": float(p_val),
                "effect_size": round(float(abs(rank_biserial)), 4),
                "effect_size_type": "rank_biserial_r",
            })
        else:
            h_stat, p_val = stats.kruskal(*groups)
            n = sum(len(g) for g in groups)
            k = len(groups)
            eps_sq = (h_stat - k + 1) / (n - k) if (n - k) > 0 else 0.0
            rows.append({
                "numeric_feature": num_col,
                "group_feature": group_col,
                "test_used": "Kruskal-Wallis H",
                "statistic": round(float(h_stat), 4),
                "p_value": float(p_val),
                "effect_size": round(float(max(0.0, eps_sq)), 4),
                "effect_size_type": "epsilon_squared",
            })

    res = pd.DataFrame(rows)
    valid_mask = res["p_value"].notna()
    if valid_mask.any():
        res.loc[valid_mask, "p_value_bh_fdr"] = stats.false_discovery_control(
            res.loc[valid_mask, "p_value"].values, method="bh"
        )
    logger.info("Completed %d group comparison tests", len(res))
    return res


def compute_spearman_correlation(
    df: pd.DataFrame, features: list[str], logger: logging.Logger
) -> pd.DataFrame:
    """Compute pairwise Spearman rank correlation matrix (handles skewed data)."""
    available = [c for c in features if c in df.columns]
    if "is_canceled" in df.columns and "is_canceled" not in available:
        available = ["is_canceled"] + available
    corr = df[available].corr(method="spearman").round(4)
    logger.info("Computed Spearman correlation matrix (%dx%d)", corr.shape[0], corr.shape[1])
    return corr


def run_advanced_statistics(
    df: pd.DataFrame,
    features: list[str],
    stats_dir: Path,
    reports_dir: Path,
    logger: logging.Logger,
) -> dict[str, Any]:
    """Execute Phase 11 advanced statistical analysis and save outputs."""
    stats_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    skew_kurt_df = compute_skewness_kurtosis(df, features, logger)
    outlier_df = compute_iqr_outliers(df, features, logger)
    cat_assoc_df = compute_categorical_associations(
        df,
        [
            ("hotel", "is_canceled"),
            ("market_segment", "is_canceled"),
            ("deposit_type", "is_canceled"),
            ("customer_type", "is_canceled"),
        ],
        logger,
    )
    group_comp_df = compute_group_comparisons(df, logger)
    spearman_df = compute_spearman_correlation(df, features, logger)

    skew_kurt_df.to_csv(stats_dir / "skewness_kurtosis.csv", index=False)
    outlier_df.to_csv(stats_dir / "outlier_analysis.csv", index=False)
    cat_assoc_df.to_csv(stats_dir / "categorical_association.csv", index=False)
    group_comp_df.to_csv(stats_dir / "group_comparison_tests.csv", index=False)
    spearman_df.to_csv(stats_dir / "advanced_correlation_matrix.csv")

    report_path = reports_dir / "advanced_statistical_report.md"
    report_content = f"""# Advanced Statistical Analysis Report — Hotel Booking Demand (Phase 11)

## 1. Skewness & Kurtosis
{skew_kurt_df.to_markdown(index=False)}

## 2. IQR-Based Outlier Analysis (Non-Destructive)
Statistical outliers are retained in the dataset; extreme values (e.g., long lead times or high ADR) are not automatically errors.
{outlier_df.to_markdown(index=False)}

## 3. Categorical Association Analysis (Chi-Square & Cramér's V)
Multiple-testing correction applied using Benjamini-Hochberg FDR (`p_value_bh_fdr`).
{cat_assoc_df.to_markdown(index=False)}

## 4. Non-Parametric Group Comparison Tests
Mann-Whitney U (2 groups) and Kruskal-Wallis H (>2 groups) with Benjamini-Hochberg FDR correction. Statistical significance does not imply causation.
{group_comp_df.to_markdown(index=False)}

## 5. Spearman Rank Correlation
Saved to `outputs/statistics/advanced_correlation_matrix.csv` (pairwise complete observations).
"""
    report_path.write_text(report_content, encoding="utf-8")
    logger.info("Saved Phase 11 advanced statistical outputs and report to %s", report_path)

    return {
        "skewness_kurtosis": skew_kurt_df,
        "outliers": outlier_df,
        "categorical_association": cat_assoc_df,
        "group_comparisons": group_comp_df,
        "spearman_correlation": spearman_df,
        "report_path": report_path,
    }
