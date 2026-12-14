# Business Insights and Recommendations

## 1. Key Analytical Insights

1. **High Withdrawal Drives Low Overall Pass Rate:**
   - Across `32,593` enrolments, the **Overall Pass Rate** (`Pass + Distinction`) is **47.20%**, while **31.16%** (`10,156`) withdraw and **21.64%** (`7,052`) fail.
   - Among students who remain enrolled until course completion (`22,437`), the **Completion Pass Rate** rises to **68.57%**, showing that retention—not just academic difficulty—is the primary bottleneck.

2. **STEM Courses Experience Higher Attrition Than Social Sciences:**
   - **Social Sciences** (`11,191` enrolments) achieved a **51.82%** overall pass rate and **25.07%** withdrawal rate.
   - **STEM** (`21,402` enrolments) achieved a **44.79%** overall pass rate and **34.34%** withdrawal rate.
   - **Module `CCC`** had the lowest pass rate (**37.84%**) and highest withdrawal rate (**44.54%**), followed by **Module `DDD`** (**41.61%** pass, **35.87%** withdrawal). OULAD module identifiers (`AAA`–`GGG`) are anonymized; descriptive labels in the working data should not be treated as official module titles.

3. **Presentation-Level Extremes (`min_enrolments >= 500`):**
   - **Top Performers:** `GGG (Oct-13)` (**62.18%**), `GGG (Oct-14)` (**59.28%**), `EEE (Oct-13)` (**57.89%**), `EEE (Oct-14)` (**57.58%**), and `GGG (Feb-14)` (**57.38%**).
   - **Bottom Performers:** `CCC (Feb-14)` (**34.25%**, `46.38%` withdrawal), `DDD (Feb-14)` (**39.01%**), `DDD (Feb-13)` (**39.14%**), `CCC (Oct-14)` (**40.63%**), and `DDD (Oct-13)` (**42.78%**).
   - *Threshold Note:* Module `AAA` presentations — `AAA (Oct-13)` (`72.58%`, `n=383`) and `AAA (Oct-14)` (`69.32%`, `n=365`) — have higher raw pass rates but are excluded from the `>= 500` ranking due to small cohort size.

4. **Repeat Attempts Signal Compounding Risk:**
   - First-time enrollees (`n = 28,421`) pass at **49.28%**.
   - Second-attempt students (`n = 3,299`) drop to **34.56%** pass (**30.59%** fail, **34.86%** withdrawn).
   - Multiple-repeat students (`2+`, `n = 873`) drop further to **27.49%** pass (**35.74%** fail, **36.77%** withdrawn).

5. **VLE Engagement Strongly Separates Pass from Withdrawal:**
   - Students with **Zero VLE Activity (`0` clicks, `n = 3,365`)** have a **0.09%** pass rate and **88.80%** withdrawal rate.
   - Pass rate climbs monotonically with engagement: **11.14%** (`1–300` clicks) → **51.11%** (`301–1,000`) → **75.98%** (`1,001–2,500`) → **90.17%** (`>2,500` clicks).
   - Median VLE active days: **103** (`Distinction`), **78** (`Pass`), **22** (`Fail`), and **7** (`Withdrawn`).

6. **Missing Assessment Scores Concentrate in Withdrawn & Failed Cohorts:**
   - `6,773` enrolments (`20.78%`) have zero scored assessments (`53.99%` of Withdrawn and `18.25%` of Fail students).
   - `161` students had `173` submitted-but-unscored assessment records requiring gradebook reconciliation.

---

## 2. Actionable Recommendations

1. **Early-Warning Retention Outreach in Weeks 1–4 (Target: `CCC` and `DDD`):**
   - Trigger automated tutor outreach for students with `< 10` VLE active days or zero clicks before/shortly after course start, especially in STEM modules (`CCC`, `DDD`; module identifiers are anonymized).
2. **Mandatory Onboarding & Support for Repeat Enrollees:**
   - Provide structured diagnostic check-ins and study-skills coaching to `previous_attempts >= 1` students at registration, as their pass rate is `14.7` to `21.8` percentage points lower than first-time learners.
3. **First-Assessment Submission Nudges:**
   - Monitor `assessment_submission_gap` after the first assignment deadline; early non-submission strongly precedes withdrawal.
4. **Gradebook Audit for Submitted-but-Unscored Records:**
   - Review the `173` submitted-but-unscored assessment records (`161` students) and `102` withdrawal-consistency review flags (`is_withdrawal_consistent = 0`) in the student information system.
