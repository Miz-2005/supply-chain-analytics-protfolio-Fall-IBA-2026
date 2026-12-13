// Query name: GrnLines   (needs the text parameter DataFolder, ending with a slash)
let
    Source = Csv.Document(File.Contents(DataFolder & "grn_lines.csv"), [Delimiter=",", Columns=11, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{"grn_line_id", type text}, {"grn_id", type text}, {"po_line_id", type text}, {"material_id", type text}, {"received_qty", type number}, {"accepted_qty", type number}, {"rejected_qty", type number}, {"pending_inspection_qty", type number}, {"uom", type text}, {"received_on", type date}, {"inspection_status", type text}}, "en-US")
in
    Typed
