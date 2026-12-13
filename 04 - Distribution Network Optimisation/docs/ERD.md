# Entity Relationship Diagram — Milestone 3

> Illustrative model built from public information and synthetic data. Not company internal data.

```mermaid
erDiagram
  NODES ||--o{ LANES_AND_DISTANCES : origin_destination
  LANES_AND_DISTANCES ||--|| FREIGHT_RATES : lane_id
  LANES_AND_DISTANCES ||--o{ SHIPMENTS : lane_id
  NODES ||--o{ DEMAND_MONTHLY : zone_id
  NODES ||--o{ ZONE_DISTRICT_MAP : zone_id
  NODES ||--o| SUPPLY : plant_id
  NODES ||--o| DC_COSTS : dc_id
  NODES ||--o| INVENTORY_PARAMS : location_id
  NODES ||--o{ DC_STOCK_MONTHLY : dc_id
  SCENARIOS ||--o{ DASHBOARD_FACT : scenario_id
```

## Join rules
- `lane_id` is the stable key between lane master, freight rates and shipments.
- `node_id` supplies origin/destination master attributes.
- `zone_id + month + product` is the demand grain. Aggregate final-delivery shipments to that grain before joining to demand.
- `dc_id` links DC economics/inventory parameters to network nodes.
- Use `final_delivery_flag = 1` when reconciling customer tonnes so two-leg DC flows are not double-counted.
