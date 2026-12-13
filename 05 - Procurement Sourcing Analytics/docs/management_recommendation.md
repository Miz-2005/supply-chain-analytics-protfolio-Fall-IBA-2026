# Rebalance critical supply, and pay for it by cutting emergency and off-contract buying

**To:** CEO, COO and Procurement Manager, Engro Fertilizers (PSX: EFERT) (classroom case)
**Course:** MGT-353 Portfolio Milestone 4 | **Repository:** https://github.com/Miz-2005/supply-chain-analytics-protfolio-Fall-IBA-2026

> **Illustrative model built from public information and synthetic data. Not company internal data.**

## Decision

**1. Rebalance four critical inputs at the next contract round.**

- **Bags:** cut the high-risk Chinese exporter from 53% to 40%, and raise the Karachi maker to 60%.
- **prill conditioner:** add a second local supplier at 20%, which also fixes the Daharki Base Plant planning unit shortages.
- **MDEA:** dual-source it; today a single high-risk supplier holds 100%.
- **Ammonia catalyst:** split it 60/40 between two makers.

In expectation this costs **about PKR 47m a year more**. It cuts the worst-case regret across the six scenarios from **PKR 252m to PKR 166m**.

**2. Pay for it by cutting avoidable premiums**, worth PKR 221m a year:

- Hold consignment stock of A-critical imported spares. Emergency buying cost a PKR 157m premium a year, on 8.8% of PO lines.
- Enforce contract call-offs. Off-contract buying cost PKR 57m a year.
- Block invoices that fail three-way match until a credit note arrives. Unrecovered errors cost PKR 7m a year.

**The package pays if at least 21% of these premiums is recovered.**

## Evidence (synthetic 2024-25 data)

| Measure | Value |
|---|---|
| Addressable spend | PKR 40.97bn over two years (gas and utilities are regulated) |
| Supplier OTIF | 83.3% |
| Contract compliance | 93.8% |
| Realised savings | PKR 2.16bn |
| Overdue payables | PKR 0.59bn of 10.69bn open |
| prill conditioner shortages | 5 site-months, mostly Daharki Base Plant planning unit |
| Chinese bag exporter | 27.8% OTIF, largest bag share in 2025 |

## Scenarios (annual cost of the four inputs, PKR m)

| Scenario | As-is | Recommended | As-is regret | Recommended regret |
|---|---|---|---|---|
| S0: Base case | 8,567 | 8,616 | 59 | 108 |
| S1: Supplier failure (largest current supplier out for 3 months) | 8,695 | 8,715 | 62 | 83 |
| S2: FX +15% | 9,153 | 9,067 | 252 | 166 |
| S3: Material cost +12% | 9,595 | 9,650 | 66 | 121 |
| S4: Defect rate doubles | 8,586 | 8,651 | 58 | 122 |
| S5: Promised lead time +25% | 8,689 | 8,725 | 50 | 86 |

The lowest-cost split saves money in the base case, but it raises dependence on the riskiest supplier, and its regret reaches PKR 300m under FX +15%. No scenario stops production. A supplier failure costs a premium, not lost urea.

## What would change this decision

- If the rupee weakens by about 6% or more, the rebalancing pays for itself without any premium recovery.
- If local supplier prices rise, the rebalancing alone never pays, so the case rests on cutting premiums.
- If less than 21% of the premiums can be recovered, the package costs more than it saves. Rebalance only the inputs with a single high-risk supplier (MDEA).

## Next steps

| Owner | Action | Target |
|---|---|---|
| Procurement Manager | Retender bags and prill conditioner with the new shares; 90-day plans for suppliers under 75% OTIF | Contracts signed by Q1 |
| COO | Consignment stock for A-critical imported spares; 20 days of prill conditioner at Daharki Base Plant planning unit | Emergency share halved within 12 months |
| CEO | Approve the package; track recovered premiums each quarter | Recovery of at least 21% of premiums |

**Real data needed:** ERP purchase history, contracts and discounts, quality and delivery records, supplier capacity, the approved engineering BOM and maintenance downtime. The full report covers sources, assumptions, tests and AI use.
