// Power Query M: Oracle view source for vw_vle_engagement_analysis.
// Replace the placeholder with your Oracle EZConnect address.
let
    OracleServer = "YOUR_HOST:1521/YOUR_SERVICE_NAME",
    Source = Oracle.Database(
        OracleServer,
        [Query = "SELECT * FROM VW_VLE_ENGAGEMENT_ANALYSIS"]
    ),
    LowercaseColumns = Table.TransformColumnNames(Source, each Text.Lower(_))
in
    LowercaseColumns
