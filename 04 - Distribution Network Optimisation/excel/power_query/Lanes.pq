// Query name: Lanes   (needs the text parameter DataFolder, ending with a slash)
let
    Source = Csv.Document(File.Contents(DataFolder & "lanes_and_distances.csv"), [Delimiter=",", Columns=12, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{"lane_id", type text}, {"origin_id", type text}, {"destination_id", type text}, {"leg_type", type text}, {"mode", type text}, {"rate_key", type text}, {"road_km", type number}, {"distance_method", type text}, {"feasible_lane", type number}, {"lead_time_days", type number}, {"in_service_window", type number}, {"annual_lane_cap_t", type number}}, "en-US")
in
    Typed
