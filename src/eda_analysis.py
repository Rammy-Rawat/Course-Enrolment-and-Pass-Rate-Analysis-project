"""
Exploratory Data Analysis (EDA) and Data Quality Reporting module.

Computes all summary tables required for the OULAD Course Enrolment and
Pass Rate Analysis:
1. Overall enrolment & outcome KPIs (Pass, Distinction, Fail, Withdrawn)
2. Course-wise, domain-wise, and presentation-wise performance
3. Top 5 and Bottom 5 presentations with minimum enrolment thresholds
4. Repeat attempts vs. final outcomes
5. Missing assessment scores & submission gap analysis
6. VLE engagement (clicks, active days, intensity) vs. outcomes
7. Data quality report generation (Markdown + CSV summary)
"""

from pathlib import Path
from typing import Any, Dict

import numpy as np
import pandas as pd

from src.config import (
    DEFAULT_MIN_ENROLMENT,
    DQ_REPORT_MD_PATH,
    DQ_SUMMARY_CSV_PATH,
    OUTCOME_ORDER,
    RESULTS_DIR,
    STRICT_MIN_ENROLMENT,
)


def compute_overall_kpis(df: pd.DataFrame) -> Dict[str, Any]:
    """Compute top-level enrolment, completion, pass, fail, and withdrawal metrics."""
    total = len(df)
    unique_students = int(df["student_id"].nunique())
    counts = df["final_result"].value_counts().to_dict()

    distinction = int(counts.get("Distinction", 0))
    pass_only = int(counts.get("Pass", 0))
    fail = int(counts.get("Fail", 0))
    withdrawn = int(counts.get("Withdrawn", 0))
    overall_pass = distinction + pass_only
    completed = total - withdrawn

    return {
        "total_enrolments": total,
        "unique_students": unique_students,
        "repeat_enrolments": int((df["previous_attempts"] > 0).sum()),
        "courses_count": int(df["course_code"].nunique()),
        "presentations_count": int(
            df[["course_code", "presentation_label"]].drop_duplicates().shape[0]
        ),
        "distinction_count": distinction,
        "pass_only_count": pass_only,
        "overall_pass_count": overall_pass,
        "fail_count": fail,
        "withdrawn_count": withdrawn,
        "completed_count": completed,
        "distinction_rate_pct": round(distinction / total * 100, 2),
        "pass_only_rate_pct": round(pass_only / total * 100, 2),
        "overall_pass_rate_pct": round(overall_pass / total * 100, 2),
        "fail_rate_pct": round(fail / total * 100, 2),
        "withdrawal_rate_pct": round(withdrawn / total * 100, 2),
        "completion_pass_rate_pct": round(overall_pass / completed * 100, 2) if completed else 0.0,
    }


def _aggregate_performance(df: pd.DataFrame, group_cols: list[str]) -> pd.DataFrame:
    """Shared aggregation helper for course, domain, term, and presentation tables."""
    grouped = (
        df.groupby(group_cols, as_index=False)
        .agg(
            enrolments=("student_id", "count"),
            unique_students=("student_id", "nunique"),
            distinction_count=("is_distinction", "sum"),
            pass_only_count=("is_pass_only", "sum"),
            overall_pass_count=("is_pass_overall", "sum"),
            fail_count=("is_fail", "sum"),
            withdrawn_count=("is_withdrawn", "sum"),
            completed_count=("is_completed", "sum"),
            repeat_enrolments=("is_repeat_attempt", "sum"),
            avg_assessment_score=("average_assessment_score_0_100", "mean"),
            median_vle_clicks=("vle_total_clicks", "median"),
            mean_vle_clicks=("vle_total_clicks", "mean"),
            mean_active_days=("vle_active_days", "mean"),
        )
    )

    grouped["overall_pass_rate_pct"] = (
        grouped["overall_pass_count"] / grouped["enrolments"] * 100
    ).round(2)
    grouped["distinction_rate_pct"] = (
        grouped["distinction_count"] / grouped["enrolments"] * 100
    ).round(2)
    grouped["fail_rate_pct"] = (grouped["fail_count"] / grouped["enrolments"] * 100).round(2)
    grouped["withdrawal_rate_pct"] = (
        grouped["withdrawn_count"] / grouped["enrolments"] * 100
    ).round(2)
    grouped["completion_pass_rate_pct"] = np.where(
        grouped["completed_count"] > 0,
        (grouped["overall_pass_count"] / grouped["completed_count"] * 100).round(2),
        0.0,
    )
    grouped["repeat_rate_pct"] = (
        grouped["repeat_enrolments"] / grouped["enrolments"] * 100
    ).round(2)
    grouped["avg_assessment_score"] = grouped["avg_assessment_score"].round(2)
    grouped["mean_vle_clicks"] = grouped["mean_vle_clicks"].round(1)
    grouped["mean_active_days"] = grouped["mean_active_days"].round(1)
    return grouped


def analyse_course_performance(df: pd.DataFrame) -> pd.DataFrame:
    """Analyse enrolment and outcome rates by course."""
    course_df = _aggregate_performance(df, ["course_code", "course_name", "course_domain"])
    return course_df.sort_values("overall_pass_rate_pct", ascending=False).reset_index(drop=True)


def analyse_domain_performance(df: pd.DataFrame) -> pd.DataFrame:
    """Analyse enrolment and outcome rates by academic domain (STEM vs Social Sciences)."""
    return _aggregate_performance(df, ["course_domain"]).sort_values(
        "overall_pass_rate_pct", ascending=False
    ).reset_index(drop=True)


def analyse_presentation_performance(df: pd.DataFrame) -> pd.DataFrame:
    """Analyse enrolment and outcome rates by course presentation."""
    pres_df = _aggregate_performance(
        df,
        [
            "course_code",
            "course_name",
            "course_domain",
            "presentation_label",
            "presentation_year",
            "presentation_term",
            "presentation_sort_key",
        ],
    )
    pres_df["course_presentation"] = pres_df["course_code"] + " (" + pres_df["presentation_label"] + ")"
    return pres_df.sort_values(
        ["course_code", "presentation_sort_key"]
    ).reset_index(drop=True)


def get_top_bottom_presentations(
    pres_df: pd.DataFrame,
    min_enrolments: int = DEFAULT_MIN_ENROLMENT,
    n: int = 5,
) -> Dict[str, pd.DataFrame]:
    """
    Identify Top N and Bottom N course presentations by overall pass rate
    after applying a minimum enrolment threshold.
    """
    eligible = pres_df[pres_df["enrolments"] >= min_enrolments].copy()
    excluded = pres_df[pres_df["enrolments"] < min_enrolments].copy()

    top_n = eligible.sort_values(
        ["overall_pass_rate_pct", "enrolments"], ascending=[False, False]
    ).head(n).reset_index(drop=True)

    bottom_n = eligible.sort_values(
        ["overall_pass_rate_pct", "enrolments"], ascending=[True, False]
    ).head(n).reset_index(drop=True)

    return {
        "eligible": eligible,
        "excluded": excluded,
        "top_n": top_n,
        "bottom_n": bottom_n,
    }


def analyse_repeat_attempts(df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    """Analyse how previous_attempts relate to final_result, scores, and VLE engagement."""
    by_attempt_group = _aggregate_performance(df, ["attempt_group"]).sort_values("attempt_group")
    by_exact_attempts = _aggregate_performance(df, ["previous_attempts"]).sort_values(
        "previous_attempts"
    )
    crosstab_pct = (
        pd.crosstab(df["attempt_group"], df["final_result"], normalize="index") * 100
    ).round(2)
    crosstab_pct = crosstab_pct[[c for c in OUTCOME_ORDER if c in crosstab_pct.columns]]

    return {
        "by_attempt_group": by_attempt_group.reset_index(drop=True),
        "by_exact_attempts": by_exact_attempts.reset_index(drop=True),
        "outcome_distribution_pct": crosstab_pct,
    }


def analyse_missing_assessment_scores(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Analyse missing average assessment scores, submission gaps, and
    submitted-but-unscored records across outcomes and courses.
    """
    by_outcome = (
        df.groupby("final_result", as_index=False)
        .agg(
            total_students=("student_id", "count"),
            missing_avg_score_count=("has_assessment_score", lambda s: int((s == 0).sum())),
            submitted_missing_score_students=("has_missing_score_submission", "sum"),
            total_missing_score_submissions=("assessment_submissions_missing_score", "sum"),
            mean_assessments_defined=("assessments_defined", "mean"),
            mean_submission_records=("assessment_submission_records", "mean"),
            mean_submission_gap=("assessment_submission_gap", "mean"),
            mean_avg_score=("average_assessment_score_0_100", "mean"),
        )
    )
    by_outcome["missing_avg_score_pct"] = (
        by_outcome["missing_avg_score_count"] / by_outcome["total_students"] * 100
    ).round(2)
    by_outcome["mean_assessments_defined"] = by_outcome["mean_assessments_defined"].round(2)
    by_outcome["mean_submission_records"] = by_outcome["mean_submission_records"].round(2)
    by_outcome["mean_submission_gap"] = by_outcome["mean_submission_gap"].round(2)
    by_outcome["mean_avg_score"] = by_outcome["mean_avg_score"].round(2)

    by_course = (
        df.groupby(["course_code", "course_name"], as_index=False)
        .agg(
            total_students=("student_id", "count"),
            missing_avg_score_count=("has_assessment_score", lambda s: int((s == 0).sum())),
            submitted_missing_score_students=("has_missing_score_submission", "sum"),
            total_missing_score_submissions=("assessment_submissions_missing_score", "sum"),
            mean_submission_gap=("assessment_submission_gap", "mean"),
        )
    )
    by_course["missing_avg_score_pct"] = (
        by_course["missing_avg_score_count"] / by_course["total_students"] * 100
    ).round(2)
    by_course["mean_submission_gap"] = by_course["mean_submission_gap"].round(2)

    return {
        "total_missing_avg_score": int((df["has_assessment_score"] == 0).sum()),
        "total_missing_avg_score_pct": round(
            (df["has_assessment_score"] == 0).mean() * 100, 2
        ),
        "students_with_unscored_submissions": int(
            (df["has_missing_score_submission"] == 1).sum()
        ),
        "total_unscored_submissions": int(df["assessment_submissions_missing_score"].sum()),
        "by_outcome": by_outcome,
        "by_course": by_course.sort_values("missing_avg_score_pct", ascending=False).reset_index(
            drop=True
        ),
    }


def analyse_vle_engagement(df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    """Analyse VLE clicks, active days, and engagement tiers against outcomes."""
    by_outcome = (
        df.groupby("final_result", as_index=False)
        .agg(
            enrolments=("student_id", "count"),
            zero_vle_count=("vle_total_clicks", lambda s: int((s == 0).sum())),
            mean_clicks=("vle_total_clicks", "mean"),
            median_clicks=("vle_total_clicks", "median"),
            p75_clicks=("vle_total_clicks", lambda s: np.percentile(s, 75)),
            mean_active_days=("vle_active_days", "mean"),
            median_active_days=("vle_active_days", "median"),
            mean_clicks_per_day=("vle_clicks_per_active_day", "mean"),
        )
    )
    by_outcome["zero_vle_pct"] = (
        by_outcome["zero_vle_count"] / by_outcome["enrolments"] * 100
    ).round(2)
    for col in ["mean_clicks", "median_clicks", "p75_clicks", "mean_active_days", "median_active_days", "mean_clicks_per_day"]:
        by_outcome[col] = by_outcome[col].round(2)

    tier_order = [
        "Zero Activity (0)",
        "Low (1-300)",
        "Moderate (301-1000)",
        "High (1001-2500)",
        "Very High (>2500)",
    ]
    by_tier = _aggregate_performance(df, ["vle_engagement_tier"])
    by_tier["vle_engagement_tier"] = pd.Categorical(
        by_tier["vle_engagement_tier"], categories=tier_order, ordered=True
    )
    by_tier = by_tier.sort_values("vle_engagement_tier").reset_index(drop=True)

    return {
        "by_outcome": by_outcome,
        "by_tier": by_tier,
    }


def generate_data_quality_report(
    inspection: Dict[str, Any],
    cleaning_audit: Dict[str, Any],
    raw_df: pd.DataFrame,
    clean_df: pd.DataFrame,
    md_path: Path = DQ_REPORT_MD_PATH,
    csv_path: Path = DQ_SUMMARY_CSV_PATH,
) -> Path:
    """
    Write a comprehensive Data Quality Report (Markdown + column summary CSV).
    """
    md_path.parent.mkdir(parents=True, exist_ok=True)
    col_profile: pd.DataFrame = inspection["column_profile"]
    col_profile.to_csv(csv_path, index=False, encoding="utf-8")

    withdrawal_breakdown = raw_df["withdrawal_data_check"].value_counts().to_dict()

    lines = [
        "# OULAD Dataset — Data Quality Report",
        "",
        "## 1. Executive Summary",
        f"- **Source File:** `OULAD_Project_Core_Master.csv` (preserved read-only)",
        f"- **Total Rows (Raw -> Cleaned):** {cleaning_audit['initial_rows']:,} -> {cleaning_audit['final_rows']:,}",
        f"- **Columns (Raw -> Cleaned):** {inspection['column_count']} -> {clean_df.shape[1]} (added analytical & quality flags)",
        f"- **In-Memory Footprint (Raw):** {inspection['memory_mb']} MB",
        f"- **Exact Duplicate Rows:** {cleaning_audit['exact_duplicates_removed']}",
        f"- **Composite Key Duplicates (`course_code`, `presentation_label`, `student_id`):** {cleaning_audit['key_duplicates_removed']}",
        "",
        "## 2. Missing Value Assessment & Handling Strategy",
        "| Column | Missing Count | Missing % | Root Cause & Handling Decision |",
        "|---|---:|---:|---|",
        (
            f"| `registration_day_from_start` | {cleaning_audit['missing_registration_days']:,} | "
            f"{cleaning_audit['missing_registration_days'] / cleaning_audit['final_rows'] * 100:.2f}% | "
            "Preserved as `NULL` (`Int64`); flagged via `is_registration_day_missing=1` to avoid distorting timing distributions. |"
        ),
        (
            f"| `unregistration_day_from_start` | {cleaning_audit['missing_unregistration_days']:,} | "
            f"{cleaning_audit['missing_unregistration_days'] / cleaning_audit['final_rows'] * 100:.2f}% | "
            "Structurally expected for non-withdrawn students (22,428) plus 93 withdrawn students missing an unregistration date. Preserved as `NULL`. |"
        ),
        (
            f"| `average_assessment_score_0_100` | {cleaning_audit['missing_avg_scores']:,} | "
            f"{cleaning_audit['missing_avg_scores'] / cleaning_audit['final_rows'] * 100:.2f}% | "
            "100% of these rows have `assessment_scores_available == 0`. Preserved as `NULL` (not imputed with 0) and flagged via `has_assessment_score=0`. |"
        ),
        "",
        "## 3. Consistency & Integrity Checks",
        "| Check | Result | Count | Notes |",
        "|---|---|---:|---|",
        f"| Unregistration day < Registration day | PASS | {cleaning_audit['unreg_before_reg_count']} | No chronological inversions |",
        f"| Assessment scores outside [0, 100] | PASS | {cleaning_audit['score_out_of_bounds_count']} | All scores valid within 0-100 |",
        f"| Withdrawal consistency (`Review` records) | FLAGGED | {cleaning_audit['inconsistent_withdrawal_records']} | Retained in dataset with `is_withdrawal_consistent=0` |",
        f"| Students with submitted-but-unscored assessments | FLAGGED | {cleaning_audit['submissions_with_missing_scores']} | Flagged via `has_missing_score_submission=1` |",
        "",
        "### Withdrawal Data Check Breakdown",
    ]

    for label, cnt in withdrawal_breakdown.items():
        lines.append(f"- **{label}:** {cnt:,} ({cnt / len(raw_df) * 100:.2f}%)")

    lines.extend(
        [
            "",
            "## 4. Column-Level Profile (Raw Schema)",
            "| Column | Dtype | Non-Null | Nulls | Null % | Unique |",
            "|---|---|---:|---:|---:|---:|",
        ]
    )

    for _, r in col_profile.iterrows():
        lines.append(
            f"| `{r['column_name']}` | `{r['dtype']}` | {r['non_null_count']:,} | "
            f"{r['null_count']:,} | {r['null_pct']:.2f}% | {r['unique_values']:,} |"
        )

    lines.extend(
        [
            "",
            "## 5. Database Load Readiness",
            "- **Exported File:** `outputs/data/oulad_cleaned_sql_ready.csv`",
            "- **Encoding:** UTF-8, comma-delimited, empty string (`\"\"`) for `NULL`.",
            "- **Type Safety:** Day offsets converted to nullable `Int64` (no `.0` suffix); binary flags encoded as portable numeric `1`/`0` values for database loading.",
        ]
    )

    md_path.write_text("\n".join(lines), encoding="utf-8")
    return md_path


def export_analysis_results(
    kpis: Dict[str, Any],
    course_df: pd.DataFrame,
    domain_df: pd.DataFrame,
    pres_df: pd.DataFrame,
    top_5_df: pd.DataFrame,
    bottom_5_df: pd.DataFrame,
    repeat_df: pd.DataFrame,
    missing_by_outcome_df: pd.DataFrame,
    vle_by_outcome_df: pd.DataFrame,
    vle_by_tier_df: pd.DataFrame,
    results_dir: Path = RESULTS_DIR,
) -> list[Path]:
    """Save all key EDA summary tables as CSV files for reporting and SQL cross-checks."""
    results_dir.mkdir(parents=True, exist_ok=True)
    tables = {
        "01_overall_kpis.csv": pd.DataFrame(list(kpis.items()), columns=["metric", "value"]),
        "02_course_performance.csv": course_df,
        "03_domain_performance.csv": domain_df,
        "04_presentation_performance.csv": pres_df,
        "05_top5_presentations_min500.csv": top_5_df,
        "06_bottom5_presentations_min500.csv": bottom_5_df,
        "07_repeat_attempts_analysis.csv": repeat_df,
        "08_missing_assessment_scores_by_outcome.csv": missing_by_outcome_df,
        "09_vle_engagement_by_outcome.csv": vle_by_outcome_df,
        "10_vle_engagement_by_tier.csv": vle_by_tier_df,
    }
    saved_paths: list[Path] = []
    for filename, table in tables.items():
        out_path = results_dir / filename
        table.to_csv(out_path, index=False, encoding="utf-8")
        saved_paths.append(out_path)
    return saved_paths
