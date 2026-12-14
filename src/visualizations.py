"""
Visualisation module for OULAD Course Enrolment & Pass Rate Analysis.

Generates publication-grade Matplotlib/Seaborn charts saved to outputs/charts/
for portfolio presentation, EDA notebooks, and stakeholder reporting.
"""

from pathlib import Path
from typing import List

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from src.config import CHARTS_DIR, DEFAULT_MIN_ENROLMENT, OUTCOME_COLORS, OUTCOME_ORDER

# Global visual theme
sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams["figure.dpi"] = 150
plt.rcParams["savefig.dpi"] = 300
plt.rcParams["axes.titleweight"] = "bold"
plt.rcParams["axes.titlesize"] = 12


def _save_fig(fig: plt.Figure, filename: str, charts_dir: Path = CHARTS_DIR) -> Path:
    """Save figure tightly and close it to free memory."""
    charts_dir.mkdir(parents=True, exist_ok=True)
    out_path = charts_dir / filename
    fig.savefig(out_path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out_path


def plot_enrolment_distribution(df: pd.DataFrame, charts_dir: Path = CHARTS_DIR) -> Path:
    """Chart 0: Enrolment distribution by course, academic domain, and presentation timeline."""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.2))

    # Left: Enrolments by Course (coloured by Domain)
    course_counts = (
        df.groupby(["course_code", "course_domain"], as_index=False)
        .size()
        .rename(columns={"size": "enrolments"})
        .sort_values("enrolments", ascending=False)
    )
    domain_palette = {"STEM": "#2B8CBE", "Social Sciences": "#756BB1"}
    sns.barplot(
        data=course_counts,
        x="course_code",
        y="enrolments",
        hue="course_domain",
        palette=domain_palette,
        dodge=False,
        edgecolor="black",
        linewidth=0.5,
        ax=axes[0],
    )
    axes[0].set_title("Enrolment Distribution by Course & Domain")
    axes[0].set_xlabel("Course Code")
    axes[0].set_ylabel("Number of Enrolments")
    axes[0].set_ylim(0, course_counts["enrolments"].max() * 1.15)
    axes[0].legend(title="Academic Domain")
    for p in axes[0].patches:
        h = p.get_height()
        if h > 0:
            axes[0].text(
                p.get_x() + p.get_width() / 2,
                h + 120,
                f"{int(h):,}",
                ha="center",
                fontsize=9,
                fontweight="bold",
            )

    # Right: Enrolments by Presentation Timeline (chronological)
    pres_counts = (
        df.groupby(["presentation_label", "presentation_sort_key", "presentation_term"], as_index=False)
        .size()
        .rename(columns={"size": "enrolments"})
        .sort_values("presentation_sort_key")
    )
    term_palette = {"February": "#4DAF4A", "October": "#377EB8"}
    sns.barplot(
        data=pres_counts,
        x="presentation_label",
        y="enrolments",
        hue="presentation_term",
        palette=term_palette,
        dodge=False,
        edgecolor="black",
        linewidth=0.5,
        ax=axes[1],
    )
    axes[1].set_title("Enrolment Distribution Across Presentations")
    axes[1].set_xlabel("Presentation")
    axes[1].set_ylabel("Number of Enrolments")
    axes[1].set_ylim(0, pres_counts["enrolments"].max() * 1.15)
    axes[1].legend(title="Intake Term")
    for p in axes[1].patches:
        h = p.get_height()
        if h > 0:
            axes[1].text(
                p.get_x() + p.get_width() / 2,
                h + 160,
                f"{int(h):,}",
                ha="center",
                fontsize=9.5,
                fontweight="bold",
            )

    fig.suptitle("OULAD Enrolment Volume & Distribution (n = 32,593)", fontsize=14, fontweight="bold", y=1.02)
    return _save_fig(fig, "00_enrolment_distribution.png", charts_dir)


def plot_final_result_distribution(df: pd.DataFrame, charts_dir: Path = CHARTS_DIR) -> Path:
    """Chart 1: Overall distribution of student final outcomes."""
    counts = df["final_result"].value_counts().reindex(OUTCOME_ORDER)
    pcts = (counts / len(df) * 100).round(2)

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    # Left: Bar chart of counts and percentages
    colors = [OUTCOME_COLORS[k] for k in counts.index]
    bars = axes[0].bar(counts.index, counts.values, color=colors, edgecolor="black", linewidth=0.6)
    axes[0].set_title("Student Enrolment Outcomes (n = 32,593)")
    axes[0].set_ylabel("Number of Enrolments")
    axes[0].set_ylim(0, counts.max() * 1.18)
    for bar, cnt, pct in zip(bars, counts.values, pcts.values):
        axes[0].text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 250,
            f"{cnt:,}\n({pct:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
        )

    # Right: Overall Pass Rate (All Enrolments vs Completed Only)
    overall_pass = df["is_pass_overall"].mean() * 100
    completed_pass = df.loc[df["is_completed"] == 1, "is_pass_overall"].mean() * 100
    metrics = ["All Enrolments\n(Pass + Distinction)", "Completed Only\n(Excl. Withdrawn)"]
    vals = [overall_pass, completed_pass]
    b2 = axes[1].bar(metrics, vals, color=["#2B8CBE", "#1B7837"], width=0.5, edgecolor="black", linewidth=0.6)
    axes[1].set_title("Overall Pass Rate: Total vs. Completed Cohort")
    axes[1].set_ylabel("Pass Rate (%)")
    axes[1].set_ylim(0, 100)
    for bar, v in zip(b2, vals):
        axes[1].text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 2,
            f"{v:.2f}%",
            ha="center",
            va="bottom",
            fontsize=11,
            fontweight="bold",
        )

    fig.suptitle("OULAD Enrolment & Outcome Overview", fontsize=14, fontweight="bold", y=1.02)
    return _save_fig(fig, "01_final_result_distribution.png", charts_dir)


def plot_course_performance(course_df: pd.DataFrame, df: pd.DataFrame, charts_dir: Path = CHARTS_DIR) -> Path:
    """Chart 2: Course-wise enrolment volume and 100% stacked outcome breakdown."""
    order = course_df.sort_values("overall_pass_rate_pct", ascending=True)["course_code"].tolist()
    ct = (pd.crosstab(df["course_code"], df["final_result"], normalize="index") * 100).loc[order]
    ct = ct[[c for c in OUTCOME_ORDER if c in ct.columns]]

    enrol_map = course_df.set_index("course_code")["enrolments"].loc[order]

    fig, axes = plt.subplots(1, 2, figsize=(14, 5.5), gridspec_kw={"width_ratios": [1, 1.7]})

    # Left: Enrolment volume
    axes[0].barh(enrol_map.index, enrol_map.values, color="#4C72B0", edgecolor="black", linewidth=0.5)
    axes[0].set_title("Total Enrolments by Course")
    axes[0].set_xlabel("Enrolments")
    axes[0].set_xlim(0, enrol_map.max() * 1.18)
    for i, (code, val) in enumerate(enrol_map.items()):
        axes[0].text(val + 120, i, f"{val:,}", va="center", fontsize=9.5, fontweight="bold")

    # Right: Stacked 100% outcome bar
    left = np.zeros(len(ct))
    for outcome in ct.columns:
        vals = ct[outcome].values
        axes[1].barh(
            ct.index,
            vals,
            left=left,
            label=outcome,
            color=OUTCOME_COLORS[outcome],
            edgecolor="white",
            linewidth=0.5,
        )
        for i, v in enumerate(vals):
            if v >= 7.0:
                axes[1].text(
                    left[i] + v / 2,
                    i,
                    f"{v:.1f}%",
                    ha="center",
                    va="center",
                    color="white",
                    fontsize=8.5,
                    fontweight="bold",
                )
        left += vals

    axes[1].set_title("Outcome Composition (%) Ordered by Overall Pass Rate")
    axes[1].set_xlabel("Share of Enrolments (%)")
    axes[1].set_xlim(0, 100)
    axes[1].legend(title="Final Result", bbox_to_anchor=(1.02, 1), loc="upper left")

    fig.suptitle("Course-Wise Enrolment & Outcome Performance", fontsize=14, fontweight="bold", y=1.02)
    return _save_fig(fig, "02_course_performance_outcomes.png", charts_dir)


def plot_presentation_heatmap(pres_df: pd.DataFrame, charts_dir: Path = CHARTS_DIR) -> Path:
    """Chart 3: Course x Presentation Overall Pass Rate (%) heatmap."""
    pres_order = (
        pres_df[["presentation_label", "presentation_sort_key"]]
        .drop_duplicates()
        .sort_values("presentation_sort_key")["presentation_label"]
        .tolist()
    )
    pivot = pres_df.pivot(
        index="course_code", columns="presentation_label", values="overall_pass_rate_pct"
    )[pres_order]

    fig, ax = plt.subplots(figsize=(9, 5.5))
    sns.heatmap(
        pivot,
        annot=True,
        fmt=".1f",
        cmap="RdYlGn",
        vmin=30,
        vmax=70,
        linewidths=0.8,
        cbar_kws={"label": "Overall Pass Rate (%)"},
        ax=ax,
    )
    ax.set_title("Overall Pass Rate (%) by Course & Presentation", pad=12)
    ax.set_xlabel("Presentation")
    ax.set_ylabel("Course Code")
    return _save_fig(fig, "03_presentation_pass_rate_heatmap.png", charts_dir)


def plot_top_bottom_presentations(
    top_df: pd.DataFrame,
    bottom_df: pd.DataFrame,
    min_enrolments: int = DEFAULT_MIN_ENROLMENT,
    charts_dir: Path = CHARTS_DIR,
) -> Path:
    """Chart 4: Top 5 and Bottom 5 course presentations by overall pass rate."""
    top_plot = top_df.sort_values("overall_pass_rate_pct", ascending=True).copy()
    bot_plot = bottom_df.sort_values("overall_pass_rate_pct", ascending=True).copy()

    fig, axes = plt.subplots(1, 2, figsize=(14, 5.2))

    # Top 5
    b1 = axes[0].barh(
        top_plot["course_presentation"],
        top_plot["overall_pass_rate_pct"],
        color="#1B7837",
        edgecolor="black",
        linewidth=0.5,
    )
    axes[0].set_title(f"Top 5 Presentations (Enrolments >= {min_enrolments})")
    axes[0].set_xlabel("Overall Pass Rate (%)")
    axes[0].set_xlim(0, 80)
    for bar, (_, row) in zip(b1, top_plot.iterrows()):
        axes[0].text(
            bar.get_width() + 1.0,
            bar.get_y() + bar.get_height() / 2,
            f"{row['overall_pass_rate_pct']:.1f}% (n={row['enrolments']:,})",
            va="center",
            fontsize=9,
            fontweight="bold",
        )

    # Bottom 5
    b2 = axes[1].barh(
        bot_plot["course_presentation"],
        bot_plot["overall_pass_rate_pct"],
        color="#D73027",
        edgecolor="black",
        linewidth=0.5,
    )
    axes[1].set_title(f"Bottom 5 Presentations (Enrolments >= {min_enrolments})")
    axes[1].set_xlabel("Overall Pass Rate (%)")
    axes[1].set_xlim(0, 80)
    for bar, (_, row) in zip(b2, bot_plot.iterrows()):
        axes[1].text(
            bar.get_width() + 1.0,
            bar.get_y() + bar.get_height() / 2,
            f"{row['overall_pass_rate_pct']:.1f}% (n={row['enrolments']:,})",
            va="center",
            fontsize=9,
            fontweight="bold",
        )

    fig.suptitle(
        f"Top 5 vs. Bottom 5 Course Presentations by Overall Pass Rate (Min Enrolment = {min_enrolments})",
        fontsize=13.5,
        fontweight="bold",
        y=1.02,
    )
    return _save_fig(fig, "04_top_bottom_presentations_pass_rate.png", charts_dir)


def plot_repeat_attempts(repeat_ct: pd.DataFrame, repeat_summary: pd.DataFrame, charts_dir: Path = CHARTS_DIR) -> Path:
    """Chart 5: Repeat attempts vs. outcome distribution and average assessment score."""
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5))

    # Left: Stacked outcome distribution
    repeat_ct.plot(
        kind="bar",
        stacked=True,
        color=[OUTCOME_COLORS[c] for c in repeat_ct.columns],
        edgecolor="white",
        linewidth=0.6,
        ax=axes[0],
    )
    axes[0].set_title("Final Result Distribution by Attempt History")
    axes[0].set_xlabel("Previous Attempts Group")
    axes[0].set_ylabel("Share of Enrolments (%)")
    axes[0].set_xticklabels(axes[0].get_xticklabels(), rotation=0)
    axes[0].legend(title="Final Result", loc="upper right")

    for container in axes[0].containers:
        labels = [f"{v:.1f}%" if v >= 6 else "" for v in container.datavalues]
        axes[0].bar_label(container, labels=labels, label_type="center", color="white", fontsize=8.5, fontweight="bold")

    # Right: Pass Rate vs Withdrawal Rate & Avg Score
    x = np.arange(len(repeat_summary))
    width = 0.35
    b1 = axes[1].bar(x - width / 2, repeat_summary["overall_pass_rate_pct"], width, label="Overall Pass Rate (%)", color="#1B7837")
    b2 = axes[1].bar(x + width / 2, repeat_summary["withdrawal_rate_pct"], width, label="Withdrawal Rate (%)", color="#FF7F00")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(repeat_summary["attempt_group"])
    axes[1].set_ylim(0, 65)
    axes[1].set_ylabel("Rate (%)")
    axes[1].set_title("Pass Rate vs. Withdrawal Rate by Attempt History")
    axes[1].legend()

    for bars in (b1, b2):
        for bar in bars:
            axes[1].text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 1,
                f"{bar.get_height():.1f}%",
                ha="center",
                fontsize=8.5,
                fontweight="bold",
            )

    fig.suptitle("Impact of Repeat Attempts on Student Outcomes", fontsize=14, fontweight="bold", y=1.02)
    return _save_fig(fig, "05_repeat_attempts_vs_outcomes.png", charts_dir)


def plot_missing_assessment_scores(
    missing_by_outcome: pd.DataFrame,
    missing_by_course: pd.DataFrame,
    charts_dir: Path = CHARTS_DIR,
) -> Path:
    """Chart 6: Missing assessment scores across outcomes and courses."""
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5))

    out_df = missing_by_outcome.set_index("final_result").reindex(OUTCOME_ORDER).reset_index()
    colors = [OUTCOME_COLORS[k] for k in out_df["final_result"]]
    b1 = axes[0].bar(out_df["final_result"], out_df["missing_avg_score_pct"], color=colors, edgecolor="black", linewidth=0.5)
    axes[0].set_title("% of Students with Missing Average Score by Outcome")
    axes[0].set_ylabel("Missing Average Score (%)")
    axes[0].set_ylim(0, 80)
    for bar, (_, row) in zip(b1, out_df.iterrows()):
        axes[0].text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1.5,
            f"{row['missing_avg_score_pct']:.1f}%\n({int(row['missing_avg_score_count']):,})",
            ha="center",
            fontsize=8.5,
            fontweight="bold",
        )

    c_df = missing_by_course.sort_values("missing_avg_score_pct", ascending=True)
    b2 = axes[1].barh(c_df["course_code"], c_df["missing_avg_score_pct"], color="#756BB1", edgecolor="black", linewidth=0.5)
    axes[1].set_title("% of Students with Missing Average Score by Course")
    axes[1].set_xlabel("Missing Average Score (%)")
    axes[1].set_xlim(0, 42)
    for bar, (_, row) in zip(b2, c_df.iterrows()):
        axes[1].text(
            bar.get_width() + 0.6,
            bar.get_y() + bar.get_height() / 2,
            f"{row['missing_avg_score_pct']:.1f}% ({int(row['missing_avg_score_count']):,})",
            va="center",
            fontsize=8.5,
            fontweight="bold",
        )

    fig.suptitle("Missing Assessment Score Analysis (Zero Scored Submissions)", fontsize=14, fontweight="bold", y=1.02)
    return _save_fig(fig, "06_missing_assessment_scores_analysis.png", charts_dir)


def plot_vle_engagement(df: pd.DataFrame, vle_by_tier: pd.DataFrame, charts_dir: Path = CHARTS_DIR) -> Path:
    """Chart 7: VLE active days by outcome and pass/withdrawal rates across VLE tiers."""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.2))

    sns.boxplot(
        data=df,
        x="final_result",
        y="vle_active_days",
        order=OUTCOME_ORDER,
        palette=OUTCOME_COLORS,
        hue="final_result",
        legend=False,
        showfliers=False,
        ax=axes[0],
    )
    axes[0].set_title("VLE Active Days by Final Result (Outliers Hidden)")
    axes[0].set_xlabel("Final Result")
    axes[0].set_ylabel("VLE Active Days")

    x = np.arange(len(vle_by_tier))
    width = 0.36
    b1 = axes[1].bar(x - width / 2, vle_by_tier["overall_pass_rate_pct"], width, label="Overall Pass Rate (%)", color="#1B7837")
    b2 = axes[1].bar(x + width / 2, vle_by_tier["withdrawal_rate_pct"], width, label="Withdrawal Rate (%)", color="#FF7F00")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(vle_by_tier["vle_engagement_tier"], rotation=18, ha="right")
    axes[1].set_ylim(0, 100)
    axes[1].set_ylabel("Rate (%)")
    axes[1].set_title("Pass vs. Withdrawal Rate by VLE Click Tier")
    axes[1].legend()

    for bars in (b1, b2):
        for bar in bars:
            axes[1].text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 1.5,
                f"{bar.get_height():.1f}%",
                ha="center",
                fontsize=8,
                fontweight="bold",
            )

    fig.suptitle("Student VLE Engagement & Academic Outcomes", fontsize=14, fontweight="bold", y=1.02)
    return _save_fig(fig, "07_vle_engagement_by_outcome.png", charts_dir)


def plot_registration_and_withdrawal_timing(df: pd.DataFrame, charts_dir: Path = CHARTS_DIR) -> Path:
    """Chart 8: Registration timing by outcome and unregistration day distribution."""
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5))

    reg_df = df.dropna(subset=["registration_day_from_start"]).copy()
    reg_df["registration_day_from_start"] = reg_df["registration_day_from_start"].astype(float)
    sns.boxplot(
        data=reg_df,
        x="final_result",
        y="registration_day_from_start",
        order=OUTCOME_ORDER,
        palette=OUTCOME_COLORS,
        hue="final_result",
        legend=False,
        showfliers=False,
        ax=axes[0],
    )
    axes[0].axhline(0, color="black", linestyle="--", linewidth=1, label="Course Start (Day 0)")
    axes[0].set_title("Registration Day Relative to Course Start")
    axes[0].set_xlabel("Final Result")
    axes[0].set_ylabel("Registration Day from Start")

    unreg = df["unregistration_day_from_start"].dropna().astype(float)
    axes[1].hist(unreg, bins=40, color="#FF7F00", edgecolor="black", alpha=0.85)
    axes[1].axvline(0, color="black", linestyle="--", linewidth=1.2, label="Course Start (Day 0)")
    axes[1].axvline(unreg.median(), color="#D73027", linestyle="-", linewidth=1.5, label=f"Median: Day {unreg.median():.0f}")
    axes[1].set_title(f"Unregistration Timing Distribution (n = {len(unreg):,})")
    axes[1].set_xlabel("Unregistration Day from Course Start")
    axes[1].set_ylabel("Number of Students")
    axes[1].legend()

    fig.suptitle("Enrolment & Withdrawal Timing Dynamics", fontsize=14, fontweight="bold", y=1.02)
    return _save_fig(fig, "08_registration_timing_and_withdrawal.png", charts_dir)


def generate_all_charts(
    df: pd.DataFrame,
    course_df: pd.DataFrame,
    pres_df: pd.DataFrame,
    top_df: pd.DataFrame,
    bottom_df: pd.DataFrame,
    repeat_ct: pd.DataFrame,
    repeat_summary: pd.DataFrame,
    missing_by_outcome: pd.DataFrame,
    missing_by_course: pd.DataFrame,
    vle_by_tier: pd.DataFrame,
    charts_dir: Path = CHARTS_DIR,
) -> List[Path]:
    """Generate and save all 9 portfolio visualisations."""
    return [
        plot_enrolment_distribution(df, charts_dir),
        plot_final_result_distribution(df, charts_dir),
        plot_course_performance(course_df, df, charts_dir),
        plot_presentation_heatmap(pres_df, charts_dir),
        plot_top_bottom_presentations(top_df, bottom_df, DEFAULT_MIN_ENROLMENT, charts_dir),
        plot_repeat_attempts(repeat_ct, repeat_summary, charts_dir),
        plot_missing_assessment_scores(missing_by_outcome, missing_by_course, charts_dir),
        plot_vle_engagement(df, vle_by_tier, charts_dir),
        plot_registration_and_withdrawal_timing(df, charts_dir),
    ]
