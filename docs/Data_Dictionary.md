# Data Dictionary

The source master contains 20 source/merged fields. The prepared CSV in `outputs/data/oulad_cleaned_sql_ready.csv` adds 15 engineered fields for an overall schema of 35 columns. Oracle SQL types below describe the Oracle implementation (`NUMBER` is used for integer and decimal numeric fields; flags use `NUMBER(1)` with `0`/`1` check constraints).

## 1. Source and merged fields

| Column | Oracle type | Nullable | Description & Observed Range |
|---|---|---|---|
| `course_code` | `VARCHAR2(10)` | No | Anonymized module identifier (`AAA`–`GGG`). |
| `course_domain` | `VARCHAR2(30)` | No | Academic domain (`STEM` or `Social Sciences`). |
| `course_name` | `VARCHAR2(100)` | No | Descriptive display label supplied in the prepared master; not a verified official module title. |
| `presentation_year` | `NUMBER(4)` | No | Academic presentation year (`2013` or `2014`). |
| `presentation_term` | `VARCHAR2(20)` | No | Presentation intake term (`February` or `October`). |
| `presentation_label` | `VARCHAR2(15)` | No | Short presentation label (`Feb-13`, `Oct-13`, `Feb-14`, `Oct-14`). |
| `student_id` | `NUMBER(10)` | No | Pseudonymous learner identifier (`28,785` unique values). |
| `previous_attempts` | `NUMBER(3)` | No | Number of previous attempts on the module (`0`–`6`). |
| `registration_day_from_start` | `NUMBER(5)` | Yes (`45` NULLs) | Registration day relative to presentation start (`-322` to `167`); negative values indicate registration before start. |
| `unregistration_day_from_start` | `NUMBER(5)` | Yes (`22,521` NULLs) | Unregistration day relative to presentation start (`-365` to `444`); structurally `NULL` for non-withdrawn records. |
| `withdrawal_data_check` | `VARCHAR2(100)` | No | Audit status comparing final result and unregistration information (`4` distinct categories). |
| `final_result` | `VARCHAR2(20)` | No | Final outcome (`Distinction`, `Pass`, `Fail`, or `Withdrawn`). |
| `assessments_defined` | `NUMBER(4)` | No | Number of assessments defined for the presentation (`5`–`14`). |
| `assessment_submission_records` | `NUMBER(4)` | No | Assessment submission records for the enrolment (`0`–`14`). |
| `assessment_scores_available` | `NUMBER(4)` | No | Number of submitted assessments with an available score (`0`–`14`). |
| `assessment_submissions_missing_score` | `NUMBER(4)` | No | Submitted assessments without a score (`0`–`3`). |
| `assessment_submission_gap` | `NUMBER(4)` | No | Difference between defined assessments and submission records (`0`–`14`). |
| `average_assessment_score_0_100` | `NUMBER(5,2)` | Yes (`6,773` NULLs) | Mean score across assessments with an available score (`0.00`–`100.00`); `NULL` if no scored assessment exists. |
| `vle_total_clicks` | `NUMBER(10)` | No | Total VLE click interactions for the enrolment (`0`–`24,139`). |
| `vle_active_days` | `NUMBER(5)` | No | Number of distinct days with at least one VLE interaction (`0`–`286`). |

## 2. Engineered fields

| Column | Oracle type | Description |
|---|---|---|
| `is_registration_day_missing` | `NUMBER(1)` | `1` if registration day is `NULL`, otherwise `0`. |
| `is_withdrawal_consistent` | `NUMBER(1)` | `1` if the withdrawal audit begins with `Consistent`, otherwise `0` (`102` flagged). |
| `has_assessment_score` | `NUMBER(1)` | `1` if `assessment_scores_available > 0`, otherwise `0`. |
| `has_missing_score_submission` | `NUMBER(1)` | `1` if `assessment_submissions_missing_score > 0`, otherwise `0`. |
| `is_pass_overall` | `NUMBER(1)` | `1` for `Pass` or `Distinction`, otherwise `0`. |
| `is_distinction` | `NUMBER(1)` | `1` if final result is `Distinction`, otherwise `0`. |
| `is_pass_only` | `NUMBER(1)` | `1` if final result is `Pass`, otherwise `0`. |
| `is_fail` | `NUMBER(1)` | `1` if final result is `Fail`, otherwise `0`. |
| `is_withdrawn` | `NUMBER(1)` | `1` if final result is `Withdrawn`, otherwise `0`. |
| `is_completed` | `NUMBER(1)` | `1` if final result is not `Withdrawn`, otherwise `0`. |
| `is_repeat_attempt` | `NUMBER(1)` | `1` if `previous_attempts > 0`, otherwise `0`. |
| `attempt_group` | `VARCHAR2(30)` | `0 (First Attempt)`, `1 (Second Attempt)`, or `2+ (Multiple Repeats)`. |
| `vle_clicks_per_active_day` | `NUMBER(8,2)` | `vle_total_clicks / vle_active_days` (`0.00` when `vle_active_days = 0`). |
| `vle_engagement_tier` | `VARCHAR2(30)` | `Zero Activity (0)`, `Low (1-300)`, `Moderate (301-1000)`, `High (1001-2500)`, or `Very High (>2500)`. |
| `presentation_sort_key` | `NUMBER(6)` | Chronological integer key (`presentation_year * 100 + month`, e.g., `201302`, `201310`). |

All flag values are `0`/`1` numeric values because Oracle SQL does not use SQL Server's `BIT` column type. The schema enforces this with `CHECK` constraints.
