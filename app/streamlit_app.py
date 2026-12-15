from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="OULAD Course Enrolment & Pass Rate Dashboard",
    layout="wide",
)

DATA_PATH = (
    Path(__file__).resolve().parents[1]
    / "outputs"
    / "data"
    / "oulad_cleaned_sql_ready.csv"
)


@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


df = load_data(DATA_PATH)

st.title("Course Enrolment and Pass Rate Analysis (OULAD)")
st.caption(
    "Data Source: outputs/data/oulad_cleaned_sql_ready.csv | "
    "Interactive companion to powerbi/OULAD_Course_Enrolment_Analysis.pbix"
)

# --- Sidebar Filters ---
st.sidebar.header("Filter Cohort")

domains = sorted(df["course_domain"].dropna().unique())
sel_domains = st.sidebar.multiselect("Course Domain", domains, default=domains)
filtered = df[df["course_domain"].isin(sel_domains)]

courses = sorted(filtered["course_name"].dropna().unique())
sel_courses = st.sidebar.multiselect("Course", courses, default=courses)
filtered = filtered[filtered["course_name"].isin(sel_courses)]

terms = sorted(filtered["presentation_label"].dropna().unique())
sel_terms = st.sidebar.multiselect("Presentation", terms, default=terms)
filtered = filtered[filtered["presentation_label"].isin(sel_terms)]

tier_order = [
    "Zero Activity (0)",
    "Low (1-300)",
    "Moderate (301-1000)",
    "High (1001-2500)",
    "Very High (>2500)",
]
available_tiers = [t for t in tier_order if t in filtered["vle_engagement_tier"].unique()]
sel_tiers = st.sidebar.multiselect(
    "VLE Engagement Tier", available_tiers, default=available_tiers
)
filtered = filtered[filtered["vle_engagement_tier"].isin(sel_tiers)]

if filtered.empty:
    st.warning("No records match the current filter selection. Reset at least one filter.")
    st.stop()

# --- Top 4 KPI Cards ---
total_enrolments = len(filtered)
overall_pass_rate = filtered["is_pass_overall"].mean() * 100
withdrawal_rate = filtered["is_withdrawn"].mean() * 100
completed_df = filtered[filtered["is_completed"] == 1]
completion_pass_rate = (
    completed_df["is_pass_overall"].mean() * 100 if len(completed_df) else 0.0
)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Enrolments", f"{total_enrolments:,}", border=True)
k2.metric("Overall Pass Rate", f"{overall_pass_rate:.2f}%", border=True)
k3.metric("Completion Pass Rate", f"{completion_pass_rate:.2f}%", border=True)
k4.metric("Withdrawal Rate", f"{withdrawal_rate:.2f}%", border=True)

# --- 3 Tabs Matching Power BI Pages ---
tab1, tab2, tab3 = st.tabs(
    ["1. Executive Overview", "2. Course & Presentation", "3. Engagement & Risk"]
)

with tab1:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Student Outcomes Breakdown")
        outcomes = (
            filtered["final_result"]
            .value_counts()
            .reindex(["Pass", "Withdrawn", "Fail", "Distinction"])
            .dropna()
        )
        st.bar_chart(outcomes)

    with c2:
        st.subheader("Overall Pass Rate (%) by Course")
        course_rates = (
            filtered.groupby("course_code")["is_pass_overall"]
            .mean()
            .mul(100)
            .round(2)
            .sort_values(ascending=False)
        )
        st.bar_chart(course_rates)

with tab2:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Pass vs. Withdrawal Rate (%) by Domain")
        domain_summary = (
            filtered.groupby("course_domain")
            .agg(
                Pass_Rate=("is_pass_overall", lambda s: round(s.mean() * 100, 2)),
                Withdrawal_Rate=("is_withdrawn", lambda s: round(s.mean() * 100, 2)),
            )
        )
        st.bar_chart(domain_summary)

    with c2:
        st.subheader("Pass Rate (%) by Presentation")
        pres_rates = (
            filtered.groupby("course_presentation")["is_pass_overall"]
            .mean()
            .mul(100)
            .round(2)
            .sort_values(ascending=False)
        )
        st.bar_chart(pres_rates)

    st.subheader("Course & Presentation Summary Table")
    summary_table = (
        filtered.groupby(["course_code", "course_name", "course_domain", "presentation_label"])
        .agg(
            Enrolments=("student_id", "count"),
            Pass_Rate_Pct=("is_pass_overall", lambda s: round(s.mean() * 100, 2)),
            Withdrawal_Rate_Pct=("is_withdrawn", lambda s: round(s.mean() * 100, 2)),
            Median_VLE_Clicks=("vle_total_clicks", "median"),
        )
        .reset_index()
        .sort_values("Pass_Rate_Pct", ascending=False)
    )
    st.dataframe(summary_table, hide_index=True)

with tab3:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Pass vs. Withdrawal Rate (%) by VLE Tier")
        vle_summary = (
            filtered.groupby("vle_engagement_tier")
            .agg(
                Pass_Rate=("is_pass_overall", lambda s: round(s.mean() * 100, 2)),
                Withdrawal_Rate=("is_withdrawn", lambda s: round(s.mean() * 100, 2)),
            )
            .reindex([t for t in tier_order if t in filtered["vle_engagement_tier"].unique()])
        )
        st.bar_chart(vle_summary)

    with c2:
        st.subheader("Pass Rate (%) by Attempt History")
        attempt_rates = (
            filtered.groupby("attempt_group")["is_pass_overall"]
            .mean()
            .mul(100)
            .round(2)
        )
        st.bar_chart(attempt_rates)

    st.subheader("Missing Assessment Score Rate (%) by Outcome")
    missing_scores = (
        filtered.groupby("final_result")["has_missing_avg_score"]
        .mean()
        .mul(100)
        .round(2)
        .reindex(["Withdrawn", "Fail", "Pass", "Distinction"])
        .dropna()
    )
    st.bar_chart(missing_scores)