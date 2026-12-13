// Query name: PaymentAllocations   (needs the text parameter DataFolder, ending with a slash)
let
    Source = Csv.Document(File.Contents(DataFolder & "payment_allocations.csv"), [Delimiter=",", Columns=7, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{"allocation_id", type text}, {"payment_id", type text}, {"invoice_id", type text}, {"amount_fc", type number}, {"currency", type text}, {"fx_rate_at_payment", type number}, {"amount_pkr", type number}}, "en-US")
in
    Typed
