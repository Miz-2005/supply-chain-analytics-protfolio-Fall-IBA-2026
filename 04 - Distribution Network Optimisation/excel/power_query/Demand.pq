// Query name: Demand   (needs the text parameter DataFolder, ending with a slash)
let
    Source = Csv.Document(File.Contents(DataFolder & "demand_monthly.csv"), [Delimiter=",", Columns=8, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{"month", type text}, {"product", type text}, {"zone_id", type text}, {"unconstrained_demand_t", type number}, {"fulfilled_demand_t", type number}, {"seasonality_index", type number}, {"event_flag", type text}, {"provenance", type text}}, "en-US")
in
    Typed
