"""
Data cleaning, validation, feature engineering, and database-neutral CSV export module.

Applies transparent, domain-grounded preprocessing to the OULAD dataset:
- Preserves structural NULLs (e.g., unregistration day for non-withdrawn
  students, average score when zero scored assessments exist) instead of
  fabricating imputed values.
- Converts nullable float day columns to nullable Int64 for clean SQL import.
- Flags data-quality anomalies (withdrawal consistency, missing registration
  days, missing assessment scores) for downstream filtering.
- Adds derived analytical indicators (pass/fail/withdrawal flags, repeat
  attempt buckets, VLE engagement tiers, chronological presentation key).
"""

from pathlib import Path
from typing import Any, Dict, Tuple

import numpy as np
import pandas as pd

from src.config import CLEAN_DATA_PATH


def _categorise_attempts(attempts: int) -> str:
    """Map previous_attempts count to an analytical bucket."""
    if attempts == 0:
        return "0 (First Attempt)"
    if attempts == 1:
        return "1 (Second Attempt)"
    return "2+ (Multiple Repeats)"


def _categorise_vle_engagement(clicks: int) -> str:
    """Segment students into interpretable VLE click-volume tiers."""
    if clicks == 0:
        return "Zero Activity (0)"
    if clicks <= 300:
        return "Low (1-300)"
    if clicks <= 1000:
        return "Moderate (301-1000)"
    if clicks <= 2500:
        return "High (1001-2500)"
    return "Very High (>2500)"


def clean_oulad_dataset(raw_df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Clean the raw OULAD dataframe and engineer analytical features.

    Parameters
    ----------
    raw_df : pd.DataFrame
        Raw dataframe loaded from OULAD_Project_Core_Master.csv.

    Returns
    -------
    Tuple[pd.DataFrame, Dict[str, Any]]
        Cleaned dataframe and a cleaning audit dictionary summarising
        all transformations and record counts.
    """
    df = raw_df.copy()
    initial_rows = len(df)

    # 1. Standardise string columns (strip accidental leading/trailing whitespace)
    object_cols = df.select_dtypes(include=["object"]).columns.tolist()
    for col in object_cols:
        df[col] = df[col].astype("string").str.strip()

    # 2. Check and remove exact or composite-key duplicates if any exist
    exact_dups = int(df.duplicated().sum())
    if exact_dups > 0:
        df = df.drop_duplicates().reset_index(drop=True)

    key_cols = ["course_code", "presentation_label", "student_id"]
    key_dups = int(df.duplicated(subset=key_cols).sum())
    if key_dups > 0:
        df = df.drop_duplicates(subset=key_cols, keep="first").reset_index(drop=True)

    # 3. Cast day-offset columns from float64 to nullable Int64
    #    (avoids unnecessary decimal suffixes while preserving NULLs).
    df["registration_day_from_start"] = df["registration_day_from_start"].round().astype("Int64")
    df["unregistration_day_from_start"] = df["unregistration_day_from_start"].round().astype("Int64")

    # Round average assessment score to 2 decimals; preserve NaN as NULL
    df["average_assessment_score_0_100"] = df["average_assessment_score_0_100"].round(2)

    # 4. Data-quality flags (stored as portable 1/0 integers for database loading).
    df["is_registration_day_missing"] = df["registration_day_from_start"].isna().astype(int)
    df["is_withdrawal_consistent"] = (
        df["withdrawal_data_check"].str.startswith("Consistent").astype(int)
    )
    df["has_assessment_score"] = (df["assessment_scores_available"] > 0).astype(int)
    df["has_missing_score_submission"] = (
        df["assessment_submissions_missing_score"] > 0
    ).astype(int)

    # 5. Outcome indicator flags
    df["is_pass_overall"] = df["final_result"].isin(["Pass", "Distinction"]).astype(int)
    df["is_distinction"] = (df["final_result"] == "Distinction").astype(int)
    df["is_pass_only"] = (df["final_result"] == "Pass").astype(int)
    df["is_fail"] = (df["final_result"] == "Fail").astype(int)
    df["is_withdrawn"] = (df["final_result"] == "Withdrawn").astype(int)
    df["is_completed"] = (df["final_result"] != "Withdrawn").astype(int)

    # 6. Repeat attempt features
    df["is_repeat_attempt"] = (df["previous_attempts"] > 0).astype(int)
    df["attempt_group"] = df["previous_attempts"].apply(_categorise_attempts)

    # 7. VLE engagement features
    df["vle_clicks_per_active_day"] = np.where(
        df["vle_active_days"] > 0,
        (df["vle_total_clicks"] / df["vle_active_days"]).round(2),
        0.0,
    )
    df["vle_engagement_tier"] = df["vle_total_clicks"].apply(_categorise_vle_engagement)

    # 8. Chronological presentation sort key (e.g., Feb-13 -> 201302, Oct-13 -> 201310)
    term_month = np.where(df["presentation_term"] == "February", 2, 10)
    df["presentation_sort_key"] = df["presentation_year"] * 100 + term_month

    # 9. Logical consistency audit metrics
    audit = {
        "initial_rows": initial_rows,
        "final_rows": len(df),
        "exact_duplicates_removed": exact_dups,
        "key_duplicates_removed": key_dups,
        "missing_registration_days": int(df["is_registration_day_missing"].sum()),
        "missing_unregistration_days": int(df["unregistration_day_from_start"].isna().sum()),
        "missing_avg_scores": int(df["average_assessment_score_0_100"].isna().sum()),
        "inconsistent_withdrawal_records": int((df["is_withdrawal_consistent"] == 0).sum()),
        "submissions_with_missing_scores": int((df["has_missing_score_submission"] == 1).sum()),
        "unreg_before_reg_count": int(
            (df["unregistration_day_from_start"] < df["registration_day_from_start"])
            .fillna(False)
            .sum()
        ),
        "score_out_of_bounds_count": int(
            (
                (df["average_assessment_score_0_100"] < 0)
                | (df["average_assessment_score_0_100"] > 100)
            )
            .fillna(False)
            .sum()
        ),
    }

    return df, audit


def export_cleaned_csv(df: pd.DataFrame, output_path: Path = CLEAN_DATA_PATH) -> Path:
    """
    Export the cleaned dataframe as a database-neutral UTF-8 CSV.

    Empty fields represent missing values. The Oracle loader converts them to
    SQL NULL; other database loaders can apply their own NULL handling.

    Parameters
    ----------
    df : pd.DataFrame
        Cleaned OULAD dataframe.
    output_path : Path
        Destination CSV path.

    Returns
    -------
    Path
        Path to the written CSV file.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False, encoding="utf-8", na_rep="")
    return output_path


def export_for_sql_server(df: pd.DataFrame, output_path: Path = CLEAN_DATA_PATH) -> Path:
    """Backward-compatible alias for older project notebooks/scripts.

    The CSV format is database-neutral; the Oracle implementation uses the
    same file via ``sql/02_load_staging.py``.
    """
    return export_cleaned_csv(df, output_path)
