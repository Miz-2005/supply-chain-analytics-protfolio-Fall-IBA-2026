# Methods

> Illustrative model built from public information and synthetic data. Not company internal data.

## How the data were generated

1. **Demand:** monthly plant production from Milestone 3 x approved BOM v1.0 plus separate procurement/MRO links sets the quantities of gas, bags, thread, prill conditioner and chemicals. Catalysts are bought before each plant's synthetic turnaround. Maintenance spares and services follow equipment links and a turnaround peak.
2. **Sourcing:** contract materials are bought on annual rate contracts awarded by RFQ (bags split 55/30/15, prill conditioner 70/30). Spares and services go to a competitive RFQ above PKR 0.5m, to a single OEM for imported A-critical spares, to a direct quote below the threshold, or to an emergency buy for breakdowns (12% of maintenance lines).
3. **Execution:** PO approvals depend on value. Deliveries can be partial or late, based on each supplier's reliability. Receipts are inspected, and rejections raise NCRs with full supplier timelines. Invoices sometimes overbill, overprice or miss a discount, and three-way match catches most of these. Credit notes are capped at the line value. Payments run weekly, and invoices blocked by an exception wait for its resolution.
4. **Snapshot:** 31 December 2025. Open orders, uninspected receipts, open NCRs and unpaid invoices are kept.

## Sourcing decision model

For bags, prill conditioner, MDEA and ammonia catalyst, the expected annual cost of supplier shares x is:

**cost = sum over suppliers of x(s) x D x [price + defect rate x 1.5 x price + late share x 0.15 x price + 18% x price x 1.645 x delay spread / 365 + failure chance x 3/12 x 35% x price]**

In the failure scenario, the largest current supplier stops for three months. Others cover the gap up to 120% of their capacity at a 10% premium, then spot buying covers up to 25% at a 35% premium. Anything left is a shortage costed at PKR 25,000 per tonne of urea.

- **Lowest-cost shares:** minimise cost in the base case, at most 60% per supplier, at least 15% if used, within capacity. Solved exactly over every split in 5% steps; a CBC/HiGHS MILP check agrees.
- **Recommended shares:** for the base case and the five scenarios (supplier failure, FX +15%, material cost +12%, defect rate doubles, lead time +25%), take the split with the **smallest worst-case regret**, where regret is the extra cost against the best split for that scenario.
- **Supplier inputs** (price, OTIF, defects, delay spread) are derived from the synthetic 2024-25 transactions. Prices come from contracts where one exists, otherwise from bids. **Catalyst figures rest on only three purchases.**

## Excel Solver

The `SOLVER_BAGS` sheet sets up the bag split as a continuous LP for Excel Solver.
