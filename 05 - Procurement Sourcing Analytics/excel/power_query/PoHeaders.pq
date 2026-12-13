// Query name: PoHeaders   (needs the text parameter DataFolder, ending with a slash)
let
    Source = Csv.Document(File.Contents(DataFolder & "po_headers.csv"), [Delimiter=",", Columns=16, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{"po_id", type text}, {"supplier_id", type text}, {"site_id", type text}, {"buyer_id", type text}, {"po_type", type text}, {"sourcing_method", type text}, {"created_on", type date}, {"approved_on", type date}, {"issued_on", type date}, {"currency", type text}, {"fx_rate_at_po", type number}, {"payment_terms_days", type number}, {"incoterm", type text}, {"approval_levels", type number}, {"header_value_fc", type number}, {"header_value_pkr", type number}}, "en-US")
in
    Typed
