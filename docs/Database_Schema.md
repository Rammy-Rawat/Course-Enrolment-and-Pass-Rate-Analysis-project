# Oracle Database Schema — OULAD Analytics

The Oracle implementation uses a **staging + normalized star-schema** pattern in the currently connected Oracle user's schema. The DDL is in [`sql/01_create_tables.sql`](../sql/01_create_tables.sql), the CSV loader is [`sql/02_load_staging.py`](../sql/02_load_staging.py), and the dimension/fact load is [`sql/03_populate_dimensions_and_fact.sql`](../sql/03_populate_dimensions_and_fact.sql).

## 1. Star-schema ER diagram

```mermaid
erDiagram
    DIM_COURSES ||--o{ DIM_PRESENTATIONS : "has presentations"
    DIM_PRESENTATIONS ||--o{ FACT_STUDENT_ENROLMENTS : "contains enrolments"
    DIM_COURSES {
        VARCHAR2 course_code PK
        VARCHAR2 course_name
        VARCHAR2 course_domain
    }
    DIM_PRESENTATIONS {
        VARCHAR2 course_code PK, FK
        VARCHAR2 presentation_label PK
        NUMBER presentation_year
        VARCHAR2 presentation_term
        NUMBER presentation_sort_key
        NUMBER assessments_defined
    }
    FACT_STUDENT_ENROLMENTS {
        VARCHAR2 course_code PK, FK
        VARCHAR2 presentation_label PK, FK
        NUMBER student_id PK
        NUMBER previous_attempts
        NUMBER registration_day_from_start
        NUMBER unregistration_day_from_start
        VARCHAR2 withdrawal_data_check
        VARCHAR2 final_result
        NUMBER average_assessment_score_0_100
        NUMBER vle_total_clicks
        NUMBER vle_active_days
        NUMBER is_pass_overall
        NUMBER is_distinction
        NUMBER is_pass_only
        NUMBER is_fail
        NUMBER is_withdrawn
        NUMBER is_completed
        NUMBER is_repeat_attempt
        VARCHAR2 attempt_group
        NUMBER vle_clicks_per_active_day
        VARCHAR2 vle_engagement_tier
    }
```

`STG_OULAD_RAW` is the landing table and is intentionally omitted from the star-schema relationships. It holds all 35 CSV columns before dimension/fact loading.

## 2. Table summary

| Table | Role | Expected rows | Primary key |
|---|---|---:|---|
| `STG_OULAD_RAW` | Landing table for the cleaned 35-column CSV | 32,593 | None (load/validation staging) |
| `DIM_COURSES` | Module code, display label and academic domain | 7 | `COURSE_CODE` |
| `DIM_PRESENTATIONS` | Course-presentation metadata and chronological sort key | 22 | `(COURSE_CODE, PRESENTATION_LABEL)` |
| `FACT_STUDENT_ENROLMENTS` | One row per course-presentation-student enrolment | 32,593 | `(COURSE_CODE, PRESENTATION_LABEL, STUDENT_ID)` |

## 3. Data types and integrity

- Text fields use Oracle `VARCHAR2`.
- Integer-like fields use Oracle `NUMBER(p)`; decimal measurements use `NUMBER(p,s)`.
- Binary flags use `NUMBER(1)` with `CHECK (... IN (0,1))`, because Oracle SQL does not use SQL Server's `BIT` type.
- Foreign keys connect `DIM_PRESENTATIONS` to `DIM_COURSES`, and `FACT_STUDENT_ENROLMENTS` to `DIM_PRESENTATIONS`.
- Check constraints validate course domain, presentation term, final result, score range, non-negative VLE values, flag values and the unregistration/registration date relationship.
- Supporting indexes cover final result, student ID and previous-attempt groupings.

## 4. Reporting views (`sql/04_create_views.sql`)

- `VW_OVERALL_KPIS` — one-row unfiltered KPI summary.
- `VW_COURSE_PERFORMANCE` — course-level enrolment and outcome metrics.
- `VW_PRESENTATION_PERFORMANCE` — presentation-level metrics and chronological sort key.
- `VW_REPEAT_ATTEMPTS_ANALYSIS` — outcomes and scores by attempt group.
- `VW_VLE_ENGAGEMENT_ANALYSIS` — outcomes and scores by VLE engagement tier.
- `VW_MISSING_SCORES_ANALYSIS` — missing assessment scores by final result.
- `VW_STUDENT_ENROLMENT_MASTER` — enriched enrolment-grain view for Power BI.

Oracle object names are unquoted and therefore stored in uppercase in the Oracle data dictionary. The supplied Power Query M templates lowercase returned column names so existing DAX field references can be retained.

## 5. Execution status

The schema and scripts are prepared for Oracle Database 19c or later. Actual Oracle table creation, loading and validation remain pending until the scripts are executed against a real Oracle database connection. Expected row counts are validation targets, not claims of an Oracle execution that has not occurred.
