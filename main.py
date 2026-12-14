"""
Main pipeline runner for the OULAD Course Enrolment & Pass Rate Analysis project.

Executes the end-to-end Python workflow:
1. Load and inspect OULAD_Project_Core_Master.csv
2. Clean, validate, and engineer analytical features
3. Export database-neutral cleaned CSV to outputs/data/
4. Compute overall, course, presentation, repeat-attempt, missing-score, and VLE EDA
5. Generate Data Quality Report (Markdown + CSV)
6. Generate 9 publication-grade visualisations in outputs/charts/
"""

from src.config import DEFAULT_MIN_ENROLMENT, STRICT_MIN_ENROLMENT, ensure_directories
from src.data_cleaning import clean_oulad_dataset, export_cleaned_csv
from src.data_loader import inspect_dataset, load_raw_dataset
from src.eda_analysis import (
    analyse_course_performance,
    analyse_domain_performance,
    analyse_missing_assessment_scores,
    analyse_presentation_performance,
    analyse_repeat_attempts,
    analyse_vle_engagement,
    compute_overall_kpis,
    export_analysis_results,
    generate_data_quality_report,
    get_top_bottom_presentations,
)
from src.visualizations import generate_all_charts


def run_pipeline() -> None:
    """Execute the complete OULAD Python analysis pipeline."""
    ensure_directories()

    # 1. Load & inspect raw data
    raw_df = load_raw_dataset()
    inspection = inspect_dataset(raw_df)
    print(f"[1/6] Loaded raw dataset: {inspection['row_count']:,} rows x {inspection['column_count']} cols")

    # 2. Clean & preprocess
    clean_df, cleaning_audit = clean_oulad_dataset(raw_df)
    print(
        f"[2/6] Cleaned dataset: {clean_df.shape[0]:,} rows x {clean_df.shape[1]} cols "
        f"(dups removed: {cleaning_audit['exact_duplicates_removed']})"
    )

    # 3. Export database-neutral CSV
    clean_csv_path = export_cleaned_csv(clean_df)
    print(f"[3/6] Exported database-ready CSV -> {clean_csv_path}")

    # 4. Run EDA computations
    kpis = compute_overall_kpis(clean_df)
    course_df = analyse_course_performance(clean_df)
    domain_df = analyse_domain_performance(clean_df)
    pres_df = analyse_presentation_performance(clean_df)
    top_bot_500 = get_top_bottom_presentations(pres_df, min_enrolments=DEFAULT_MIN_ENROLMENT, n=5)
    top_bot_1000 = get_top_bottom_presentations(pres_df, min_enrolments=STRICT_MIN_ENROLMENT, n=5)
    repeat_res = analyse_repeat_attempts(clean_df)
    missing_res = analyse_missing_assessment_scores(clean_df)
    vle_res = analyse_vle_engagement(clean_df)

    print("\n--- OVERALL KPIs ---")
    for k, v in kpis.items():
        print(f"  {k}: {v}")

    print("\n--- COURSE PERFORMANCE ---")
    print(
        course_df[
            [
                "course_code",
                "course_domain",
                "enrolments",
                "overall_pass_rate_pct",
                "distinction_rate_pct",
                "fail_rate_pct",
                "withdrawal_rate_pct",
                "completion_pass_rate_pct",
            ]
        ].to_string(index=False)
    )

    print("\n--- DOMAIN PERFORMANCE ---")
    print(
        domain_df[
            [
                "course_domain",
                "enrolments",
                "overall_pass_rate_pct",
                "fail_rate_pct",
                "withdrawal_rate_pct",
            ]
        ].to_string(index=False)
    )

    print(f"\n--- TOP 5 PRESENTATIONS (min_enrolments >= {DEFAULT_MIN_ENROLMENT}) ---")
    print(
        top_bot_500["top_n"][
            ["course_presentation", "enrolments", "overall_pass_rate_pct", "withdrawal_rate_pct", "fail_rate_pct"]
        ].to_string(index=False)
    )

    print(f"\n--- BOTTOM 5 PRESENTATIONS (min_enrolments >= {DEFAULT_MIN_ENROLMENT}) ---")
    print(
        top_bot_500["bottom_n"][
            ["course_presentation", "enrolments", "overall_pass_rate_pct", "withdrawal_rate_pct", "fail_rate_pct"]
        ].to_string(index=False)
    )

    print(f"\n--- EXCLUDED PRESENTATIONS (< {DEFAULT_MIN_ENROLMENT} enrolments) ---")
    print(
        top_bot_500["excluded"][
            ["course_presentation", "enrolments", "overall_pass_rate_pct"]
        ].to_string(index=False)
    )

    print(f"\n--- TOP 5 PRESENTATIONS (strict min_enrolments >= {STRICT_MIN_ENROLMENT}) ---")
    print(
        top_bot_1000["top_n"][
            ["course_presentation", "enrolments", "overall_pass_rate_pct"]
        ].to_string(index=False)
    )

    print("\n--- REPEAT ATTEMPTS ---")
    print(
        repeat_res["by_attempt_group"][
            [
                "attempt_group",
                "enrolments",
                "overall_pass_rate_pct",
                "fail_rate_pct",
                "withdrawal_rate_pct",
                "avg_assessment_score",
            ]
        ].to_string(index=False)
    )

    print("\n--- MISSING ASSESSMENT SCORES BY OUTCOME ---")
    print(missing_res["by_outcome"].to_string(index=False))

    print("\n--- VLE ENGAGEMENT BY OUTCOME ---")
    print(vle_res["by_outcome"].to_string(index=False))

    print("\n--- VLE ENGAGEMENT BY TIER ---")
    print(
        vle_res["by_tier"][
            [
                "vle_engagement_tier",
                "enrolments",
                "overall_pass_rate_pct",
                "fail_rate_pct",
                "withdrawal_rate_pct",
                "avg_assessment_score",
            ]
        ].to_string(index=False)
    )

    # 5. Generate Data Quality Report & Export Analysis Results
    dq_path = generate_data_quality_report(inspection, cleaning_audit, raw_df, clean_df)
    print(f"\n[5/6] Generated Data Quality Report -> {dq_path}")
    saved_tables = export_analysis_results(
        kpis=kpis,
        course_df=course_df,
        domain_df=domain_df,
        pres_df=pres_df,
        top_5_df=top_bot_500["top_n"],
        bottom_5_df=top_bot_500["bottom_n"],
        repeat_df=repeat_res["by_attempt_group"],
        missing_by_outcome_df=missing_res["by_outcome"],
        vle_by_outcome_df=vle_res["by_outcome"],
        vle_by_tier_df=vle_res["by_tier"],
    )
    print(f"      Exported {len(saved_tables)} summary tables to outputs/results/")

    # 6. Generate Charts
    chart_paths = generate_all_charts(
        df=clean_df,
        course_df=course_df,
        pres_df=pres_df,
        top_df=top_bot_500["top_n"],
        bottom_df=top_bot_500["bottom_n"],
        repeat_ct=repeat_res["outcome_distribution_pct"],
        repeat_summary=repeat_res["by_attempt_group"],
        missing_by_outcome=missing_res["by_outcome"],
        missing_by_course=missing_res["by_course"],
        vle_by_tier=vle_res["by_tier"],
    )
    print(f"[6/6] Generated {len(chart_paths)} charts in outputs/charts/")


if __name__ == "__main__":
    run_pipeline()
