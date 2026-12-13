// Query name: PrLines   (needs the text parameter DataFolder, ending with a slash)
let
    Source = Csv.Document(File.Contents(DataFolder & "pr_lines.csv"), [Delimiter=",", Columns=17, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{"pr_line_id", type text}, {"pr_id", type text}, {"line_no", type number}, {"material_id", type text}, {"bom_id", type text}, {"bom_version", type text}, {"component_id", type text}, {"requested_qty", type number}, {"uom", type text}, {"estimated_unit_price_pkr", type number}, {"required_by", type date}, {"demand_source", type text}, {"priority", type text}, {"equipment_id", type text}, {"work_order_id", type text}, {"line_status", type text}, {"created_on", type date}}, "en-US")
in
    Typed
