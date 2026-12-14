"""
Configuration module for the OULAD Course Enrolment & Pass Rate Analysis project.

Centralises file paths, expected schema, business logic mappings, and
visualisation styling so every script and notebook stays consistent.
"""

from pathlib import Path

# Project root directory (parent of src/)
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Input dataset (read-only; never overwritten)
RAW_DATA_PATH = PROJECT_ROOT / "OULAD_Project_Core_Master.csv"

# Output directories
OUTPUT_DIR = PROJECT_ROOT / "outputs"
CLEAN_DATA_DIR = OUTPUT_DIR / "data"
CHARTS_DIR = OUTPUT_DIR / "charts"
RESULTS_DIR = OUTPUT_DIR / "results"
REPORTS_DIR = PROJECT_ROOT / "reports"
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"

# Output files
CLEAN_DATA_PATH = CLEAN_DATA_DIR / "oulad_cleaned_sql_ready.csv"
DQ_REPORT_MD_PATH = REPORTS_DIR / "data_quality_report.md"
DQ_SUMMARY_CSV_PATH = REPORTS_DIR / "data_quality_summary.csv"

# Expected raw columns for schema validation
EXPECTED_COLUMNS = [
    "course_code",
    "course_domain",
    "course_name",
    "presentation_year",
    "presentation_term",
    "presentation_label",
    "student_id",
    "previous_attempts",
    "registration_day_from_start",
    "unregistration_day_from_start",
    "withdrawal_data_check",
    "final_result",
    "assessments_defined",
    "assessment_submission_records",
    "assessment_scores_available",
    "assessment_submissions_missing_score",
    "assessment_submission_gap",
    "average_assessment_score_0_100",
    "vle_total_clicks",
    "vle_active_days",
]

# Outcome ordering and colour palette (consistent across all charts)
OUTCOME_ORDER = ["Distinction", "Pass", "Fail", "Withdrawn"]
OUTCOME_COLORS = {
    "Distinction": "#1B7837",  # Deep green
    "Pass": "#4DAF4A",         # Medium green
    "Fail": "#E41A1C",         # Red
    "Withdrawn": "#FF7F00",    # Orange
}

# Minimum enrolment thresholds for presentation-level ranking
DEFAULT_MIN_ENROLMENT = 500
STRICT_MIN_ENROLMENT = 1000


def ensure_directories() -> None:
    """Create output and report directories if they do not already exist."""
    for directory in (CLEAN_DATA_DIR, CHARTS_DIR, RESULTS_DIR, REPORTS_DIR, NOTEBOOKS_DIR):
        directory.mkdir(parents=True, exist_ok=True)
