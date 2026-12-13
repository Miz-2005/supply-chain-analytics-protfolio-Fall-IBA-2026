// Query name: FactShipments   Grain: one consignment on one leg. Every join is many-to-one, so rows stay at 18,665.
let
    L = Table.NestedJoin(Shipments, {"lane_id"}, Lanes, {"lane_id"}, "lane", JoinKind.LeftOuter),
    L2 = Table.ExpandTableColumn(L, "lane", {"lead_time_days", "in_service_window", "feasible_lane"}),
    R = Table.NestedJoin(L2, {"lane_id"}, FreightRates, {"lane_id"}, "rate", JoinKind.LeftOuter),
    R2 = Table.ExpandTableColumn(R, "rate", {"effective_pkr_per_t", "minimum_charge_pkr_per_t"}),
    P = Table.NestedJoin(R2, {"origin_id"}, Supply, {"plant_id"}, "plant", JoinKind.LeftOuter),
    P2 = Table.ExpandTableColumn(P, "plant", {"variable_cost_pkr_t"}),
    D = Table.NestedJoin(P2, {"origin_id"}, DCCosts, {"dc_id"}, "dc", JoinKind.LeftOuter),
    D2 = Table.ExpandTableColumn(D, "dc", {"handling_pkr_t"}),
    N = Table.NestedJoin(D2, {"destination_id"}, Nodes, {"node_id"}, "dest", JoinKind.LeftOuter),
    N2 = Table.ExpandTableColumn(N, "dest", {"node_name", "province"}, {"destination_name", "destination_province"}),
    Km = Table.AddColumn(N2, "tonne_km", each [quantity_t] * [road_km], type number)
    // Do not merge DCCosts[fixed_monthly_pkr] here: a monthly cost would repeat on every row.
in
    Km
