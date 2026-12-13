// Query name: PoLineCheck   Grain: one PO line. Receipts and invoices are totalled per PO line BEFORE the join (one-to-many).
let
    Rcv = Table.Group(GrnLines, {"po_line_id"}, {{"received_qty", each List.Sum([received_qty]), type number}, {"accepted_qty", each List.Sum([accepted_qty]), type number}}),
    Inv = Table.Group(InvoiceLines, {"po_line_id"}, {{"billed_qty", each List.Sum([billed_qty]), type number}, {"invoice_net_fc", each List.Sum([line_net_fc]), type number}}),
    J1 = Table.NestedJoin(PoLines, {"po_line_id"}, Rcv, {"po_line_id"}, "r", JoinKind.LeftOuter),
    X1 = Table.ExpandTableColumn(J1, "r", {"received_qty", "accepted_qty"}),
    J2 = Table.NestedJoin(X1, {"po_line_id"}, Inv, {"po_line_id"}, "i", JoinKind.LeftOuter),
    X2 = Table.ExpandTableColumn(J2, "i", {"billed_qty", "invoice_net_fc"}),
    S = Table.NestedJoin(X2, {"supplier_id"}, SupplierMaster, {"supplier_id"}, "s", JoinKind.LeftOuter),
    X3 = Table.ExpandTableColumn(S, "s", {"supplier_name", "local_flag"}),
    M = Table.NestedJoin(X3, {"material_id"}, MaterialsMachines, {"material_id"}, "m", JoinKind.LeftOuter),
    X4 = Table.ExpandTableColumn(M, "m", {"category", "criticality"})
in
    X4
