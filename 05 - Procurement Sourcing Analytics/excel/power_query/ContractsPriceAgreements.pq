// Query name: ContractsPriceAgreements   (needs the text parameter DataFolder, ending with a slash)
let
    Source = Csv.Document(File.Contents(DataFolder & "contracts_price_agreements.csv"), [Delimiter=",", Columns=19, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{"contract_id", type text}, {"supplier_id", type text}, {"material_id", type text}, {"contract_type", type text}, {"award_id", type text}, {"valid_from", type text}, {"valid_to", type text}, {"currency", type text}, {"agreed_unit_price_fc", type number}, {"agreed_share", type number}, {"committed_annual_qty", type number}, {"uom", type text}, {"volume_discount_threshold_qty", type number}, {"volume_discount_pct", type number}, {"payment_terms_days", type number}, {"incoterm", type text}, {"lead_time_days", type number}, {"status", type text}, {"sites", type text}}, "en-US")
in
    Typed
