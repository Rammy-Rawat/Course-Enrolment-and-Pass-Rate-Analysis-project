-- ============================================================================
-- OULAD Course Enrolment and Pass Rate Analysis
-- Oracle Database Cleanup / Reset Script (MANUAL USE ONLY)
--
-- WARNING: This script permanently drops all OULAD project views and tables
--          in the currently connected schema.
--          NEVER run this during normal pipeline execution.
--          Use ONLY when you deliberately want a clean-slate schema reset.
-- ============================================================================

DECLARE
    PROCEDURE drop_view_if_exists(p_view_name IN VARCHAR2) IS
        v_cnt NUMBER;
    BEGIN
        SELECT COUNT(*) INTO v_cnt
        FROM USER_VIEWS
        WHERE VIEW_NAME = UPPER(p_view_name);

        IF v_cnt > 0 THEN
            EXECUTE IMMEDIATE 'DROP VIEW ' || p_view_name;
            DBMS_OUTPUT.PUT_LINE('Dropped view: ' || p_view_name);
        END IF;
    END;

    PROCEDURE drop_table_if_exists(p_table_name IN VARCHAR2) IS
        v_cnt NUMBER;
    BEGIN
        SELECT COUNT(*) INTO v_cnt
        FROM USER_TABLES
        WHERE TABLE_NAME = UPPER(p_table_name);

        IF v_cnt > 0 THEN
            EXECUTE IMMEDIATE 'DROP TABLE ' || p_table_name || ' CASCADE CONSTRAINTS PURGE';
            DBMS_OUTPUT.PUT_LINE('Dropped table: ' || p_table_name);
        END IF;
    END;
BEGIN
    -- 1. Drop analytical views
    drop_view_if_exists('VW_STUDENT_ENROLMENT_MASTER');
    drop_view_if_exists('VW_MISSING_SCORES_ANALYSIS');
    drop_view_if_exists('VW_VLE_ENGAGEMENT_ANALYSIS');
    drop_view_if_exists('VW_REPEAT_ATTEMPTS_ANALYSIS');
    drop_view_if_exists('VW_PRESENTATION_PERFORMANCE');
    drop_view_if_exists('VW_COURSE_PERFORMANCE');
    drop_view_if_exists('VW_OVERALL_KPIS');

    -- 2. Drop tables in dependency order (child fact -> dimensions -> staging)
    drop_table_if_exists('FACT_STUDENT_ENROLMENTS');
    drop_table_if_exists('DIM_PRESENTATIONS');
    drop_table_if_exists('DIM_COURSES');
    drop_table_if_exists('STG_OULAD_RAW');
END;
/

PROMPT OULAD Oracle schema reset complete. You may now run 01_create_tables.sql.
