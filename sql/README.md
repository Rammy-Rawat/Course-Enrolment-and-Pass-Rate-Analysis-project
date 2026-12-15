# Oracle SQL implementation — OULAD analytics

This folder contains the Oracle Database version of the project's schema, staging load, validation, business queries, advanced SQL and seven reporting views.

**Target:** Oracle Database 19c or later. The scripts create objects in the currently connected user's schema; they do not create an Oracle database or user.

> **Execution Status:** These Oracle scripts are **prepared but have not yet been tested against a live Oracle database**. All benchmarks listed below come from the verified Python and earlier SQL Server runs.

## Important prerequisites

- An Oracle Database instance (local or remote) must be available.
- The connected schema must have permission to create tables, views and indexes and to query its own objects.
- Oracle SQL Developer for VS Code is a client extension; it is not the Oracle Database server.
- Python 3.10+ and the optional `python-oracledb` dependency are required for the CSV loader.

## Execution order

1. Open VS Code and connect to the target Oracle schema using the Oracle SQL Developer extension.
2. Run `01_create_tables.sql` once in a clean, dedicated schema. It creates `STG_OULAD_RAW`, `DIM_COURSES`, `DIM_PRESENTATIONS` and `FACT_STUDENT_ENROLMENTS`.
3. From the project root, install the optional dependency:

   ```powershell
   python -m pip install -r requirements-oracle.txt
   ```

4. Set Oracle connection environment variables in the same PowerShell window. Replace the placeholders with details from your database administrator:

   ```powershell
   $env:ORACLE_USER = "YOUR_SCHEMA_USER"
   $env:ORACLE_PASSWORD = "YOUR_SCHEMA_PASSWORD"
   $env:ORACLE_DSN = "YOUR_HOST:1521/YOUR_SERVICE_NAME"
   ```

5. From the project root, load the cleaned CSV into the staging table:

   ```powershell
   python .\sql\02_load_staging.py
   ```

   The loader reads `outputs/data/oulad_cleaned_sql_ready.csv`, preserves blank CSV values as Oracle `NULL`, and uses batch inserts. If staging already contains rows, the loader stops rather than duplicating them. Use `--replace` only when you deliberately want to replace the staging contents:

   ```powershell
   python .\sql\02_load_staging.py --replace
   ```

6. Run `03_populate_dimensions_and_fact.sql`. It replaces rows only in this project's three target dimension/fact tables using the staging contents. It commits on success and rolls back on error.
7. Run `04_create_views.sql` to create or replace the seven reporting views.
8. Run `05_import_validation.sql` (or the consolidated `08_consolidated_verification.sql`) and inspect row counts, NULL counts, duplicate checks, metadata and KPI baselines.
9. Run `06_business_analysis.sql` and `07_advanced_queries.sql` for the core and advanced analytical questions.

In Oracle SQL Developer for VS Code, open a worksheet for the connected schema. Use **F5 (Execute as Script)** for a complete `.sql` file. Use **Ctrl+Enter** for a single selected statement. The extension's official guide documents these worksheet execution modes.

## Objects created

| Object | Purpose | Expected rows |
|---|---|---:|
| `STG_OULAD_RAW` | Landing table for the 35-column cleaned CSV | 32,593 |
| `DIM_COURSES` | Course/module code and domain lookup | 7 |
| `DIM_PRESENTATIONS` | Course-presentation attributes | 22 |
| `FACT_STUDENT_ENROLMENTS` | One row per course-presentation-student enrolment | 32,593 |

Reporting views:

- `VW_OVERALL_KPIS`
- `VW_COURSE_PERFORMANCE`
- `VW_PRESENTATION_PERFORMANCE`
- `VW_REPEAT_ATTEMPTS_ANALYSIS`
- `VW_VLE_ENGAGEMENT_ANALYSIS`
- `VW_MISSING_SCORES_ANALYSIS`
- `VW_STUDENT_ENROLMENT_MASTER`

## Expected unfiltered baseline

| Metric | Expected value |
|---|---:|
| Total enrolments | 32,593 |
| Unique students | 28,785 |
| Repeat enrolments | 4,172 |
| Overall pass count | 15,385 |
| Distinction | 3,024 |
| Pass only | 12,361 |
| Fail | 7,052 |
| Withdrawn | 10,156 |
| Overall pass rate | 47.20% |
| Completion pass rate (withdrawn excluded) | 68.57% |
| Fail rate | 21.64% |
| Withdrawal rate | 31.16% |

These are expected validation benchmarks based on the existing Python/SQL Server analysis. Oracle execution has not been claimed until the scripts are run against a real Oracle database and the validation output is checked.

## Safety and reruns

- `01_create_tables.sql` is **safe to rerun**: it checks `USER_TABLES` and `USER_INDEXES` and skips existing objects without ever dropping tables automatically.
- If you deliberately want a clean-slate schema reset, run `00_reset_schema.sql` manually (this permanently drops the OULAD views and tables). Never run `00_reset_schema.sql` during normal execution.
- The loader refuses to add rows to a non-empty staging table unless `--replace` is supplied.
- `03_populate_dimensions_and_fact.sql` replaces the contents of this project's dimension and fact tables. It does not affect other schemas or unrelated objects.
- Never put database passwords directly into source files or commit environment files.
- If an execution fails, inspect the first Oracle error before rerunning dependent scripts.

## Power BI

The existing PBIX was originally created using SQL Server. It will not switch to Oracle just because these SQL files are replaced. See `../powerbi/ORACLE_SETUP.md` and the M query templates in `../powerbi/oracle_m_queries/` to repoint Power BI after Oracle views have been created and tested.
