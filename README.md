# Course Enrolment and Pass Rate Analysis (OULAD)

An end-to-end data analytics and visualization portfolio project using the **Open University Learning Analytics Dataset (OULAD)**. The analysis covers **32,593 student-course-presentation enrolments**, **28,785 unique students**, **7 anonymized modules** and **22 presentations**.

The project uses **Python** for cleaning, exploratory analysis and charts; **Oracle Database SQL** for relational storage, validation and analytical views; and **Power BI** for the three-page interactive report.

> **Project Implementation Status:**
> - **Python pipeline (`src/`, `notebooks/`):** Executed and verified.
> - **Oracle SQL scripts (`sql/`):** Prepared for Oracle Database 19c+, **not yet tested against a live Oracle database**.
> - **Power BI (`powerbi/OULAD_Course_Enrolment_Analysis.pbix`):** **Still uses SQL Server** (`localhost\SQLEXPRESS`, `OULAD_Analytics`); **Oracle Power BI connectivity remains a future manual step** (see [powerbi/ORACLE_SETUP.md](powerbi/ORACLE_SETUP.md)).
> - **Course naming note:** OULAD anonymizes the official module identities. Codes `AAA`–`GGG` and the supplied academic domains are retained; descriptive values in `course_name` are display labels, not verified official Open University course titles.

## 1. Business problem

Across the analysed enrolment records, **31.16%** end in withdrawal and **47.20%** result in Pass or Distinction. The project brings together enrolment outcomes, assessment participation and Virtual Learning Environment (VLE) activity to help investigate differences between courses and presentations, repeat attempts, missing assessment scores and engagement patterns.

## 2. Objectives

1. Inspect, clean and validate the supplied OULAD master dataset using Python while preserving structural missing values.
2. Produce reproducible exploratory analysis, charts and result tables.
3. Store the prepared enrolment data in an Oracle relational schema with staging, dimensions, a fact table, constraints, validation queries and reusable views.
4. Analyse outcomes by course, presentation, attempt group, assessment status and VLE engagement.
5. Present findings in a three-page Power BI dashboard.

## 3. Technology stack

- **Python:** pandas, NumPy, Matplotlib, Seaborn and Jupyter.
- **Database:** Oracle Database 19c or later; Oracle SQL and analytic functions.
- **Database client:** Oracle SQL Developer for VS Code.
- **CSV loading:** `python-oracledb` (optional dependency in `requirements-oracle.txt`).
- **Reporting:** Power BI Desktop, DAX and Power Query (M); **Streamlit + Plotly** (`stream.py`) for browser-based interactive analytics.
- **Documentation/version control:** Markdown, Mermaid, Git and GitHub.

## 4. Dataset and outputs

- Source: `OULAD_Project_Core_Master.csv` — 32,593 rows and 20 columns.
- Prepared data: `outputs/data/oulad_cleaned_sql_ready.csv` — 32,593 rows and 35 columns.
- Python results: 10 CSV summary tables in `outputs/results/`.
- Python charts: 9 PNG files in `outputs/charts/`.
- Data quality: `reports/data_quality_report.md` and `reports/data_quality_summary.csv`.

See [Data Dictionary](docs/Data_Dictionary.md), [Methodology](docs/Methodology.md) and [Limitations](docs/Limitations.md).

## 5. Workflow

```text
OULAD_Project_Core_Master.csv
          |
          v
Python inspection, cleaning, feature engineering and EDA
          |
          +--> 9 PNG charts + 10 result CSVs + data-quality report
          |
          v
outputs/data/oulad_cleaned_sql_ready.csv
          |
          v
Oracle schema: staging -> dimensions + fact -> 7 analytical views
          |
          v
Power BI: Executive Overview | Course Performance | Student Engagement
```

## 6. Key findings

All figures below are the established project analysis baselines; rerun Oracle validation after loading the Oracle schema to independently confirm them there.

- **Overall outcomes:** 47.20% overall pass rate (Pass + Distinction), 21.64% fail rate and 31.16% withdrawal rate. Excluding withdrawals, the completion pass rate is 68.57%.
- **Course/domain differences:** Social Sciences has a 51.82% overall pass rate and 25.07% withdrawal rate; STEM has a 44.79% pass rate and 34.34% withdrawal rate.
- **Course variation:** AAA has the highest course-level overall pass rate (70.99%); CCC has the lowest (37.84%) and the highest withdrawal rate (44.54%).
- **Presentations:** the highest eligible presentation pass rate is GGG (Oct-13), 62.18%; the lowest is CCC (Feb-14), 34.25%, using a minimum cohort size of 500.
- **Repeat attempts:** pass rate is 49.28% for first attempts, 34.56% for one previous attempt and 27.49% for two or more previous attempts.
- **Missing average assessment score:** 6,773 enrolments (20.78%) have no average score; this is concentrated among withdrawn enrolments.
- **VLE engagement:** pass rate increases across the observed engagement tiers, from 0.09% for zero activity to 90.17% for very high activity. This is an association, not evidence of causation.

See [Business Insights and Recommendations](docs/Business_Insights_and_Recommendations.md) and [KPI Definitions](docs/KPI_Definitions.md).

## 7. Power BI pages

`powerbi/OULAD_Course_Enrolment_Analysis.pbix` contains:

1. **Executive Overview:** overall KPIs, outcome distribution and course-level comparisons.
2. **Course Performance:** course/presentation pass rates, presentation ranking, withdrawals and course details.
3. **Student Engagement:** repeat attempts, VLE engagement, active days and missing assessment scores.

**Connection note:** The existing PBIX was originally created with a SQL Server data source. The Oracle SQL replacement does not automatically repoint the PBIX. Once the Oracle schema is available and tested, follow [Power BI Oracle Setup](powerbi/ORACLE_SETUP.md) and use the M query templates in `powerbi/oracle_m_queries/` before refreshing the PBIX.

## 8. How to run the project

### A. Python analysis

From the project root:

```powershell
python -m pip install -r requirements.txt
python main.py
```

This regenerates the cleaned CSV, EDA result CSVs, charts and data-quality report. It does not connect to Oracle.

### B. Oracle Database

You need an Oracle Database instance and a schema account. The VS Code extension is a client tool, not the database server.

Install the optional loader driver:

```powershell
python -m pip install -r requirements-oracle.txt
```

Set connection variables in PowerShell (replace placeholders with your actual connection details):

```powershell
$env:ORACLE_USER = "YOUR_SCHEMA_USER"
$env:ORACLE_PASSWORD = "YOUR_SCHEMA_PASSWORD"
$env:ORACLE_DSN = "YOUR_HOST:1521/YOUR_SERVICE_NAME"
```

Run the following sequence:

1. Open an Oracle SQL Developer for VS Code connection to the same schema and run `sql/01_create_tables.sql` once.
2. From the project root run `python .\sql\02_load_staging.py`.
3. Run `sql/03_populate_dimensions_and_fact.sql`.
4. Run `sql/04_create_views.sql`.
5. Run `sql/05_import_validation.sql` and compare the output to the expected baselines.
6. Run `sql/06_business_analysis.sql` and `sql/07_advanced_queries.sql`.

Detailed setup, rerun and safety notes are in [Oracle SQL README](sql/README.md).

### C. Streamlit Interactive Web Dashboard

An interactive three-page browser dashboard (`stream.py`) built with **Streamlit**, **Plotly**, and **Pandas** reads directly from `outputs/data/oulad_cleaned_sql_ready.csv` using project-relative paths.

- **Features:**
  - Dynamic sidebar filters for **Academic Domain**, **Module Code (`AAA`–`GGG`)**, **Academic Year**, and **Presentation**, plus a **Clear / Reset Filters** button and graceful empty-state handling.
  - **Page 1: Executive Overview** — 6 weighted KPI cards, outcome distribution donut chart, course-wise enrolment bar chart, outcome composition stacked bar chart, and horizontal pass-rate bar chart.
  - **Page 2: Course & Presentation Performance** — Presentation pass-rate comparison, Top 5 and Bottom 5 presentations (`>= 500` enrolment threshold), course withdrawal rates, and performance summary table.
  - **Page 3: Student Engagement & Assessment** — Repeat attempts vs. pass rate, VLE engagement tiers vs. pass rate, average active days by outcome, missing assessment scores by outcome, and assessment score boxplots (scored enrolments only).
- **Screenshots (Placeholders):**
  - `docs/screenshots/streamlit_page1_executive_overview.png` *(capture after running locally if desired)*
  - `docs/screenshots/streamlit_page2_course_presentation.png`
  - `docs/screenshots/streamlit_page3_engagement_assessment.png`

Run locally from the project root:

```powershell
pip install -r requirements-streamlit.txt
streamlit run stream.py
```

### D. Power BI

Open `powerbi/OULAD_Course_Enrolment_Analysis.pbix`. To refresh using Oracle rather than the original SQL Server source, first create the Oracle schema and views, then follow [powerbi/ORACLE_SETUP.md](powerbi/ORACLE_SETUP.md). Do not expect Refresh to work against Oracle until all Power Query sources have been repointed.

## 9. Repository structure

```text
├── OULAD_Project_Core_Master.csv
├── main.py
├── stream.py                    # Interactive 3-page Streamlit + Plotly dashboard
├── requirements.txt
├── requirements-oracle.txt
├── requirements-streamlit.txt
├── README.md
├── archive/                     # Historical SQL Server validation archive
├── docs/
├── src/
├── notebooks/
├── sql/                         # Oracle DDL, CSV loader, queries, views & verification
├── powerbi/                     # PBIX, DAX, theme and Oracle M query templates
├── outputs/
│   ├── data/
│   ├── results/
│   └── charts/
└── reports/
```

## 10. Validation status and limitations

The Python and previous SQL Server implementation have established the baseline figures. The Oracle scripts and loader in `sql/` are syntactically complete and ready for Oracle Database 19c or later, with **live database validation pending execution of `sql/05_import_validation.sql` against an Oracle instance**.

The source master is aggregated at enrolment grain and does not contain weekly VLE activity logs or detailed assessment event timestamps. Engagement patterns are observational and must not be presented as causal effects.


