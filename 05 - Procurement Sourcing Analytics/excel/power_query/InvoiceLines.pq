// Query name: InvoiceLines   (needs the text parameter DataFolder, ending with a slash)
let
    Source = Csv.Document(File.Contents(DataFolder & "invoice_lines.csv"), [Delimiter=",", Columns=14, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{"invoice_line_id", type text}, {"invoice_id", type text}, {"po_line_id", type text}, {"grn_line_id", type text}, {"material_id", type text}, {"billed_qty", type number}, {"billed_unit_price_fc", type number}, {"po_unit_price_fc", type number}, {"agreed_discount_pct", type number}, {"realised_discount_pct", type number}, {"line_net_fc", type number}, {"tax_rate", type number}, {"tax_fc", type number}, {"line_gross_fc", type number}}, "en-US")
in
    Typed
