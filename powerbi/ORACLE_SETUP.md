# Repointing the Power BI report to Oracle

The supplied PBIX was originally authored against SQL Server. Replacing the SQL scripts does **not** automatically change the PBIX connection. Keep the PBIX as-is until an Oracle connection has been established and the queries have been repointed.

## Oracle connector prerequisites

Power BI Desktop supports an Oracle Database connector. The database must be reachable from the computer running Power BI. Depending on the Power BI Desktop version and environment, its managed Oracle driver may be used or Oracle Client/ODAC may be required. Follow the Microsoft connector prerequisites for your installed version.

## Repoint the main query

1. Open `OULAD_Course_Enrolment_Analysis.pbix` in Power BI Desktop.
2. Select **Transform data**.
3. Select the existing `vw_student_enrolment_master` query.
4. Open **Home > Advanced Editor**.
5. Use `oracle_m_queries/vw_student_enrolment_master.m` as the replacement query, changing `YOUR_HOST:1521/YOUR_SERVICE_NAME` to the connection address supplied by the Oracle database administrator.
6. Apply the change and check that the query returns the expected columns and 32,593 rows.

## Repoint the analytical view queries

For each existing query, use the corresponding `.m` file in `oracle_m_queries/`:

- `vw_overall_kpis.m`
- `vw_course_performance.m`
- `vw_presentation_performance.m`
- `vw_repeat_attempts_analysis.m`
- `vw_vle_engagement_analysis.m`
- `vw_missing_scores_analysis.m`

These query templates lowercase Oracle's unquoted column names so they remain compatible with the existing DAX field references. Reapply any Power Query steps that you added manually to your existing report. Do not replace queries until the Oracle views exist and the connection has been tested.

## Validate before saving

After repointing all queries, refresh the model and compare the unfiltered KPI cards against `sql/05_import_validation.sql`. Confirm the slicers and visuals still work. Save a new copy of the report before replacing your previous PBIX.
