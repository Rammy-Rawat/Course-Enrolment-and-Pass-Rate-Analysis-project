# Methodology

## 1. End-to-end analytics pipeline

1. **Data inspection** (`notebooks/01_data_inspection.ipynb`, `src/data_loader.py`): loaded `OULAD_Project_Core_Master.csv` (32,593 rows × 20 columns), profiled columns and missingness, and checked exact and composite-key duplicates.
2. **Data cleaning and feature engineering** (`notebooks/02_data_cleaning.ipynb`, `src/data_cleaning.py`): stripped string whitespace, retained structural NULLs, converted day offsets to nullable integers, created outcome and quality flags, grouped repeat attempts, classified VLE activity tiers and generated a chronological presentation key.
3. **Exploratory analysis and Python visualization** (`notebooks/03_exploratory_data_analysis.ipynb`, `src/eda_analysis.py`, `src/visualizations.py`): computed overall/course/domain/presentation KPIs, top/bottom presentation rankings, repeat-attempt, missing-score and VLE engagement analyses. Results are exported as 10 summary CSVs and 9 PNG charts.
4. **Database-neutral CSV export**: the cleaned 35-column dataset is written to `outputs/data/oulad_cleaned_sql_ready.csv` with blank fields representing missing values. The existing Python calculations do not require a database connection.
5. **Oracle warehousing and validation** (`sql/01`–`07`): create the staging, dimension and fact tables; use `sql/02_load_staging.py` and `python-oracledb` to load the prepared CSV; populate the relational tables; create seven reporting views; and run validation, business analysis and advanced SQL scripts.
6. **Power BI reporting** (`powerbi/OULAD_Course_Enrolment_Analysis.pbix`): the report has three analysis pages. The PBIX was initially authored against SQL Server. Use the Oracle M query templates in `powerbi/oracle_m_queries/` and the instructions in `powerbi/ORACLE_SETUP.md` to repoint it to Oracle once the Oracle database is available.

## 2. Data quality principles

- Preserve structural NULLs rather than replacing them with fabricated zeroes.
- Retain and report withdrawal consistency flags rather than silently discarding anomalous rows.
- Keep the composite enrolment key `(course_code, presentation_label, student_id)` for duplicate checks and fact-table identity.
- Treat VLE activity and academic outcome relationships as observational associations, not causal effects.

## 3. Oracle implementation status

The Oracle scripts and loader are prepared, but Oracle execution and validation must be completed against a live Oracle Database connection. The baseline metrics are documented in `docs/KPI_Definitions.md` and are not represented as Oracle execution results until `sql/05_import_validation.sql` has been run successfully.
