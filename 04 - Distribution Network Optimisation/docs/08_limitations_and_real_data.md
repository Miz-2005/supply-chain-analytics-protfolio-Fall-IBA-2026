# Limitations and real data needed

1. The baseline is an illustrative dispatch rule, not EFERT's actual policy.
2. Candidate/existing-style DC locations and all DC economics are assumptions.
3. Shipment-level dates, OTIF, damages, utilisation and route exceptions are synthetic.
4. Zone shares use public industry district offtake as a proxy for EFERT's regional mix.
5. Distances use geodesic distance × a circuity factor, not contracted route kilometres.
6. The annual network model does not fully represent daily production, plant storage, dealer inventory or peak-season trucking constraints.
7. The volume-discount scenario uses a deterministic re-price/re-solve approximation.

## Real EFERT data needed before implementation
Actual customer/dealer demand by destination and month; plant dispatch capacity by month; opening/closing finished-goods inventory; actual DC/depot locations and capacities; lane route kilometres; freight contracts and minimum charges; truck/fleet availability; promised/actual transit times; OTIF and damages; fixed/handling/storage costs; import/opening-stock contingency; and actual dispatch/allocation rules.
