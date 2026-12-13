// Query name: FreightRates   (needs the text parameter DataFolder, ending with a slash)
let
    Source = Csv.Document(File.Contents(DataFolder & "freight_rates.csv"), [Delimiter=",", Columns=12, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{"lane_id", type text}, {"currency", type text}, {"fixed_pkr_per_t", type number}, {"pkr_per_t_km", type number}, {"fuel_share_of_km_rate", type number}, {"base_fuel_index", type number}, {"effective_pkr_per_t", type number}, {"truck_or_consist_capacity_t", type number}, {"minimum_charge_pkr_per_t", type number}, {"discount_threshold_t_yr", type number}, {"discount_rate", type number}, {"provenance", type text}}, "en-US")
in
    Typed
