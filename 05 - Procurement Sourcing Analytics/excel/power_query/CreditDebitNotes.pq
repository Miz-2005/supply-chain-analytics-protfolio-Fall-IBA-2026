// Query name: CreditDebitNotes   (needs the text parameter DataFolder, ending with a slash)
let
    Source = Csv.Document(File.Contents(DataFolder & "credit_debit_notes.csv"), [Delimiter=",", Columns=10, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{"note_id", type text}, {"note_type", type text}, {"invoice_id", type text}, {"invoice_line_id", type text}, {"po_line_id", type text}, {"supplier_id", type text}, {"reason", type text}, {"amount_fc", type number}, {"currency", type text}, {"issued_on", type date}}, "en-US")
in
    Typed
