# Problem Statement and Objectives

## 1. Business problem

Online higher-education institutions experience high early attrition and wide performance disparities across modules, intake terms, and student cohorts. In this OULAD analysis of **32,593 student-course enrolments** (`28,785` unique learners) across **7 anonymized modules (`AAA`–`GGG`)** and **22 presentations**, nearly **1 in 3 enrolments (`31.16%`)** ends in withdrawal and only **47.20%** result in `Pass` or `Distinction`.

Without unified visibility across enrolment records, assessment submissions, and Virtual Learning Environment (VLE) engagement, academic leadership cannot easily identify:

- Which modules and presentations drive the highest withdrawal or failure rates.
- Whether repeat attempts improve or worsen student success.
- How missing assessment scores are distributed across final outcomes.
- How early VLE engagement and active days signal at-risk learners.

## 2. Project objectives

1. **Data quality and standardisation (Python):** Inspect and clean `OULAD_Project_Core_Master.csv` without altering the source file, preserve structural `NULL`s, engineer analytical flags, and export a 35-column SQL-ready CSV (`outputs/data/oulad_cleaned_sql_ready.csv`) alongside a formal Data Quality Report.
2. **Exploratory data analysis (Python):** Quantify overall, course, domain, and presentation outcomes; identify Top 5 and Bottom 5 presentations (minimum cohort size `500`); and analyse repeat-attempt patterns, missing assessment scores, and VLE engagement.
3. **Relational data modelling and SQL analytics (Oracle Database):** Create a staging table and normalized star schema, load the `32,593` prepared rows, enforce primary/foreign/check constraints, validate the data, answer core and advanced analytical questions, and expose reusable views. The Oracle implementation is in `sql/` for Oracle Database 19c or later (prepared, not yet executed against a live Oracle instance).
4. **Interactive reporting (Power BI):** Present the analysis in a three-page dashboard (`powerbi/OULAD_Course_Enrolment_Analysis.pbix`) with course, domain, year, and presentation slicers. The existing PBIX still uses SQL Server; repointing to Oracle views remains a future manual step documented in `powerbi/ORACLE_SETUP.md`.

## 3. Scope and terminology

OULAD module identifiers (`AAA`–`GGG`) are anonymized. This documentation preserves those identifiers and their documented academic domains (`STEM` and `Social Sciences`). Any descriptive `course_name` values in the prepared file are display labels, not verified official Open University module titles.
