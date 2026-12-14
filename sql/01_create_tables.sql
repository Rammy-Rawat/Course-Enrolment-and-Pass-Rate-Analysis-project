-- ============================================================================
-- OULAD Course Enrolment and Pass Rate Analysis
-- Oracle Database DDL (Oracle Database 19c+)
-- Creates objects in the currently connected Oracle user schema.
-- Safe to rerun: checks USER_TABLES / USER_INDEXES and skips existing objects.
-- Never drops tables automatically. For a deliberate reset, run
-- sql/00_reset_schema.sql manually first.
-- ============================================================================

DECLARE
    v_cnt NUMBER;
BEGIN
    -- 1. Staging table: exactly 35 columns in the cleaned CSV column order.
    SELECT COUNT(*) INTO v_cnt FROM USER_TABLES WHERE TABLE_NAME = 'STG_OULAD_RAW';
    IF v_cnt = 0 THEN
        EXECUTE IMMEDIATE q'[
            CREATE TABLE STG_OULAD_RAW (
                COURSE_CODE                           VARCHAR2(10 CHAR)  NOT NULL,
                COURSE_DOMAIN                         VARCHAR2(30 CHAR)  NOT NULL,
                COURSE_NAME                           VARCHAR2(100 CHAR) NOT NULL,
                PRESENTATION_YEAR                     NUMBER(4)          NOT NULL,
                PRESENTATION_TERM                     VARCHAR2(20 CHAR)  NOT NULL,
                PRESENTATION_LABEL                    VARCHAR2(15 CHAR)  NOT NULL,
                STUDENT_ID                            NUMBER(10)         NOT NULL,
                PREVIOUS_ATTEMPTS                     NUMBER(3)          NOT NULL,
                REGISTRATION_DAY_FROM_START           NUMBER(5),
                UNREGISTRATION_DAY_FROM_START         NUMBER(5),
                WITHDRAWAL_DATA_CHECK                 VARCHAR2(100 CHAR) NOT NULL,
                FINAL_RESULT                          VARCHAR2(20 CHAR)  NOT NULL,
                ASSESSMENTS_DEFINED                   NUMBER(4)          NOT NULL,
                ASSESSMENT_SUBMISSION_RECORDS         NUMBER(4)          NOT NULL,
                ASSESSMENT_SCORES_AVAILABLE           NUMBER(4)          NOT NULL,
                ASSESSMENT_SUBMISSIONS_MISSING_SCORE  NUMBER(4)          NOT NULL,
                ASSESSMENT_SUBMISSION_GAP             NUMBER(4)          NOT NULL,
                AVERAGE_ASSESSMENT_SCORE_0_100        NUMBER(5,2),
                VLE_TOTAL_CLICKS                      NUMBER(10)         NOT NULL,
                VLE_ACTIVE_DAYS                       NUMBER(5)          NOT NULL,
                IS_REGISTRATION_DAY_MISSING           NUMBER(1)          NOT NULL CHECK (IS_REGISTRATION_DAY_MISSING IN (0,1)),
                IS_WITHDRAWAL_CONSISTENT              NUMBER(1)          NOT NULL CHECK (IS_WITHDRAWAL_CONSISTENT IN (0,1)),
                HAS_ASSESSMENT_SCORE                  NUMBER(1)          NOT NULL CHECK (HAS_ASSESSMENT_SCORE IN (0,1)),
                HAS_MISSING_SCORE_SUBMISSION          NUMBER(1)          NOT NULL CHECK (HAS_MISSING_SCORE_SUBMISSION IN (0,1)),
                IS_PASS_OVERALL                       NUMBER(1)          NOT NULL CHECK (IS_PASS_OVERALL IN (0,1)),
                IS_DISTINCTION                        NUMBER(1)          NOT NULL CHECK (IS_DISTINCTION IN (0,1)),
                IS_PASS_ONLY                          NUMBER(1)          NOT NULL CHECK (IS_PASS_ONLY IN (0,1)),
                IS_FAIL                               NUMBER(1)          NOT NULL CHECK (IS_FAIL IN (0,1)),
                IS_WITHDRAWN                          NUMBER(1)          NOT NULL CHECK (IS_WITHDRAWN IN (0,1)),
                IS_COMPLETED                          NUMBER(1)          NOT NULL CHECK (IS_COMPLETED IN (0,1)),
                IS_REPEAT_ATTEMPT                     NUMBER(1)          NOT NULL CHECK (IS_REPEAT_ATTEMPT IN (0,1)),
                ATTEMPT_GROUP                         VARCHAR2(30 CHAR)  NOT NULL,
                VLE_CLICKS_PER_ACTIVE_DAY             NUMBER(8,2)        NOT NULL,
                VLE_ENGAGEMENT_TIER                   VARCHAR2(30 CHAR)  NOT NULL,
                PRESENTATION_SORT_KEY                 NUMBER(6)          NOT NULL,
                CONSTRAINT CK_STG_FINAL_RESULT CHECK (FINAL_RESULT IN ('Distinction','Pass','Fail','Withdrawn')),
                CONSTRAINT CK_STG_SCORE_RANGE CHECK (AVERAGE_ASSESSMENT_SCORE_0_100 IS NULL OR AVERAGE_ASSESSMENT_SCORE_0_100 BETWEEN 0 AND 100),
                CONSTRAINT CK_STG_VLE_NONNEG CHECK (VLE_TOTAL_CLICKS >= 0 AND VLE_ACTIVE_DAYS >= 0)
            )
        ]';
    END IF;

    -- 2. Course dimension: one row per module code (7 expected).
    SELECT COUNT(*) INTO v_cnt FROM USER_TABLES WHERE TABLE_NAME = 'DIM_COURSES';
    IF v_cnt = 0 THEN
        EXECUTE IMMEDIATE q'[
            CREATE TABLE DIM_COURSES (
                COURSE_CODE   VARCHAR2(10 CHAR)  NOT NULL,
                COURSE_NAME   VARCHAR2(100 CHAR) NOT NULL,
                COURSE_DOMAIN VARCHAR2(30 CHAR)  NOT NULL,
                CONSTRAINT PK_DIM_COURSES PRIMARY KEY (COURSE_CODE),
                CONSTRAINT CK_DIM_COURSES_DOMAIN CHECK (COURSE_DOMAIN IN ('STEM','Social Sciences'))
            )
        ]';
    END IF;

    -- 3. Presentation dimension: one row per course/presentation (22 expected).
    SELECT COUNT(*) INTO v_cnt FROM USER_TABLES WHERE TABLE_NAME = 'DIM_PRESENTATIONS';
    IF v_cnt = 0 THEN
        EXECUTE IMMEDIATE q'[
            CREATE TABLE DIM_PRESENTATIONS (
                COURSE_CODE           VARCHAR2(10 CHAR) NOT NULL,
                PRESENTATION_LABEL    VARCHAR2(15 CHAR) NOT NULL,
                PRESENTATION_YEAR     NUMBER(4)         NOT NULL,
                PRESENTATION_TERM     VARCHAR2(20 CHAR) NOT NULL,
                PRESENTATION_SORT_KEY NUMBER(6)         NOT NULL,
                ASSESSMENTS_DEFINED   NUMBER(4)         NOT NULL,
                CONSTRAINT PK_DIM_PRESENTATIONS PRIMARY KEY (COURSE_CODE, PRESENTATION_LABEL),
                CONSTRAINT FK_DIM_PRES_COURSE FOREIGN KEY (COURSE_CODE)
                    REFERENCES DIM_COURSES (COURSE_CODE),
                CONSTRAINT CK_DIM_PRES_TERM CHECK (PRESENTATION_TERM IN ('February','October')),
                CONSTRAINT CK_DIM_PRES_ASSESSMENTS CHECK (ASSESSMENTS_DEFINED >= 0)
            )
        ]';
    END IF;

    -- 4. Fact table: one row per (course_code, presentation_label, student_id).
    SELECT COUNT(*) INTO v_cnt FROM USER_TABLES WHERE TABLE_NAME = 'FACT_STUDENT_ENROLMENTS';
    IF v_cnt = 0 THEN
        EXECUTE IMMEDIATE q'[
            CREATE TABLE FACT_STUDENT_ENROLMENTS (
                COURSE_CODE                          VARCHAR2(10 CHAR)  NOT NULL,
                PRESENTATION_LABEL                   VARCHAR2(15 CHAR)  NOT NULL,
                STUDENT_ID                           NUMBER(10)         NOT NULL,
                PREVIOUS_ATTEMPTS                    NUMBER(3)          NOT NULL,
                REGISTRATION_DAY_FROM_START          NUMBER(5),
                UNREGISTRATION_DAY_FROM_START        NUMBER(5),
                WITHDRAWAL_DATA_CHECK                VARCHAR2(100 CHAR) NOT NULL,
                FINAL_RESULT                         VARCHAR2(20 CHAR)  NOT NULL,
                ASSESSMENT_SUBMISSION_RECORDS        NUMBER(4)          NOT NULL,
                ASSESSMENT_SCORES_AVAILABLE          NUMBER(4)          NOT NULL,
                ASSESSMENT_SUBMISSIONS_MISSING_SCORE NUMBER(4)          NOT NULL,
                ASSESSMENT_SUBMISSION_GAP            NUMBER(4)          NOT NULL,
                AVERAGE_ASSESSMENT_SCORE_0_100       NUMBER(5,2),
                VLE_TOTAL_CLICKS                     NUMBER(10)         NOT NULL,
                VLE_ACTIVE_DAYS                      NUMBER(5)          NOT NULL,
                IS_REGISTRATION_DAY_MISSING          NUMBER(1)          NOT NULL CHECK (IS_REGISTRATION_DAY_MISSING IN (0,1)),
                IS_WITHDRAWAL_CONSISTENT             NUMBER(1)          NOT NULL CHECK (IS_WITHDRAWAL_CONSISTENT IN (0,1)),
                HAS_ASSESSMENT_SCORE                 NUMBER(1)          NOT NULL CHECK (HAS_ASSESSMENT_SCORE IN (0,1)),
                HAS_MISSING_SCORE_SUBMISSION         NUMBER(1)          NOT NULL CHECK (HAS_MISSING_SCORE_SUBMISSION IN (0,1)),
                IS_PASS_OVERALL                      NUMBER(1)          NOT NULL CHECK (IS_PASS_OVERALL IN (0,1)),
                IS_DISTINCTION                       NUMBER(1)          NOT NULL CHECK (IS_DISTINCTION IN (0,1)),
                IS_PASS_ONLY                         NUMBER(1)          NOT NULL CHECK (IS_PASS_ONLY IN (0,1)),
                IS_FAIL                              NUMBER(1)          NOT NULL CHECK (IS_FAIL IN (0,1)),
                IS_WITHDRAWN                         NUMBER(1)          NOT NULL CHECK (IS_WITHDRAWN IN (0,1)),
                IS_COMPLETED                         NUMBER(1)          NOT NULL CHECK (IS_COMPLETED IN (0,1)),
                IS_REPEAT_ATTEMPT                    NUMBER(1)          NOT NULL CHECK (IS_REPEAT_ATTEMPT IN (0,1)),
                ATTEMPT_GROUP                        VARCHAR2(30 CHAR)  NOT NULL,
                VLE_CLICKS_PER_ACTIVE_DAY            NUMBER(8,2)        NOT NULL,
                VLE_ENGAGEMENT_TIER                  VARCHAR2(30 CHAR)  NOT NULL,
                CONSTRAINT PK_FACT_STUDENT_ENROLMENTS
                    PRIMARY KEY (COURSE_CODE, PRESENTATION_LABEL, STUDENT_ID),
                CONSTRAINT FK_FACT_PRESENTATION
                    FOREIGN KEY (COURSE_CODE, PRESENTATION_LABEL)
                    REFERENCES DIM_PRESENTATIONS (COURSE_CODE, PRESENTATION_LABEL),
                CONSTRAINT CK_FACT_FINAL_RESULT CHECK (FINAL_RESULT IN ('Distinction','Pass','Fail','Withdrawn')),
                CONSTRAINT CK_FACT_SCORE_RANGE CHECK (AVERAGE_ASSESSMENT_SCORE_0_100 IS NULL OR AVERAGE_ASSESSMENT_SCORE_0_100 BETWEEN 0 AND 100),
                CONSTRAINT CK_FACT_VLE_NONNEG CHECK (VLE_TOTAL_CLICKS >= 0 AND VLE_ACTIVE_DAYS >= 0),
                CONSTRAINT CK_FACT_UNREG_AFTER_REG CHECK (
                    UNREGISTRATION_DAY_FROM_START IS NULL
                    OR REGISTRATION_DAY_FROM_START IS NULL
                    OR UNREGISTRATION_DAY_FROM_START >= REGISTRATION_DAY_FROM_START
                )
            )
        ]';
    END IF;

    -- Supporting indexes for common filtering and aggregation.
    SELECT COUNT(*) INTO v_cnt FROM USER_INDEXES WHERE INDEX_NAME = 'IX_FACT_ENROL_RESULT';
    IF v_cnt = 0 THEN
        EXECUTE IMMEDIATE 'CREATE INDEX IX_FACT_ENROL_RESULT ON FACT_STUDENT_ENROLMENTS (FINAL_RESULT)';
    END IF;

    SELECT COUNT(*) INTO v_cnt FROM USER_INDEXES WHERE INDEX_NAME = 'IX_FACT_ENROL_STUDENT';
    IF v_cnt = 0 THEN
        EXECUTE IMMEDIATE 'CREATE INDEX IX_FACT_ENROL_STUDENT ON FACT_STUDENT_ENROLMENTS (STUDENT_ID)';
    END IF;

    SELECT COUNT(*) INTO v_cnt FROM USER_INDEXES WHERE INDEX_NAME = 'IX_FACT_ENROL_ATTEMPT';
    IF v_cnt = 0 THEN
        EXECUTE IMMEDIATE 'CREATE INDEX IX_FACT_ENROL_ATTEMPT ON FACT_STUDENT_ENROLMENTS (PREVIOUS_ATTEMPTS, ATTEMPT_GROUP)';
    END IF;
END;
/

PROMPT Oracle OULAD staging, dimension and fact tables verified/created safely.
