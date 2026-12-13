// Query name: MaterialsMachines   (needs the text parameter DataFolder, ending with a slash)
let
    Source = Csv.Document(File.Contents(DataFolder & "materials_machines.csv"), [Delimiter=",", Columns=17, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{"material_id", type text}, {"material_name", type text}, {"category", type text}, {"material_type", type text}, {"uom", type text}, {"std_unit_price", type number}, {"currency", type text}, {"std_unit_price_pkr", type number}, {"import_flag", type number}, {"std_lead_time_days", type number}, {"moq", type number}, {"criticality", type text}, {"sourcing_type", type text}, {"equipment_class", type text}, {"in_bom", type number}, {"provenance", type text}, {"equipment_class_name", type text}}, "en-US")
in
    Typed
