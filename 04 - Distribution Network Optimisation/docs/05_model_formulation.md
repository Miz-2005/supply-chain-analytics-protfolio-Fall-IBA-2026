# Model formulation

## Transportation LP
Decision variable `x[p,z]` = tonnes shipped directly from source p to demand zone z. Minimise production + direct freight cost, subject to zone demand equality, plant capacity/minimum commitment and contingent import capacity.

## Location-allocation model
For each candidate footprint, the continuous LP chooses plant/import-to-DC, DC-to-zone and direct flows. Constraints include plant capacity/minimums, DC throughput capacity, DC flow balance, zone demand balance, contingent import cap, lane feasibility, service-window share, rail capacity and annual truck-trip capacity.

Binary DC-open decisions are solved **exactly by enumerating all 64 possible open/closed combinations of six sites**. The lowest-cost feasible footprint is therefore the same discrete solution a six-binary MILP would return, while each footprint's flows are solved by SciPy HiGHS. This avoids hiding infeasibility and keeps the optimisation fully reproducible without a proprietary solver.

The volume-discount scenario uses one deterministic re-price/re-solve iteration for primary road lanes whose initial flow clears the threshold; this approximation is explicitly labelled in the AI/correction log.
