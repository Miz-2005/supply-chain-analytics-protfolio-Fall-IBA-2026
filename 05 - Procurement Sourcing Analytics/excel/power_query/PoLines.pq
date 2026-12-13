// Query name: PoLines   (needs the text parameter DataFolder, ending with a slash)
let
    Source = Csv.Document(File.Contents(DataFolder & "po_lines.csv"), [Delimiter=",", Columns=29, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{"po_line_id", type text}, {"po_id", type text}, {"po_line_no", type number}, {"pr_line_id", type text}, {"material_id", type text}, {"bom_id", type text}, {"bom_version", type text}, {"equipment_id", type text}, {"site_id", type text}, {"supplier_id", type text}, {"sourcing_method", type text}, {"contract_id", type text}, {"award_id", type text}, {"ordered_qty", type number}, {"uom", type text}, {"currency", type text}, {"unit_price_fc", type number}, {"contract_price_fc", type number}, {"fx_rate_at_po", type number}, {"unit_price_landed_pkr", type number}, {"standard_price_pkr", type number}, {"pr_estimated_price_pkr", type number}, {"line_value_fc", type number}, {"line_value_pkr", type number}, {"promised_lead_time_days", type number}, {"required_by", type date}, {"promised_date", type date}, {"priority", type text}, {"line_status", type text}}, "en-US")
in
    Typed
