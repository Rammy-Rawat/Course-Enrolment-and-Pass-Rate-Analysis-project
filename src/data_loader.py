"""
Data loading and initial schema inspection module.

Reads the raw OULAD master CSV without mutating the source file and
produces a structured inspection summary for auditing and reporting.
"""

from pathlib import Path
from typing import Any, Dict

import pandas as pd

from src.config import EXPECTED_COLUMNS, RAW_DATA_PATH


def load_raw_dataset(filepath: Path = RAW_DATA_PATH) -> pd.DataFrame:
    """
    Load the raw OULAD CSV dataset and validate its expected columns.

    Parameters
    ----------
    filepath : Path
        Path to the raw CSV file.

    Returns
    -------
    pd.DataFrame
        Raw dataframe loaded from disk.

    Raises
    ------
    FileNotFoundError
        If the dataset file does not exist.
    ValueError
        If required columns are missing from the dataset.
    """
    if not filepath.exists():
        raise FileNotFoundError(f"Dataset not found at: {filepath}")

    df = pd.read_csv(filepath)

    missing_cols = set(EXPECTED_COLUMNS) - set(df.columns)
    if missing_cols:
        raise ValueError(f"Dataset is missing expected columns: {sorted(missing_cols)}")

    return df


def inspect_dataset(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Generate a structural and quality profile of the raw dataframe.

    Parameters
    ----------
    df : pd.DataFrame
        Raw OULAD dataframe.

    Returns
    -------
    Dict[str, Any]
        Dictionary containing row/column counts, column profiles,
        exact duplicate count, and composite key duplicate count.
    """
    key_cols = ["course_code", "presentation_label", "student_id"]

    profile_rows = []
    for col in df.columns:
        null_count = int(df[col].isna().sum())
        profile_rows.append(
            {
                "column_name": col,
                "dtype": str(df[col].dtype),
                "non_null_count": int(df[col].notna().sum()),
                "null_count": null_count,
                "null_pct": round((null_count / len(df)) * 100, 2),
                "unique_values": int(df[col].nunique(dropna=True)),
            }
        )

    return {
        "row_count": int(df.shape[0]),
        "column_count": int(df.shape[1]),
        "exact_duplicates": int(df.duplicated().sum()),
        "composite_key_duplicates": int(df.duplicated(subset=key_cols).sum()),
        "column_profile": pd.DataFrame(profile_rows),
        "memory_mb": round(df.memory_usage(deep=True).sum() / (1024 * 1024), 2),
    }
