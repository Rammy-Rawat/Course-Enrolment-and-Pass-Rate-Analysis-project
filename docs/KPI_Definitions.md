# KPI Definitions

The KPI definitions are shared across Python (`src/eda_analysis.py`), Oracle SQL (`sql/04_create_views.sql`) and Power BI (`powerbi/dax_measures.dax`). The values below are the established project baselines from the existing analysis; run the Oracle validation script to confirm them in the Oracle schema.

| KPI | Business definition | Formula / logic | Baseline |
|---|---|---|---:|
| **Total Enrolments** | Number of student-course-presentation enrolment records | `COUNT(*)` | **32,593** |
| **Unique Students** | Distinct learners across all records | `COUNT(DISTINCT STUDENT_ID)` | **28,785** |
| **Repeat Enrolments** | Enrolments with at least one previous attempt | `SUM(IS_REPEAT_ATTEMPT)` | **4,172** |
| **Overall Pass Rate (%)** | Share of all enrolments receiving Pass or Distinction | `(Pass + Distinction) / all enrolments * 100` | **47.20%** |
| **Completion Pass Rate (%)** | Pass rate among non-withdrawn enrolments | `(Pass + Distinction) / completed enrolments * 100` | **68.57%** |
| **Distinction Rate (%)** | Share of all enrolments receiving Distinction | `Distinction / all enrolments * 100` | **9.28%** |
| **Pass-Only Rate (%)** | Share receiving Pass but not Distinction | `Pass / all enrolments * 100` | **37.93%** |
| **Fail Rate (%)** | Share ending in Fail | `Fail / all enrolments * 100` | **21.64%** |
| **Withdrawal Rate (%)** | Share ending in Withdrawn | `Withdrawn / all enrolments * 100` | **31.16%** |
| **Missing Average Score Rate (%)** | Share with no available scored assessment average | `Missing average score / all enrolments * 100` | **20.78%** |
| **Zero VLE Activity (%)** | Share with zero recorded VLE clicks | `Zero-click enrolments / all enrolments * 100` | **10.32%** |
| **Top/Bottom Presentation Rank** | Rank by overall pass rate among cohorts with at least 500 enrolments | `ROW_NUMBER()` after cohort-size filter | Top: `GGG (Oct-13)` 62.18%; Bottom: `CCC (Feb-14)` 34.25% |

**Important denominator distinction:** Overall pass rate includes all enrolments, including withdrawals, in the denominator. Completion pass rate excludes withdrawn enrolments. Do not present these two rates as interchangeable.
