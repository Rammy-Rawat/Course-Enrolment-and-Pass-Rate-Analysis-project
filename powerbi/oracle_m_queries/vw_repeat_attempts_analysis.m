// Power Query M: Oracle view source for vw_repeat_attempts_analysis.
// Replace the placeholder with your Oracle EZConnect address.
let
    OracleServer = "YOUR_HOST:1521/YOUR_SERVICE_NAME",
    Source = Oracle.Database(
        OracleServer,
        [Query = "SELECT * FROM VW_REPEAT_ATTEMPTS_ANALYSIS"]
    ),
    LowercaseColumns = Table.TransformColumnNames(Source, each Text.Lower(_))
in
    LowercaseColumns
