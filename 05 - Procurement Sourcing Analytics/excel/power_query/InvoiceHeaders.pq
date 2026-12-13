// Query name: InvoiceHeaders   (needs the text parameter DataFolder, ending with a slash)
let
    Source = Csv.Document(File.Contents(DataFolder & "invoice_headers.csv"), [Delimiter=",", Columns=14, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{"invoice_id", type text}, {"supplier_id", type text}, {"supplier_invoice_no", type text}, {"site_id", type text}, {"invoice_date", type date}, {"received_on", type date}, {"currency", type text}, {"fx_rate_at_invoice", type number}, {"net_fc", type number}, {"tax_fc", type number}, {"gross_fc", type number}, {"payment_terms_days", type number}, {"due_date", type date}, {"payment_instrument", type text}}, "en-US")
in
    Typed
