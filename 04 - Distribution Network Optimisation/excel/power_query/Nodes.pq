// Query name: Nodes   (needs the text parameter DataFolder, ending with a slash)
let
    Source = Csv.Document(File.Contents(DataFolder & "nodes.csv"), [Delimiter=",", Columns=10, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{"node_id", type text}, {"node_name", type text}, {"node_type", type text}, {"province", type text}, {"latitude", type number}, {"longitude", type number}, {"annual_capacity_t", type number}, {"status", type text}, {"location_confidence", type text}, {"provenance", type text}}, "en-US")
in
    Typed
