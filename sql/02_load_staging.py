"""Load the cleaned OULAD CSV into Oracle STG_OULAD_RAW.

Requires environment variables ORACLE_USER, ORACLE_PASSWORD and ORACLE_DSN.
Use --replace only when you intentionally want to replace existing staging rows.
The script uses python-oracledb's Thin mode; Oracle Client is not required.
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

import oracledb

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = PROJECT_ROOT / "outputs" / "data" / "oulad_cleaned_sql_ready.csv"
TABLE_NAME = "STG_OULAD_RAW"
BATCH_SIZE = 1000

COLUMNS = [
    "course_code", "course_domain", "course_name", "presentation_year",
    "presentation_term", "presentation_label", "student_id", "previous_attempts",
    "registration_day_from_start", "unregistration_day_from_start", "withdrawal_data_check",
    "final_result", "assessments_defined", "assessment_submission_records",
    "assessment_scores_available", "assessment_submissions_missing_score",
    "assessment_submission_gap", "average_assessment_score_0_100", "vle_total_clicks",
    "vle_active_days", "is_registration_day_missing", "is_withdrawal_consistent",
    "has_assessment_score", "has_missing_score_submission", "is_pass_overall",
    "is_distinction", "is_pass_only", "is_fail", "is_withdrawn", "is_completed",
    "is_repeat_attempt", "attempt_group", "vle_clicks_per_active_day",
    "vle_engagement_tier", "presentation_sort_key",
]

INTEGER_COLUMNS = {
    "presentation_year", "student_id", "previous_attempts", "registration_day_from_start",
    "unregistration_day_from_start", "assessments_defined", "assessment_submission_records",
    "assessment_scores_available", "assessment_submissions_missing_score",
    "assessment_submission_gap", "vle_total_clicks", "vle_active_days",
    "is_registration_day_missing", "is_withdrawal_consistent", "has_assessment_score",
    "has_missing_score_submission", "is_pass_overall", "is_distinction", "is_pass_only",
    "is_fail", "is_withdrawn", "is_completed", "is_repeat_attempt", "presentation_sort_key",
}
DECIMAL_COLUMNS = {"average_assessment_score_0_100", "vle_clicks_per_active_day"}


def parse_value(column: str, raw_value: str | None) -> Any:
    """Convert CSV text to a Python value suitable for an Oracle bind variable."""
    if raw_value is None or raw_value.strip() == "":
        return None  # Oracle NULL; preserves structural missing values.
    value = raw_value.strip()
    if column in INTEGER_COLUMNS:
        number = Decimal(value)
        if number != number.to_integral_value():
            raise ValueError(f"Expected integer in {column}, received {value!r}")
        return int(number)
    if column in DECIMAL_COLUMNS:
        try:
            return Decimal(value)
        except InvalidOperation as exc:
            raise ValueError(f"Invalid decimal in {column}: {value!r}") from exc
    return value


def build_insert_sql() -> str:
    column_sql = ", ".join(col.upper() for col in COLUMNS)
    bind_sql = ", ".join(f":{index}" for index in range(1, len(COLUMNS) + 1))
    return f"INSERT INTO {TABLE_NAME} ({column_sql}) VALUES ({bind_sql})"


def load_csv(connection: oracledb.Connection, replace: bool) -> int:
    if not CSV_PATH.is_file():
        raise FileNotFoundError(f"Cleaned CSV not found: {CSV_PATH}")

    cursor = connection.cursor()
    try:
        cursor.execute(f"SELECT COUNT(*) FROM {TABLE_NAME}")
        existing_rows = int(cursor.fetchone()[0])
        if existing_rows and not replace:
            raise RuntimeError(
                f"{TABLE_NAME} already contains {existing_rows:,} rows. "
                "Re-run with --replace only if you intend to replace the staging data."
            )
        if replace:
            cursor.execute(f"DELETE FROM {TABLE_NAME}")

        insert_sql = build_insert_sql()
        batch: list[tuple[Any, ...]] = []
        total_loaded = 0

        with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as csv_file:
            reader = csv.DictReader(csv_file)
            actual_columns = reader.fieldnames or []
            if actual_columns != COLUMNS:
                raise ValueError(
                    "CSV headers/order do not match the expected 35-column staging schema.\n"
                    f"Expected: {COLUMNS}\nReceived: {actual_columns}"
                )

            for line_number, record in enumerate(reader, start=2):
                try:
                    batch.append(tuple(parse_value(col, record.get(col)) for col in COLUMNS))
                except Exception as exc:
                    raise ValueError(f"CSV row {line_number}: {exc}") from exc

                if len(batch) >= BATCH_SIZE:
                    cursor.executemany(insert_sql, batch)
                    total_loaded += len(batch)
                    print(f"Loaded {total_loaded:,} staging rows...", flush=True)
                    batch.clear()

            if batch:
                cursor.executemany(insert_sql, batch)
                total_loaded += len(batch)

        connection.commit()
        print(f"Successfully loaded {total_loaded:,} rows into {TABLE_NAME}.")
        return total_loaded
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Load the OULAD cleaned CSV into Oracle staging.")
    parser.add_argument(
        "--replace", action="store_true",
        help="Delete existing staging rows before loading the CSV.",
    )
    args = parser.parse_args()

    user = os.getenv("ORACLE_USER")
    password = os.getenv("ORACLE_PASSWORD")
    dsn = os.getenv("ORACLE_DSN")
    missing = [name for name, value in {
        "ORACLE_USER": user, "ORACLE_PASSWORD": password, "ORACLE_DSN": dsn
    }.items() if not value]
    if missing:
        print("Missing environment variables: " + ", ".join(missing), file=sys.stderr)
        print("Set them in PowerShell before running this script.", file=sys.stderr)
        return 2

    try:
        with oracledb.connect(user=user, password=password, dsn=dsn) as connection:
            print(f"Connected to Oracle as {user} using DSN {dsn}.")
            load_csv(connection, replace=args.replace)
        return 0
    except Exception as exc:
        print(f"Oracle staging load failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
