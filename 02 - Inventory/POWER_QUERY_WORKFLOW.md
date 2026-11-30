# Power Query and Data Model Evidence

## Purpose
This note documents the intended Excel / Power Query workflow for the final relational dataset. The final workbook also contains a visible `Power Query & Data Model` sheet with the same audit logic.

## Import workflow
1. Excel → Data → Get Data → From Text/CSV (or From Folder).
2. Import the required fact and reference CSVs from `02_Data/`, `02_Data/reference/`, and the analytical outputs from `06_Analytics/` where needed for dashboard consumption.
3. Set data types explicitly: dates as Date, IDs as Text, quantities as Decimal/Whole Number as appropriate, rates as Decimal, currency as Decimal, flags as Boolean/Text.
4. Preserve deliberate nulls (for example open orders without actual receipt dates and utility quantities intentionally left undefined).
5. Do not remove records simply because an analytical field is blank when the model design allows it.

## Relationship design
Use stable keys and one-to-many relationships. Keep fact tables at their native grains rather than flattening everything into one joined table.

Typical relationships include:
- `sites_and_locations.location_id` → demand/inventory/order location keys;
- material / SKU master IDs → inventory, policy, supplier and replenishment tables;
- supplier IDs → replenishment orders and lead-time reference tables;
- approved BOM component IDs → BOM-driven consumption and material reference tables;
- event IDs → event-driven MRO demand / issues / exceptions where applicable.

## Double-counting controls
- Do not add central production to receipts a second time when production is already represented as a receipt movement.
- Regional `on_order` and transit represent the same physical transfer stock; do not sum them as separate physical inventory.
- Do not join one-row-per-order data directly to multiple order-movement rows and then sum order value without deduplicating the order grain.
- Do not join product/BOM component rows directly to demand and then aggregate finished demand without controlling the one-to-many multiplication.
- Natural-gas/process memo streams are not added again to the finished-product manufactured cost when already embedded in the assumed bulk-urea cost.

## Reconciliation controls
Key Excel outputs should reconcile to Python for at least:
- 2026 fill rate;
- inventory turns / days of supply;
- one full safety-stock / ROP example;
- scenario deltas;
- controlled policy comparison.

The independent verification file in `08_Final_Audit_Management/INDEPENDENT_VERIFICATION.csv` records the final checked calculations.
