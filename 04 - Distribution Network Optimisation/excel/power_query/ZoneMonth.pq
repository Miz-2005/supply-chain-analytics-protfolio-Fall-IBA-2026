// Query name: ZoneMonth   Grain: one zone in one month (312 rows). Final legs are totalled BEFORE the demand join.
let
    Final = Table.SelectRows(Shipments, each [final_delivery_flag] = 1),
    Grouped = Table.Group(Final, {"month", "destination_id"}, {{"delivered_t", each List.Sum([quantity_t]), type number}, {"ordered_t", each List.Sum([ordered_t]), type number}}),
    J = Table.NestedJoin(Demand, {"month", "zone_id"}, Grouped, {"month", "destination_id"}, "s", JoinKind.LeftOuter),
    X = Table.ExpandTableColumn(J, "s", {"delivered_t", "ordered_t"}),
    W = Table.NestedJoin(X, {"zone_id"}, Table.SelectRows(Constraints, each [type] = "SERVICE_WINDOW_DAYS"), {"scope"}, "w", JoinKind.LeftOuter),
    W2 = Table.ExpandTableColumn(W, "w", {"value"}, {"service_window_days"}),
    Check = Table.AddColumn(W2, "difference_t", each Number.Round([delivered_t] - [fulfilled_demand_t], 2), type number)
in
    Check
