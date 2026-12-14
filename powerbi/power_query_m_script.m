// Oracle Power Query M source for VW_STUDENT_ENROLMENT_MASTER.
// Replace YOUR_HOST:1521/YOUR_SERVICE_NAME with the Oracle EZConnect address.
let
    OracleServer = "YOUR_HOST:1521/YOUR_SERVICE_NAME",
    Source = Oracle.Database(
        OracleServer,
        [Query = "SELECT * FROM VW_STUDENT_ENROLMENT_MASTER"]
    ),
    LowercaseColumns = Table.TransformColumnNames(Source, each Text.Lower(_)),
    TypedTable = Table.TransformColumnTypes(LowercaseColumns, {
        {"course_code", type text}, {"course_name", type text}, {"course_domain", type text},
        {"presentation_year", Int64.Type}, {"presentation_term", type text},
        {"presentation_label", type text}, {"presentation_sort_key", Int64.Type},
        {"assessments_defined", Int64.Type}, {"student_id", Int64.Type},
        {"previous_attempts", Int64.Type}, {"attempt_group", type text},
        {"is_repeat_attempt", Int64.Type}, {"registration_day_from_start", Int64.Type},
        {"unregistration_day_from_start", Int64.Type}, {"withdrawal_data_check", type text},
        {"is_withdrawal_consistent", Int64.Type}, {"final_result", type text},
        {"is_pass_overall", Int64.Type}, {"is_distinction", Int64.Type},
        {"is_pass_only", Int64.Type}, {"is_fail", Int64.Type}, {"is_withdrawn", Int64.Type},
        {"is_completed", Int64.Type}, {"assessment_submission_records", Int64.Type},
        {"assessment_scores_available", Int64.Type}, {"assessment_submissions_missing_score", Int64.Type},
        {"assessment_submission_gap", Int64.Type}, {"average_assessment_score_0_100", type number},
        {"has_assessment_score", Int64.Type}, {"has_missing_score_submission", Int64.Type},
        {"vle_total_clicks", Int64.Type}, {"vle_active_days", Int64.Type},
        {"vle_clicks_per_active_day", type number}, {"vle_engagement_tier", type text}
    }),
    AddCoursePresentation = Table.AddColumn(
        TypedTable, "course_presentation",
        each [course_code] & " (" & [presentation_label] & ")", type text
    ),
    AddVleTierSort = Table.AddColumn(
        AddCoursePresentation, "vle_tier_sort",
        each if [vle_engagement_tier] = "Zero Activity (0)" then 1
             else if [vle_engagement_tier] = "Low (1-300)" then 2
             else if [vle_engagement_tier] = "Moderate (301-1000)" then 3
             else if [vle_engagement_tier] = "High (1001-2500)" then 4
             else 5,
        Int64.Type
    )
in
    AddVleTierSort
