// Query name: NcrCases   (needs the text parameter DataFolder, ending with a slash)
let
    Source = Csv.Document(File.Contents(DataFolder & "ncr_cases.csv"), [Delimiter=",", Columns=18, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{"ncr_id", type text}, {"inspection_id", type text}, {"grn_line_id", type text}, {"po_line_id", type text}, {"supplier_id", type text}, {"material_id", type text}, {"severity", type text}, {"defect_narrative", type text}, {"affected_qty", type number}, {"raised_on", type date}, {"supplier_informed_on", type date}, {"supplier_acknowledged_on", type date}, {"supplier_response_on", type date}, {"supplier_response", type text}, {"corrective_action", type text}, {"resolved_on", type date}, {"status", type text}, {"disposition", type text}}, "en-US")
in
    Typed
