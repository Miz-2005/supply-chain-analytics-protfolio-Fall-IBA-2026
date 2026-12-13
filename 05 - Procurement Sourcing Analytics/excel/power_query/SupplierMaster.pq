// Query name: SupplierMaster   (needs the text parameter DataFolder, ending with a slash)
let
    Source = Csv.Document(File.Contents(DataFolder & "supplier_master.csv"), [Delimiter=",", Columns=15, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{"supplier_id", type text}, {"supplier_name", type text}, {"supplier_group", type text}, {"country", type text}, {"local_flag", type number}, {"currency", type text}, {"terms_days", type number}, {"price_index", type number}, {"base_defect_rate", type number}, {"target_on_time_prob", type number}, {"typical_delay_days", type number}, {"risk", type text}, {"annual_capacity", type number}, {"qualification_status", type text}, {"provenance", type text}}, "en-US")
in
    Typed
