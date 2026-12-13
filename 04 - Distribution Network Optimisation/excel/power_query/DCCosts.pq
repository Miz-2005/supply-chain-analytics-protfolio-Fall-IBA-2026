// Query name: DCCosts   (needs the text parameter DataFolder, ending with a slash)
let
    Source = Csv.Document(File.Contents(DataFolder & "dc_costs.csv"), [Delimiter=",", Columns=11, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{"dc_id", type text}, {"dc_name", type text}, {"fixed_monthly_pkr", type number}, {"handling_pkr_t", type number}, {"storage_capacity_t", type number}, {"throughput_capacity_t_yr", type number}, {"annualised_opening_cost_pkr", type number}, {"as_is_open", type number}, {"opening_decision", type text}, {"holding_pkr_per_t_throughput", type number}, {"provenance", type text}}, "en-US")
in
    Typed
