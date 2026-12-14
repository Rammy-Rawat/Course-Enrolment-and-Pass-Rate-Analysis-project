# Limitations

1. **Aggregated master grain (no weekly time-series VLE logs):** The supplied master dataset contains enrolment-level aggregates (`vle_total_clicks`, `vle_active_days`, `average_assessment_score_0_100`) rather than daily/weekly clickstreams or individual assessment event timestamps. As a result, engagement cannot be segmented by week or pre-exam vs. post-exam periods.
2. **Observational relationships (correlation, not causation):** High VLE clicks and active days strongly correlate with passing (e.g., **90.17%** overall pass rate for `>2,500` clicks vs. **0.09%** for `0` clicks), but this reflects both engagement and survivorship (students who withdraw earlier have less time to accumulate clicks).
3. **Missing demographic and socioeconomic context:** The master dataset does not include student age band, gender, highest education level, disability status, or Index of Multiple Deprivation (IMD), limiting demographic equity analysis.
4. **Structural and review data anomalies:**
   - `45` rows (`0.14%`) lack `registration_day_from_start`.
   - `102` rows (`0.31%`) have `withdrawal_data_check` flagged for review (`93` withdrawn without an unregistration date; `9` with an unregistration date but non-withdrawn outcome).
   - `6,773` enrolments (`20.78%`) have `NULL` `average_assessment_score_0_100` because no scored assessment is available (`assessment_scores_available = 0`).
   - `161` students have `173` submitted-but-unscored assessment records (`assessment_submissions_missing_score > 0`).
5. **Anonymized module identity:** OULAD uses anonymized module codes (`AAA`–`GGG`). Descriptive `course_name` values in the prepared master are display labels and should not be presented as verified official Open University module titles.
6. **Oracle execution status:** Oracle DDL, loader, views, and analytical scripts in `sql/` are prepared for Oracle Database 19c or later, **but have not yet been tested against a live Oracle database** and remain unverified until executed and checked via `sql/05_import_validation.sql`.
7. **Power BI connection portability:** The existing `powerbi/OULAD_Course_Enrolment_Analysis.pbix` **still uses SQL Server** (`localhost\SQLEXPRESS`, `OULAD_Analytics`). Replacing the SQL scripts with Oracle does not automatically update the PBIX connection; Oracle Power BI connectivity remains a **future manual step** using `powerbi/ORACLE_SETUP.md` and `powerbi/oracle_m_queries/` once the Oracle views exist.
