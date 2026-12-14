# Power BI — OULAD Course Enrolment and Pass Rate Analysis

The report file is `OULAD_Course_Enrolment_Analysis.pbix`. It contains three pages: Executive Overview, Course Performance and Student Engagement.

## Current source status

- The existing `OULAD_Course_Enrolment_Analysis.pbix` **still uses SQL Server** (`localhost\SQLEXPRESS`, `OULAD_Analytics`) and was built against the earlier SQL Server views.
- The Oracle SQL scripts in `sql/` have **not yet been tested against a live Oracle database**.
- **Oracle Power BI connectivity remains a future manual step:** replacing the SQL scripts does not automatically change the PBIX data-source connection. Once your Oracle schema and views are created and validated, follow `ORACLE_SETUP.md` and `oracle_m_queries/` to repoint Power BI and refresh.

## Oracle connection

Use **Home > Get data > Oracle database** or the Oracle connector in Power Query. Enter the Oracle EZConnect address supplied by your database administrator, for example `db-host:1521/service_name`. Authentication is handled through Power BI's data-source settings; do not store credentials in an `.m` file.

Microsoft's Oracle connector supports Oracle Database 12c (12.1.0.2) and later. Driver requirements depend on the Power BI Desktop release and installation; check Microsoft's current Oracle connector prerequisites for the version installed on your machine.

## Repoint the Power BI queries

1. Open the PBIX and select **Transform data**.
2. For the main `vw_student_enrolment_master` query, open **Advanced Editor** and use `power_query_m_script.m` as the Oracle source template.
3. Replace `YOUR_HOST:1521/YOUR_SERVICE_NAME` with the actual EZConnect address.
4. For the six additional view queries, use the matching `.m` template in `oracle_m_queries/` or select the views through the Oracle Navigator.
5. Apply changes, refresh, and verify all columns, measures, slicers and visuals.
6. Save as a new PBIX copy until the Oracle-based report has been checked.

The M templates convert Oracle's unquoted uppercase column names to lowercase so existing DAX field references can remain consistent. Reapply any extra transformations that were made directly inside the previous Power Query model.

## Files

- `OULAD_Course_Enrolment_Analysis.pbix` — Existing three-page report.
- `dax_measures.dax` — DAX measure definitions.
- `oulad_theme.json` — Theme.
- `power_query_m_script.m` — Oracle M source for the master view.
- `oracle_m_queries/` — One M query template for each of the seven Oracle views.
- `ORACLE_SETUP.md` — Repointing instructions.
- `validation_checklist.csv` — Baseline KPI values for comparison.

Do not claim the PBIX is Oracle-connected until all source queries have been repointed and a successful refresh has been verified.
