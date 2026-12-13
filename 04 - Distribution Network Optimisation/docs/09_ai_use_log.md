# AI use and correction log

| ID | AI-assisted step | Check/correction | Final treatment |
|---|---|---|---|
| A01 | Initial package supplied as FFC / Sona Urea | Violated cross-assignment requirement | Rebuilt for EFERT / Engro Urea 50 kg using approved Milestone 2 BOM |
| A02 | Initial package created a new BOM | Conflicted with approved earlier BOM | Removed and linked to BOM v1.0 from Milestone 2 |
| A03 | Public capacity/sales anchors | Rechecked against IFC and Engro/PSX sources | 2.275 Mt capacity; 2.033/2.314 Mt sales anchors |
| A04 | Location-allocation optimiser originally depended on PuLP/CBC | Package environment could not reproduce dependency | Replaced by exact 64-footprint enumeration + SciPy HiGHS LP |
| A05 | Original narrative claimed network savings | EFERT run showed baseline was cheaper but lower service | Reframed as service-cost trade-off; no false savings claim |
| A06 | Demand +20% / plant outage | Could be hidden by infeasible model | Kept unmet demand/import explicitly in scenario output |
| A07 | Discount scenario | Threshold discount requires discrete logic | Used deterministic qualifying-lane re-price/re-solve; disclosed as approximation |
| A08 | Validation | Recomputed after company/product conversion | 30/30 checks PASS; three independent calculations PASS |
