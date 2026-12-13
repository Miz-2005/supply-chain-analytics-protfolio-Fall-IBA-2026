# KPI catalogue

> Illustrative model built from public information and synthetic data. Not company internal data.

The dashboard filters apply to the first seven KPIs and to route exceptions, except that freight per tonne sold has only a year filter (HTML) or no filter (Excel). Plan KPIs use the plan and scenario filters.

| KPI | Formula | Level | Left out | Double-counting or misuse risk |
|---|---|---|---|---|
| On-time delivery | sum(on_time) / closed consignments | consignment | Open rows | Counts plant-to-DC legs as well unless filtered |
| OTIF | sum(on_time x in_full) / closed consignments | consignment | Open rows | Same as above |
| Freight per tonne moved | freight_pkr / quantity_t | leg | None | Not the same as cost per tonne sold: DC volume counts once per leg |
| Freight per tonne sold | All freight / final-leg tonnes | month | None | The bottom line must use final_delivery_flag = 1 |
| Freight per tonne-km | freight_pkr / sum(quantity_t x road_km) | leg | None | Add up tonne-km row by row; do not multiply totals |
| Fleet load factor | quantity_t / (trucks x truck capacity) | consignment | None | Do not average the row percentages |
| Service breach (HTML) | Zone-months with OTIF under 70% and at least 10 closed consignments | zone-month | Open rows, plant-to-DC legs | The Excel page counts zones under 80% instead |
| Route exception | Late share over 15% with at least 30 closed consignments | lane | Open rows | HTML combines modes on a route; all history is by road |
| Service coverage | Final-leg tonnes with planned lead time inside the zone's window / final-leg tonnes | plan | Plant-to-DC legs | Planned figure, different from actual on-time delivery |
| Fill rate | Served tonnes / unconstrained demand | plan | None | Served tonnes are final legs only |
| Plant utilisation | Plant shipments / plant capacity (after any outage) | plant-year | Imports | Count tonnes when they leave the plant, not at DCs |
| DC utilisation | DC outbound tonnes / throughput capacity | DC-year | Direct flows | Do not add inbound to outbound |
| Total landed cost | Production + freight + handling + DC fixed + opening and closing + DC holding + in-transit holding | plan-year | Penalty for unmet demand, damage | Charge production once, at the source |
| Distribution cost (cost to serve) | Total landed cost - production | plan-year | As above | Divide by final-leg tonnes |
| Annual saving | As-is total - plan total, same demand and scenario | plan-scenario | Penalty for unmet demand | Compare only when both plans serve the same tonnes |
| Regret | Plan objective - best objective in the same case | footprint-case | None | Includes the unmet-demand penalty, so it is not a cash cost |
