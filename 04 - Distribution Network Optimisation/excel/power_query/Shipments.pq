// Query name: Shipments   (needs the text parameter DataFolder, ending with a slash)
let
    Source = Csv.Document(File.Contents(DataFolder & "shipments.csv"), [Delimiter=",", Columns=26, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{"shipment_id", type text}, {"order_id", type text}, {"lane_id", type text}, {"origin_id", type text}, {"destination_id", type text}, {"leg_type", type text}, {"mode", type text}, {"month", type text}, {"dispatch_date", type date}, {"promised_date", type date}, {"delivered_date", type date}, {"status", type text}, {"ordered_t", type number}, {"quantity_t", type number}, {"bags", type number}, {"trucks", type number}, {"truck_capacity_t", type number}, {"road_km", type number}, {"fuel_index", type number}, {"freight_pkr", type number}, {"damaged_bags", type number}, {"on_time", type number}, {"in_full", type number}, {"otif", type number}, {"final_delivery_flag", type number}, {"provenance", type text}}, "en-US")
in
    Typed
