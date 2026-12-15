"""
OULAD Course Enrolment & Pass Rate Analysis — Interactive Streamlit Dashboard.

Reads the cleaned dataset from `outputs/data/oulad_cleaned_sql_ready.csv`
using project-relative paths, preserves all original Python/SQL KPI definitions,
and provides three interactive analytical views with dynamic sidebar filters.
"""

from pathlib import Path
from typing import Dict, Tuple

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# Configuration & Constants (relative paths only)
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent
DATA_PATH = PROJECT_ROOT / "outputs" / "data" / "oulad_cleaned_sql_ready.csv"

OUTCOME_ORDER = ["Distinction", "Pass", "Fail", "Withdrawn"]
OUTCOME_COLORS = {
    "Distinction": "#1B7837",
    "Pass": "#4DAF4A",
    "Fail": "#E41A1C",
    "Withdrawn": "#FF7F00",
}
DOMAIN_COLORS = {
    "STEM": "#2B8CBE",
    "Social Sciences": "#756BB1",
}
VLE_TIER_ORDER = [
    "Zero Activity (0)",
    "Low (1-300)",
    "Moderate (301-1000)",
    "High (1001-2500)",
    "Very High (>2500)",
]
ATTEMPT_ORDER = [
    "0 (First Attempt)",
    "1 (Second Attempt)",
    "2+ (Multiple Repeats)",
]
MIN_COHORT_THRESHOLD = 500


# ---------------------------------------------------------------------------
# Data Loading & Dynamic KPI Calculations
# ---------------------------------------------------------------------------
@st.cache_data
def load_data() -> pd.DataFrame:
    """Load the cleaned OULAD CSV and build anonymized module display labels."""
    if not DATA_PATH.is_file():
        raise FileNotFoundError(
            f"Cleaned dataset not found at {DATA_PATH}. Run `python main.py` first."
        )
    df = pd.read_csv(DATA_PATH, encoding="utf-8")
    # Use anonymized OULAD module codes with documented academic domains only
    df["module_label"] = df["course_code"] + " (" + df["course_domain"] + ")"
    df["course_presentation"] = df["course_code"] + " (" + df["presentation_label"] + ")"
    return df


def compute_kpis(fdf: pd.DataFrame) -> Dict[str, float]:
    """Compute weighted KPIs dynamically from filtered enrolment rows."""
    total_enrolments = int(len(fdf))
    if total_enrolments == 0:
        return {
            "total_enrolments": 0,
            "unique_students": 0,
            "overall_pass_rate": 0.0,
            "completion_pass_rate": 0.0,
            "fail_rate": 0.0,
            "withdrawal_rate": 0.0,
        }

    unique_students = int(fdf["student_id"].nunique())
    overall_pass_count = int(fdf["is_pass_overall"].sum())
    completed_count = int(fdf["is_completed"].sum())
    fail_count = int(fdf["is_fail"].sum())
    withdrawn_count = int(fdf["is_withdrawn"].sum())

    overall_pass_rate = (overall_pass_count / total_enrolments) * 100.0
    completion_pass_rate = (
        (overall_pass_count / completed_count) * 100.0 if completed_count > 0 else 0.0
    )
    fail_rate = (fail_count / total_enrolments) * 100.0
    withdrawal_rate = (withdrawn_count / total_enrolments) * 100.0

    return {
        "total_enrolments": total_enrolments,
        "unique_students": unique_students,
        "overall_pass_rate": overall_pass_rate,
        "completion_pass_rate": completion_pass_rate,
        "fail_rate": fail_rate,
        "withdrawal_rate": withdrawal_rate,
    }


def build_course_summary(fdf: pd.DataFrame) -> pd.DataFrame:
    """Aggregate weighted course-level performance metrics."""
    grouped = (
        fdf.groupby(["course_code", "course_domain", "module_label"], as_index=False)
        .agg(
            enrolments=("student_id", "count"),
            unique_students=("student_id", "nunique"),
            overall_pass_count=("is_pass_overall", "sum"),
            distinction_count=("is_distinction", "sum"),
            fail_count=("is_fail", "sum"),
            withdrawn_count=("is_withdrawn", "sum"),
            completed_count=("is_completed", "sum"),
            avg_assessment_score=("average_assessment_score_0_100", "mean"),
            mean_vle_clicks=("vle_total_clicks", "mean"),
            mean_active_days=("vle_active_days", "mean"),
        )
    )
    grouped["overall_pass_rate_pct"] = (
        grouped["overall_pass_count"] / grouped["enrolments"] * 100.0
    ).round(2)
    grouped["completion_pass_rate_pct"] = grouped.apply(
        lambda r: round(r["overall_pass_count"] / r["completed_count"] * 100.0, 2)
        if r["completed_count"] > 0
        else 0.0,
        axis=1,
    )
    grouped["fail_rate_pct"] = (grouped["fail_count"] / grouped["enrolments"] * 100.0).round(2)
    grouped["withdrawal_rate_pct"] = (
        grouped["withdrawn_count"] / grouped["enrolments"] * 100.0
    ).round(2)
    grouped["avg_assessment_score"] = grouped["avg_assessment_score"].round(2)
    grouped["mean_vle_clicks"] = grouped["mean_vle_clicks"].round(1)
    grouped["mean_active_days"] = grouped["mean_active_days"].round(1)
    return grouped.sort_values("overall_pass_rate_pct", ascending=False).reset_index(drop=True)


def build_presentation_summary(fdf: pd.DataFrame) -> pd.DataFrame:
    """Aggregate weighted presentation-level performance metrics."""
    grouped = (
        fdf.groupby(
            [
                "course_code",
                "course_domain",
                "presentation_label",
                "presentation_year",
                "presentation_sort_key",
                "course_presentation",
            ],
            as_index=False,
        )
        .agg(
            enrolments=("student_id", "count"),
            overall_pass_count=("is_pass_overall", "sum"),
            fail_count=("is_fail", "sum"),
            withdrawn_count=("is_withdrawn", "sum"),
            completed_count=("is_completed", "sum"),
        )
    )
    grouped["overall_pass_rate_pct"] = (
        grouped["overall_pass_count"] / grouped["enrolments"] * 100.0
    ).round(2)
    grouped["fail_rate_pct"] = (grouped["fail_count"] / grouped["enrolments"] * 100.0).round(2)
    grouped["withdrawal_rate_pct"] = (
        grouped["withdrawn_count"] / grouped["enrolments"] * 100.0
    ).round(2)
    return grouped.sort_values(["presentation_sort_key", "course_code"]).reset_index(drop=True)


# ---------------------------------------------------------------------------
# Sidebar Filters & Reset Logic
# ---------------------------------------------------------------------------
def init_filter_state(df: pd.DataFrame) -> Tuple[list, list, list, list]:
    """Return default filter options for domain, module, year, and presentation."""
    all_domains = sorted(df["course_domain"].unique().tolist())
    all_modules = sorted(df["module_label"].unique().tolist())
    all_years = sorted(df["presentation_year"].unique().tolist())
    all_presentations = (
        df[["presentation_label", "presentation_sort_key"]]
        .drop_duplicates()
        .sort_values("presentation_sort_key")["presentation_label"]
        .tolist()
    )
    return all_domains, all_modules, all_years, all_presentations


def render_sidebar(df: pd.DataFrame) -> Tuple[str, pd.DataFrame]:
    """Render sidebar navigation, cascading/independent filters, and reset button."""
    all_domains, all_modules, all_years, all_presentations = init_filter_state(df)

    if "filter_domains" not in st.session_state:
        st.session_state.filter_domains = all_domains
    if "filter_modules" not in st.session_state:
        st.session_state.filter_modules = all_modules
    if "filter_years" not in st.session_state:
        st.session_state.filter_years = all_years
    if "filter_presentations" not in st.session_state:
        st.session_state.filter_presentations = all_presentations

    def reset_filters() -> None:
        st.session_state.filter_domains = all_domains
        st.session_state.filter_modules = all_modules
        st.session_state.filter_years = all_years
        st.session_state.filter_presentations = all_presentations

    st.sidebar.title("OULAD Analytics")
    page = st.sidebar.radio(
        "Dashboard Section",
        [
            "Page 1: Executive Overview",
            "Page 2: Course & Presentation Performance",
            "Page 3: Student Engagement & Assessment",
        ],
    )

    st.sidebar.markdown("---")
    st.sidebar.subheader("Interactive Filters")

    selected_domains = st.sidebar.multiselect(
        "Academic Domain",
        options=all_domains,
        key="filter_domains",
    )
    selected_modules = st.sidebar.multiselect(
        "Module (Anonymized Code)",
        options=all_modules,
        key="filter_modules",
    )
    selected_years = st.sidebar.multiselect(
        "Academic Year",
        options=all_years,
        key="filter_years",
    )
    selected_presentations = st.sidebar.multiselect(
        "Presentation",
        options=all_presentations,
        key="filter_presentations",
    )

    st.sidebar.button("Clear / Reset Filters", on_click=reset_filters, width="stretch")

    fdf = df[
        df["course_domain"].isin(selected_domains)
        & df["module_label"].isin(selected_modules)
        & df["presentation_year"].isin(selected_years)
        & df["presentation_label"].isin(selected_presentations)
    ].copy()

    st.sidebar.markdown("---")
    st.sidebar.caption(
        f"Filtered records: **{len(fdf):,}** / {len(df):,} enrolments\n\n"
        "OULAD module codes (`AAA`–`GGG`) are anonymized."
    )
    return page, fdf


# ---------------------------------------------------------------------------
# Page Renderers
# ---------------------------------------------------------------------------
def render_page_executive_overview(fdf: pd.DataFrame) -> None:
    """Page 1: Executive Overview."""
    st.header("Executive Overview")
    kpis = compute_kpis(fdf)

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Total Enrolments", f"{kpis['total_enrolments']:,}")
    c2.metric("Unique Students", f"{kpis['unique_students']:,}")
    c3.metric("Overall Pass Rate", f"{kpis['overall_pass_rate']:.2f}%")
    c4.metric("Completion Pass Rate", f"{kpis['completion_pass_rate']:.2f}%")
    c5.metric("Fail Rate", f"{kpis['fail_rate']:.2f}%")
    c6.metric("Withdrawal Rate", f"{kpis['withdrawal_rate']:.2f}%")

    col_left, col_right = st.columns(2)

    # 1. Student outcome distribution donut chart
    outcome_counts = (
        fdf["final_result"]
        .value_counts()
        .reindex(OUTCOME_ORDER, fill_value=0)
        .reset_index()
    )
    outcome_counts.columns = ["final_result", "enrolments"]
    fig_donut = px.pie(
        outcome_counts,
        names="final_result",
        values="enrolments",
        hole=0.5,
        color="final_result",
        color_discrete_map=OUTCOME_COLORS,
        title="Student Outcome Distribution",
    )
    fig_donut.update_traces(textposition="inside", textinfo="percent+label")
    col_left.plotly_chart(fig_donut, width="stretch")

    # 2. Course-wise enrolment comparison
    course_df = build_course_summary(fdf)
    fig_enrol = px.bar(
        course_df.sort_values("enrolments", ascending=False),
        x="course_code",
        y="enrolments",
        color="course_domain",
        color_discrete_map=DOMAIN_COLORS,
        text="enrolments",
        title="Course-Wise Enrolment Volume",
        labels={"course_code": "Module Code", "enrolments": "Enrolments", "course_domain": "Domain"},
    )
    fig_enrol.update_traces(texttemplate="%{text:,}", textposition="outside")
    col_right.plotly_chart(fig_enrol, width="stretch")

    col_l2, col_r2 = st.columns(2)

    # 3. Course-wise outcome distribution stacked bar chart
    ct = (
        pd.crosstab(fdf["course_code"], fdf["final_result"], normalize="index") * 100.0
    ).round(2)
    for col in OUTCOME_ORDER:
        if col not in ct.columns:
            ct[col] = 0.0
    ct = ct[OUTCOME_ORDER].reset_index().melt(
        id_vars="course_code", var_name="final_result", value_name="share_pct"
    )
    fig_stack = px.bar(
        ct,
        x="course_code",
        y="share_pct",
        color="final_result",
        color_discrete_map=OUTCOME_COLORS,
        barmode="stack",
        title="Course-Wise Outcome Distribution (%)",
        labels={"course_code": "Module Code", "share_pct": "Share (%)", "final_result": "Outcome"},
    )
    fig_stack.update_yaxes(range=[0, 100])
    col_l2.plotly_chart(fig_stack, width="stretch")

    # 4. Course-wise pass rate horizontal bar chart
    fig_pass = px.bar(
        course_df.sort_values("overall_pass_rate_pct", ascending=True),
        x="overall_pass_rate_pct",
        y="course_code",
        orientation="h",
        color="course_domain",
        color_discrete_map=DOMAIN_COLORS,
        text="overall_pass_rate_pct",
        title="Course-Wise Overall Pass Rate (%)",
        labels={
            "course_code": "Module Code",
            "overall_pass_rate_pct": "Overall Pass Rate (%)",
            "course_domain": "Domain",
        },
    )
    fig_pass.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
    fig_pass.update_xaxes(range=[0, 100])
    col_r2.plotly_chart(fig_pass, width="stretch")


def render_page_course_presentation(fdf: pd.DataFrame) -> None:
    """Page 2: Course & Presentation Performance."""
    st.header("Course & Presentation Performance")
    course_df = build_course_summary(fdf)
    pres_df = build_presentation_summary(fdf)

    # 1. Presentation-wise pass rate comparison
    fig_pres = px.bar(
        pres_df,
        x="course_presentation",
        y="overall_pass_rate_pct",
        color="course_domain",
        color_discrete_map=DOMAIN_COLORS,
        hover_data=["enrolments", "fail_rate_pct", "withdrawal_rate_pct"],
        text="overall_pass_rate_pct",
        title="Presentation-Wise Overall Pass Rate (%)",
        labels={
            "course_presentation": "Module (Presentation)",
            "overall_pass_rate_pct": "Overall Pass Rate (%)",
            "course_domain": "Domain",
        },
    )
    fig_pres.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig_pres.update_yaxes(range=[0, 100])
    fig_pres.update_xaxes(tickangle=-35)
    st.plotly_chart(fig_pres, width="stretch")

    # 2. Top 5 & Bottom 5 Presentations (minimum cohort threshold = 500)
    eligible = pres_df[pres_df["enrolments"] >= MIN_COHORT_THRESHOLD].copy()
    excluded = pres_df[pres_df["enrolments"] < MIN_COHORT_THRESHOLD].copy()

    if not excluded.empty:
        excluded_list = ", ".join(
            f"{r['course_presentation']} (n={int(r['enrolments']):,})"
            for _, r in excluded.iterrows()
        )
        st.info(
            f"Minimum cohort threshold applied (**>= {MIN_COHORT_THRESHOLD} enrolments**). "
            f"Excluded from Top/Bottom 5 ranking: {excluded_list}."
        )

    col_top, col_bot = st.columns(2)
    if eligible.empty:
        st.warning(
            f"No presentations in the current filter selection meet the minimum cohort threshold "
            f"of {MIN_COHORT_THRESHOLD} enrolments."
        )
    else:
        top_5 = eligible.sort_values(
            ["overall_pass_rate_pct", "enrolments"], ascending=[False, False]
        ).head(5)
        bottom_5 = eligible.sort_values(
            ["overall_pass_rate_pct", "enrolments"], ascending=[True, False]
        ).head(5)

        fig_top = px.bar(
            top_5.sort_values("overall_pass_rate_pct", ascending=True),
            x="overall_pass_rate_pct",
            y="course_presentation",
            orientation="h",
            text="overall_pass_rate_pct",
            hover_data=["enrolments"],
            color_discrete_sequence=["#1B7837"],
            title=f"Top 5 Presentations (Enrolments >= {MIN_COHORT_THRESHOLD})",
            labels={"course_presentation": "Presentation", "overall_pass_rate_pct": "Pass Rate (%)"},
        )
        fig_top.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
        fig_top.update_xaxes(range=[0, 100])
        col_top.plotly_chart(fig_top, width="stretch")

        fig_bot = px.bar(
            bottom_5.sort_values("overall_pass_rate_pct", ascending=True),
            x="overall_pass_rate_pct",
            y="course_presentation",
            orientation="h",
            text="overall_pass_rate_pct",
            hover_data=["enrolments"],
            color_discrete_sequence=["#E41A1C"],
            title=f"Bottom 5 Presentations (Enrolments >= {MIN_COHORT_THRESHOLD})",
            labels={"course_presentation": "Presentation", "overall_pass_rate_pct": "Pass Rate (%)"},
        )
        fig_bot.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
        fig_bot.update_xaxes(range=[0, 100])
        col_bot.plotly_chart(fig_bot, width="stretch")

    # 3. Course-wise withdrawal rate & Summary Table
    col_w, col_tbl = st.columns([1, 1.3])
    fig_wd = px.bar(
        course_df.sort_values("withdrawal_rate_pct", ascending=False),
        x="course_code",
        y="withdrawal_rate_pct",
        color="course_domain",
        color_discrete_map=DOMAIN_COLORS,
        text="withdrawal_rate_pct",
        title="Course-Wise Withdrawal Rate (%)",
        labels={"course_code": "Module Code", "withdrawal_rate_pct": "Withdrawal Rate (%)"},
    )
    fig_wd.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
    fig_wd.update_yaxes(range=[0, 100])
    col_w.plotly_chart(fig_wd, width="stretch")

    display_cols = [
        "course_code",
        "course_domain",
        "enrolments",
        "unique_students",
        "overall_pass_rate_pct",
        "completion_pass_rate_pct",
        "fail_rate_pct",
        "withdrawal_rate_pct",
        "avg_assessment_score",
    ]
    col_tbl.subheader("Course Performance Summary")
    col_tbl.dataframe(course_df[display_cols], width="stretch", hide_index=True)


def render_page_engagement_assessment(fdf: pd.DataFrame) -> None:
    """Page 3: Student Engagement & Assessment."""
    st.header("Student Engagement & Assessment")
    col1, col2 = st.columns(2)

    # 1. Repeat attempts vs pass rate
    rep_df = (
        fdf.groupby("attempt_group", as_index=False)
        .agg(
            enrolments=("student_id", "count"),
            overall_pass_count=("is_pass_overall", "sum"),
            withdrawal_count=("is_withdrawn", "sum"),
        )
    )
    rep_df["overall_pass_rate_pct"] = (
        rep_df["overall_pass_count"] / rep_df["enrolments"] * 100.0
    ).round(2)
    rep_df["attempt_group"] = pd.Categorical(
        rep_df["attempt_group"], categories=ATTEMPT_ORDER, ordered=True
    )
    rep_df = rep_df.sort_values("attempt_group")

    fig_rep = px.bar(
        rep_df,
        x="attempt_group",
        y="overall_pass_rate_pct",
        text="overall_pass_rate_pct",
        hover_data=["enrolments"],
        color_discrete_sequence=["#2B8CBE"],
        title="Repeat Attempts vs. Overall Pass Rate (%)",
        labels={"attempt_group": "Attempt History", "overall_pass_rate_pct": "Overall Pass Rate (%)"},
    )
    fig_rep.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
    fig_rep.update_yaxes(range=[0, 100])
    col1.plotly_chart(fig_rep, width="stretch")

    # 2. VLE engagement tier vs pass rate
    vle_df = (
        fdf.groupby("vle_engagement_tier", as_index=False)
        .agg(
            enrolments=("student_id", "count"),
            overall_pass_count=("is_pass_overall", "sum"),
            withdrawn_count=("is_withdrawn", "sum"),
        )
    )
    vle_df["overall_pass_rate_pct"] = (
        vle_df["overall_pass_count"] / vle_df["enrolments"] * 100.0
    ).round(2)
    vle_df["vle_engagement_tier"] = pd.Categorical(
        vle_df["vle_engagement_tier"], categories=VLE_TIER_ORDER, ordered=True
    )
    vle_df = vle_df.sort_values("vle_engagement_tier")

    fig_vle = px.bar(
        vle_df,
        x="vle_engagement_tier",
        y="overall_pass_rate_pct",
        text="overall_pass_rate_pct",
        hover_data=["enrolments"],
        color_discrete_sequence=["#1B7837"],
        title="VLE Engagement Tier vs. Overall Pass Rate (%)",
        labels={"vle_engagement_tier": "VLE Click Tier", "overall_pass_rate_pct": "Overall Pass Rate (%)"},
    )
    fig_vle.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
    fig_vle.update_yaxes(range=[0, 105])
    col2.plotly_chart(fig_vle, width="stretch")

    col3, col4 = st.columns(2)

    # 3. Average active days by outcome
    act_df = (
        fdf.groupby("final_result", as_index=False)
        .agg(
            enrolments=("student_id", "count"),
            mean_active_days=("vle_active_days", "mean"),
        )
    )
    act_df["mean_active_days"] = act_df["mean_active_days"].round(2)
    act_df["final_result"] = pd.Categorical(
        act_df["final_result"], categories=OUTCOME_ORDER, ordered=True
    )
    act_df = act_df.sort_values("final_result")

    fig_act = px.bar(
        act_df,
        x="final_result",
        y="mean_active_days",
        color="final_result",
        color_discrete_map=OUTCOME_COLORS,
        text="mean_active_days",
        title="Average VLE Active Days by Final Outcome",
        labels={"final_result": "Final Outcome", "mean_active_days": "Mean Active Days"},
    )
    fig_act.update_traces(texttemplate="%{text:.1f}", textposition="outside")
    col3.plotly_chart(fig_act, width="stretch")

    # 4. Missing assessment scores by outcome
    miss_df = (
        fdf.groupby("final_result", as_index=False)
        .agg(
            total_students=("student_id", "count"),
            missing_score_count=("has_assessment_score", lambda s: int((s == 0).sum())),
        )
    )
    miss_df["missing_score_pct"] = (
        miss_df["missing_score_count"] / miss_df["total_students"] * 100.0
    ).round(2)
    miss_df["final_result"] = pd.Categorical(
        miss_df["final_result"], categories=OUTCOME_ORDER, ordered=True
    )
    miss_df = miss_df.sort_values("final_result")

    fig_miss = px.bar(
        miss_df,
        x="final_result",
        y="missing_score_pct",
        color="final_result",
        color_discrete_map=OUTCOME_COLORS,
        text="missing_score_pct",
        hover_data=["missing_score_count", "total_students"],
        title="Missing Average Assessment Score (%) by Outcome",
        labels={"final_result": "Final Outcome", "missing_score_pct": "Missing Avg Score (%)"},
    )
    fig_miss.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
    fig_miss.update_yaxes(range=[0, 100])
    col4.plotly_chart(fig_miss, width="stretch")

    # 5. Assessment score comparisons where supported by the data (non-null scores)
    scored_df = fdf.dropna(subset=["average_assessment_score_0_100"]).copy()
    st.subheader("Assessment Score Comparison (Scored Enrolments Only)")
    if scored_df.empty:
        st.info("No records in the current filter selection have available assessment scores.")
    else:
        st.caption(
            f"Showing distribution across **{len(scored_df):,}** scored enrolments "
            f"(excluding **{len(fdf) - len(scored_df):,}** enrolments with NULL average score)."
        )
        fig_score = px.box(
            scored_df,
            x="course_code",
            y="average_assessment_score_0_100",
            color="final_result",
            category_orders={"final_result": OUTCOME_ORDER},
            color_discrete_map=OUTCOME_COLORS,
            title="Average Assessment Score (0–100) by Module & Final Outcome",
            labels={
                "course_code": "Module Code",
                "average_assessment_score_0_100": "Average Assessment Score",
                "final_result": "Final Outcome",
            },
        )
        st.plotly_chart(fig_score, width="stretch")


# ---------------------------------------------------------------------------
# App Entrypoint
# ---------------------------------------------------------------------------
def main() -> None:
    st.set_page_config(
        page_title="OULAD Course Enrolment & Pass Rate Analysis",
        layout="wide",
    )
    st.title("Course Enrolment and Pass Rate Analysis (OULAD)")

    df = load_data()
    page, fdf = render_sidebar(df)

    if fdf.empty:
        st.warning(
            "No records match the current filter selection. "
            "Adjust the sidebar filters or click **Clear / Reset Filters**."
        )
        return

    if page == "Page 1: Executive Overview":
        render_page_executive_overview(fdf)
    elif page == "Page 2: Course & Presentation Performance":
        render_page_course_presentation(fdf)
    else:
        render_page_engagement_assessment(fdf)


if __name__ == "__main__":
    main()
