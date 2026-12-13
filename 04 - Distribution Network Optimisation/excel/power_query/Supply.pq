// Query name: Supply   (needs the text parameter DataFolder, ending with a slash)
let
    Source = Csv.Document(File.Contents(DataFolder & "supply.csv"), [Delimiter=",", Columns=10, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{"plant_id", type text}, {"plant_name", type text}, {"product", type text}, {"nameplate_t_yr", type number}, {"production_capacity_t_yr", type number}, {"dispatch_capacity_t_month", type number}, {"variable_cost_pkr_t", type number}, {"gas_mmbtu_per_t", type number}, {"min_commitment_t_yr", type number}, {"provenance", type text}}, "en-US")
in
    Typed
