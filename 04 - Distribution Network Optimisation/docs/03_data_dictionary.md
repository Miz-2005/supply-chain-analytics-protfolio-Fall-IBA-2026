# Data Dictionary — EFERT / Engro Urea 50 kg

> Illustrative model built from public information and synthetic data. Not company internal data.

## Grain and relationship rules

- Customer demand grain: `month × product × zone_id`.
- Shipment grain: one synthetic consignment on one network leg.
- Lane grain: `origin_id × destination_id × mode`.
- For delivered tonnes, filter `final_delivery_flag = 1` before aggregation; otherwise two-leg DC movements double-count volume.
- The approved Milestone 2 BOM is carried forward; distribution transactions concern finished goods.

## `nodes.csv`

One row is one network node (plant/import point/DC/demand zone). **21 rows.**

| Column | Type | Unit | Blanks |
|---|---|---:|---:|
| `node_id` | text | - | 0 |
| `node_name` | text | - | 0 |
| `node_type` | text | - | 0 |
| `province` | text | - | 0 |
| `latitude` | number | degrees | 0 |
| `longitude` | number | degrees | 0 |
| `annual_capacity_t` | number | t | 13 |
| `status` | text | - | 0 |
| `location_confidence` | text | - | 0 |
| `provenance` | text | - | 0 |

## `zone_district_map.csv`

One row maps one public-context district/region record to a model demand zone. **64 rows.**

| Column | Type | Unit | Blanks |
|---|---|---:|---:|
| `district` | text | - | 0 |
| `zone_id` | text | - | 0 |
| `province` | text | - | 0 |
| `industry_urea_offtake_t_fy2025` | integer | - | 0 |
| `provenance` | text | - | 0 |

## `demand_monthly.csv`

One row is one product × zone × month demand observation. **312 rows.**

| Column | Type | Unit | Blanks |
|---|---|---:|---:|
| `month` | text | - | 0 |
| `product` | text | - | 0 |
| `zone_id` | text | - | 0 |
| `unconstrained_demand_t` | number | t | 0 |
| `fulfilled_demand_t` | number | t | 0 |
| `seasonality_index` | number | - | 0 |
| `event_flag` | text | - | 0 |
| `provenance` | text | - | 0 |

## `supply.csv`

One row is one physical/contingency supply source. **2 rows.**

| Column | Type | Unit | Blanks |
|---|---|---:|---:|
| `plant_id` | text | - | 0 |
| `plant_name` | text | - | 0 |
| `product` | text | - | 0 |
| `nameplate_t_yr` | number | t/year | 1 |
| `production_capacity_t_yr` | integer | t/year | 0 |
| `dispatch_capacity_t_month` | integer | t/month | 0 |
| `variable_cost_pkr_t` | number | PKR/t | 0 |
| `gas_mmbtu_per_t` | number | t | 1 |
| `min_commitment_t_yr` | integer | t/year | 0 |
| `provenance` | text | - | 0 |

## `lanes_and_distances.csv`

One row is one feasible origin × destination × mode lane. **120 rows.**

| Column | Type | Unit | Blanks |
|---|---|---:|---:|
| `lane_id` | text | - | 0 |
| `origin_id` | text | - | 0 |
| `destination_id` | text | - | 0 |
| `leg_type` | text | - | 0 |
| `mode` | text | - | 0 |
| `rate_key` | text | - | 0 |
| `road_km` | number | km | 0 |
| `distance_method` | text | - | 0 |
| `feasible_lane` | integer | - | 0 |
| `lead_time_days` | number | days | 0 |
| `in_service_window` | number | - | 16 |
| `annual_lane_cap_t` | number | t | 116 |

## `freight_rates.csv`

One row is one lane rate card; 1:1 with lane_id. **120 rows.**

| Column | Type | Unit | Blanks |
|---|---|---:|---:|
| `lane_id` | text | - | 0 |
| `currency` | text | - | 0 |
| `fixed_pkr_per_t` | integer | PKR/t | 0 |
| `pkr_per_t_km` | number | km | 0 |
| `fuel_share_of_km_rate` | number | ratio | 0 |
| `base_fuel_index` | number | - | 0 |
| `effective_pkr_per_t` | number | PKR/t | 0 |
| `truck_or_consist_capacity_t` | number | t | 0 |
| `minimum_charge_pkr_per_t` | integer | PKR/t | 0 |
| `discount_threshold_t_yr` | number | t/year | 108 |
| `discount_rate` | number | ratio | 0 |
| `provenance` | text | - | 0 |

## `dc_costs.csv`

One row is one illustrative DC option. **6 rows.**

| Column | Type | Unit | Blanks |
|---|---|---:|---:|
| `dc_id` | text | - | 0 |
| `dc_name` | text | - | 0 |
| `fixed_monthly_pkr` | integer | PKR | 0 |
| `handling_pkr_t` | integer | PKR/t | 0 |
| `storage_capacity_t` | integer | t | 0 |
| `throughput_capacity_t_yr` | integer | t/year | 0 |
| `annualised_opening_cost_pkr` | integer | PKR | 0 |
| `as_is_open` | integer | - | 0 |
| `opening_decision` | text | - | 0 |
| `holding_pkr_per_t_throughput` | number | - | 0 |
| `provenance` | text | - | 0 |

## `shipments.csv`

One row is one synthetic shipment/order-lane leg. **18,665 rows.**

| Column | Type | Unit | Blanks |
|---|---|---:|---:|
| `shipment_id` | text | - | 0 |
| `order_id` | text | - | 0 |
| `lane_id` | text | - | 0 |
| `origin_id` | text | - | 0 |
| `destination_id` | text | - | 0 |
| `leg_type` | text | - | 0 |
| `mode` | text | - | 0 |
| `month` | text | - | 0 |
| `dispatch_date` | text | date | 0 |
| `promised_date` | text | date | 0 |
| `delivered_date` | text | date | 89 |
| `status` | text | - | 0 |
| `ordered_t` | number | t | 0 |
| `quantity_t` | number | t | 0 |
| `bags` | integer | bags | 0 |
| `trucks` | integer | trips | 0 |
| `truck_capacity_t` | number | t | 0 |
| `road_km` | number | km | 0 |
| `fuel_index` | number | - | 0 |
| `freight_pkr` | integer | PKR | 0 |
| `damaged_bags` | number | bags | 89 |
| `on_time` | number | ratio | 89 |
| `in_full` | number | ratio | 89 |
| `otif` | number | ratio | 89 |
| `final_delivery_flag` | integer | - | 0 |
| `provenance` | text | - | 0 |

## `inventory_params.csv`

One row is one product × DC inventory policy carried forward from Milestone 2 assumptions. **6 rows.**

| Column | Type | Unit | Blanks |
|---|---|---:|---:|
| `sku` | text | - | 0 |
| `location_id` | text | - | 0 |
| `reference_zones` | text | - | 0 |
| `service_level` | number | ratio | 0 |
| `z_value` | number | - | 0 |
| `mean_daily_t` | number | t | 0 |
| `sd_daily_t` | number | t | 0 |
| `lead_time_days` | number | days | 0 |
| `review_days` | integer | days | 0 |
| `safety_stock_t` | number | t | 0 |
| `rop_t` | number | t | 0 |
| `cycle_days` | integer | days | 0 |
| `safety_days` | number | days | 0 |
| `annual_holding_rate` | number | ratio | 0 |
| `unit_value_pkr_t` | number | PKR/t | 0 |
| `holding_pkr_per_t_throughput` | number | - | 0 |
| `source` | text | - | 0 |
| `provenance` | text | - | 0 |

## `constraints.csv`

One row is one model constraint or policy bound. **26 rows.**

| Column | Type | Unit | Blanks |
|---|---|---:|---:|
| `constraint_id` | text | - | 0 |
| `scope` | text | - | 0 |
| `type` | text | - | 0 |
| `value` | number | - | 0 |
| `unit` | text | - | 0 |
| `hard_or_soft` | text | - | 0 |
| `provenance` | text | - | 0 |

## `scenarios.csv`

One row is one scenario definition. **6 rows.**

| Column | Type | Unit | Blanks |
|---|---|---:|---:|
| `scenario_id` | text | - | 0 |
| `scenario` | text | - | 0 |
| `fuel_index` | number | - | 0 |
| `demand_multiplier` | number | - | 0 |
| `outage_plant` | text | - | 5 |
| `annual_capacity_loss_share` | number | ratio | 0 |
| `closed_dc` | text | - | 5 |
| `freight_discount_active` | integer | - | 0 |
| `provenance` | text | - | 0 |

## `dc_stock_monthly.csv`

One row is one DC × month synthetic stock record. **96 rows.**

| Column | Type | Unit | Blanks |
|---|---|---:|---:|
| `month` | text | - | 0 |
| `dc_id` | text | - | 0 |
| `opening_t` | number | t | 0 |
| `inbound_t` | number | t | 0 |
| `inbound_damage_t` | number | t | 0 |
| `outbound_t` | number | t | 0 |
| `closing_t` | number | t | 0 |
| `storage_capacity_t` | integer | t | 0 |
| `provenance` | text | - | 0 |

## `bom_v1_0.csv`

One row is one approved product BOM component/requirement carried forward from Milestone 2. **3 rows.**

| Column | Type | Unit | Blanks |
|---|---|---:|---:|
| `line` | integer | - | 0 |
| `component` | text | - | 0 |
| `description` | text | - | 0 |
| `uom` | text | - | 0 |
| `qty_per_tonne` | number | - | 0 |
| `unit_cost_pkr` | number | PKR | 0 |
| `note` | text | - | 0 |
| `bom_version` | text | - | 0 |
| `parent` | text | - | 0 |
| `parent_uom` | text | - | 0 |
| `cost_pkr_per_t` | number | PKR/t | 0 |
| `provenance` | text | - | 0 |

## `dashboard_fact.csv`

One row is one scenario × plan result used for dashboard comparison. **24 rows.**

| Column | Type | Unit | Blanks |
|---|---|---:|---:|
| `scenario_id` | text | - | 0 |
| `scenario` | text | - | 0 |
| `plan` | text | - | 0 |
| `open_dcs` | text | - | 0 |
| `served_t` | number | t | 0 |
| `unmet_t` | number | t | 0 |
| `import_t` | number | t | 0 |
| `total_cost_pkr` | number | PKR | 0 |
| `distribution_cost_pkr` | number | PKR | 0 |
| `cost_per_t` | number | t | 0 |
| `distribution_cost_per_t` | number | t | 0 |
| `in_window_share` | number | ratio | 0 |
| `fill_rate` | number | ratio | 0 |
| `tonne_km` | number | km | 0 |
| `freight_per_tkm` | number | - | 0 |
| `linehaul_trips` | number | - | 0 |
| `shuttle_trips` | number | - | 0 |
| `max_balance_error_t` | number | t | 0 |
| `production_pkr` | number | PKR | 0 |
| `freight_pkr` | number | PKR | 0 |
| `handling_pkr` | number | PKR | 0 |
| `dc_fixed_pkr` | number | PKR | 0 |
| `opening_closing_pkr` | number | PKR | 0 |
| `dc_holding_pkr` | number | PKR | 0 |
| `transit_holding_pkr` | number | PKR | 0 |
| `util_P1` | number | - | 0 |
| `thru_D1` | number | - | 0 |
| `thru_D2` | number | - | 0 |
| `thru_D3` | number | - | 0 |
| `thru_D4` | number | - | 0 |
| `thru_D5` | number | - | 0 |
| `thru_D6` | number | - | 0 |
| `status` | text | - | 6 |
| `objective` | number | - | 6 |
| `objective_gap_pkr` | number | PKR | 6 |

## `SAMPLE_SYNTHETIC_DATA.csv`

First 250 shipment rows, included only as a lightweight GitHub sample. **250 rows.**

| Column | Type | Unit | Blanks |
|---|---|---:|---:|
| `shipment_id` | text | - | 0 |
| `order_id` | text | - | 0 |
| `lane_id` | text | - | 0 |
| `origin_id` | text | - | 0 |
| `destination_id` | text | - | 0 |
| `leg_type` | text | - | 0 |
| `mode` | text | - | 0 |
| `month` | text | - | 0 |
| `dispatch_date` | text | date | 0 |
| `promised_date` | text | date | 0 |
| `delivered_date` | text | date | 0 |
| `status` | text | - | 0 |
| `ordered_t` | number | t | 0 |
| `quantity_t` | number | t | 0 |
| `bags` | integer | bags | 0 |
| `trucks` | integer | trips | 0 |
| `truck_capacity_t` | number | t | 0 |
| `road_km` | number | km | 0 |
| `fuel_index` | number | - | 0 |
| `freight_pkr` | integer | PKR | 0 |
| `damaged_bags` | number | bags | 0 |
| `on_time` | number | ratio | 0 |
| `in_full` | number | ratio | 0 |
| `otif` | number | ratio | 0 |
| `final_delivery_flag` | integer | - | 0 |
| `provenance` | text | - | 0 |
