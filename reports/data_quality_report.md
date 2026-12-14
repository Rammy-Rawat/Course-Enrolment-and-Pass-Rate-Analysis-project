# OULAD Dataset — Data Quality Report

## 1. Executive Summary
- **Source File:** `OULAD_Project_Core_Master.csv` (preserved read-only)
- **Total Rows (Raw -> Cleaned):** 32,593 -> 32,593
- **Columns (Raw -> Cleaned):** 20 -> 35 (added analytical & quality flags)
- **In-Memory Footprint (Raw):** 17.64 MB
- **Exact Duplicate Rows:** 0
- **Composite Key Duplicates (`course_code`, `presentation_label`, `student_id`):** 0

## 2. Missing Value Assessment & Handling Strategy
| Column | Missing Count | Missing % | Root Cause & Handling Decision |
|---|---:|---:|---|
| `registration_day_from_start` | 45 | 0.14% | Preserved as `NULL` (`Int64`); flagged via `is_registration_day_missing=1` to avoid distorting timing distributions. |
| `unregistration_day_from_start` | 22,521 | 69.10% | Structurally expected for non-withdrawn students (22,428) plus 93 withdrawn students missing an unregistration date. Preserved as `NULL`. |
| `average_assessment_score_0_100` | 6,773 | 20.78% | 100% of these rows have `assessment_scores_available == 0`. Preserved as `NULL` (not imputed with 0) and flagged via `has_assessment_score=0`. |

## 3. Consistency & Integrity Checks
| Check | Result | Count | Notes |
|---|---|---:|---|
| Unregistration day < Registration day | PASS | 0 | No chronological inversions |
| Assessment scores outside [0, 100] | PASS | 0 | All scores valid within 0-100 |
| Withdrawal consistency (`Review` records) | FLAGGED | 102 | Retained in dataset with `is_withdrawal_consistent=0` |
| Students with submitted-but-unscored assessments | FLAGGED | 161 | Flagged via `has_missing_score_submission=1` |

### Withdrawal Data Check Breakdown
- **Consistent - no withdrawal outcome or unregistration day:** 22,428 (68.81%)
- **Consistent - withdrawn outcome and unregistration day present:** 10,063 (30.87%)
- **Review - withdrawn outcome but unregistration day missing:** 93 (0.29%)
- **Review - unregistration day present but result is not Withdrawn:** 9 (0.03%)

## 4. Column-Level Profile (Raw Schema)
| Column | Dtype | Non-Null | Nulls | Null % | Unique |
|---|---|---:|---:|---:|---:|
| `course_code` | `object` | 32,593 | 0 | 0.00% | 7 |
| `course_domain` | `object` | 32,593 | 0 | 0.00% | 2 |
| `course_name` | `object` | 32,593 | 0 | 0.00% | 7 |
| `presentation_year` | `int64` | 32,593 | 0 | 0.00% | 2 |
| `presentation_term` | `object` | 32,593 | 0 | 0.00% | 2 |
| `presentation_label` | `object` | 32,593 | 0 | 0.00% | 4 |
| `student_id` | `int64` | 32,593 | 0 | 0.00% | 28,785 |
| `previous_attempts` | `int64` | 32,593 | 0 | 0.00% | 7 |
| `registration_day_from_start` | `float64` | 32,548 | 45 | 0.14% | 332 |
| `unregistration_day_from_start` | `float64` | 10,072 | 22,521 | 69.10% | 416 |
| `withdrawal_data_check` | `object` | 32,593 | 0 | 0.00% | 4 |
| `final_result` | `object` | 32,593 | 0 | 0.00% | 4 |
| `assessments_defined` | `int64` | 32,593 | 0 | 0.00% | 7 |
| `assessment_submission_records` | `int64` | 32,593 | 0 | 0.00% | 15 |
| `assessment_scores_available` | `int64` | 32,593 | 0 | 0.00% | 15 |
| `assessment_submissions_missing_score` | `int64` | 32,593 | 0 | 0.00% | 4 |
| `assessment_submission_gap` | `int64` | 32,593 | 0 | 0.00% | 15 |
| `average_assessment_score_0_100` | `float64` | 25,820 | 6,773 | 20.78% | 2,601 |
| `vle_total_clicks` | `int64` | 32,593 | 0 | 0.00% | 5,381 |
| `vle_active_days` | `int64` | 32,593 | 0 | 0.00% | 284 |

## 5. Database Load Readiness
- **Exported File:** `outputs/data/oulad_cleaned_sql_ready.csv`
- **Encoding:** UTF-8, comma-delimited, empty string (`""`) for `NULL`.
- **Type Safety:** Day offsets converted to nullable `Int64` (no `.0` suffix); binary flags encoded as portable numeric `1`/`0` values for database loading.