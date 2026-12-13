"""Generate every CSV in data/ (seed 42). All rows in shipments.csv are SYNTHETIC."""
import math
import numpy as np, pandas as pd
import config as c, network as n

rng = np.random.default_rng(c.SEED); c.DATA.mkdir(exist_ok=True)
def save(df, name): df.to_csv(c.DATA/name, index=False); print(f"{name:26s}{len(df):>7,} rows")
def apportion(total, weights):
    """Split an integer exactly by weights (largest remainder)."""
    w = np.asarray(weights, float); raw = total*w/w.sum(); base = np.floor(raw).astype(int)
    for i in np.argsort(-(raw-base))[:total-base.sum()]: base[i] += 1
    return base

# ---------- masters ----------
rows = [dict(node_id=p, node_name=v[0], node_type="PLANT", province="Sindh", latitude=v[1], longitude=v[2],
        annual_capacity_t=v[4], status="EXISTING", location_confidence="Site public; coordinates approximate", provenance="REAL site; DERIVED coordinates")
        for p, v in c.PLANTS.items()]
rows.append(dict(node_id="IMP", node_name=c.IMPORT[1], node_type="IMPORT_POINT", province="Sindh", latitude=c.IMPORT[2], longitude=c.IMPORT[3],
        annual_capacity_t=c.IMPORT[4], status="CONTINGENT", location_confidence="Port public; EFERT use of it for urea is SPECULATIVE", provenance="ASSUMED"))
for d, v in c.DCS.items():
    rows.append(dict(node_id=d, node_name=v[0]+" DC", node_type="DC", province={"D1":"Sindh","D6":"KP"}.get(d,"Punjab"), latitude=v[1], longitude=v[2],
        annual_capacity_t=v[7], status="AS-IS (illustrative)" if v[3] else "CANDIDATE", location_confidence="SPECULATIVE", provenance="ASSUMED"))
for z, v in c.ZONES.items():
    rows.append(dict(node_id=z, node_name=v[0], node_type="ZONE", province=v[1], latitude=v[3], longitude=v[4], annual_capacity_t="",
        status="DEMAND ZONE", location_confidence=f"Centroid proxied by {v[2]}", provenance="DERIVED (NFDC district groups)"))
save(pd.DataFrame(rows), "nodes.csv")
dz = [dict(district=d, zone_id=z, province=v[1], industry_urea_offtake_t_fy2025=c.DISTRICTS[d], provenance="REAL (S2 Annex-13)") for z, v in c.ZONES.items() for d in v[5]]
save(pd.DataFrame(dz), "zone_district_map.csv")
lanes = n.build_lanes(); save(lanes, "lanes_and_distances.csv")
fr = []
for r in lanes.itertuples():
    fx, pk, pay, mn, _ = c.FREIGHT[r.rate_key]
    disc = r.leg_type == "PRIMARY" and r.mode == "ROAD"
    fr.append(dict(lane_id=r.lane_id, currency="PKR", fixed_pkr_per_t=fx, pkr_per_t_km=pk, fuel_share_of_km_rate=c.FUEL_SHARE, base_fuel_index=1.0,
        effective_pkr_per_t=round(n.lane_rate(r.rate_key, r.road_km),2), truck_or_consist_capacity_t=pay, minimum_charge_pkr_per_t=mn,
        discount_threshold_t_yr=c.DISC_THRESHOLD if disc else "", discount_rate=c.DISC_RATE if disc else 0, provenance="ASSUMED"))
save(pd.DataFrame(fr), "freight_rates.csv")
save(pd.DataFrame([dict(plant_id=p, plant_name=v[0], product=c.PRODUCT, nameplate_t_yr=v[3], production_capacity_t_yr=v[4],
    dispatch_capacity_t_month=round(v[4]/12*1.35), variable_cost_pkr_t=round(c.prod_cost(p),2), gas_mmbtu_per_t=v[5], min_commitment_t_yr=round(v[6]*v[4]),
    provenance="REAL capacity (IFC E01); ASSUMED costs, dispatch limit and minimum") for p, v in c.PLANTS.items()] +
    [dict(plant_id="IMP", plant_name=c.IMPORT[1], product=c.PRODUCT, nameplate_t_yr="", production_capacity_t_yr=c.IMPORT[4], dispatch_capacity_t_month=c.IMPORT[4]//12,
     variable_cost_pkr_t=c.IMPORT_COST_T, gas_mmbtu_per_t="", min_commitment_t_yr=0, provenance="DERIVED cost (S4); ASSUMED cap")]), "supply.csv")
inv = n.inventory_params(); save(inv, "inventory_params.csv")
save(pd.DataFrame([dict(dc_id=d, dc_name=v[0], fixed_monthly_pkr=v[4], handling_pkr_t=v[5], storage_capacity_t=v[6], throughput_capacity_t_yr=v[7],
    annualised_opening_cost_pkr=v[8], as_is_open=v[3], opening_decision="MILP binary",
    holding_pkr_per_t_throughput=float(inv.set_index("location_id").loc[d,"holding_pkr_per_t_throughput"]), provenance="ASSUMED") for d, v in c.DCS.items()]), "dc_costs.csv")
con = [dict(constraint_id=f"C-WIN-{z}", scope=z, type="SERVICE_WINDOW_DAYS", value=n.window(z), unit="days", hard_or_soft="HARD with 35% exemption", provenance="ASSUMED") for z in c.ZONES]
con += [dict(constraint_id=f"C-CAP-{p}", scope=p, type="PLANT_CAPACITY", value=v[4], unit="t/yr", hard_or_soft="HARD", provenance="REAL/DERIVED (IFC E01)") for p, v in c.PLANTS.items()]
con += [dict(constraint_id=f"C-MIN-{p}", scope=p, type="CONTRACT_MINIMUM", value=round(v[6]*v[4]), unit="t/yr", hard_or_soft="HARD", provenance="ASSUMED") for p, v in c.PLANTS.items()]
con += [dict(constraint_id=f"C-DC-{d}", scope=d, type="DC_THROUGHPUT", value=v[7], unit="t/yr", hard_or_soft="HARD", provenance="ASSUMED") for d, v in c.DCS.items()]
con += [dict(constraint_id=f"C-FLEET-{k}", scope=k, type="FLEET_CAPACITY", value=v, unit="trips/yr", hard_or_soft="HARD", provenance="ASSUMED") for k, v in c.FLEET_CAP_TRIPS.items()]
con += [dict(constraint_id="C-OOW", scope="ALL_ZONES", type="MAX_OUT_OF_WINDOW_SHARE", value=c.MAX_OOW_SHARE, unit="share", hard_or_soft="HARD", provenance="ASSUMED"),
        dict(constraint_id="C-RAIL", scope="RAIL_LANES", type="RAIL_LANE_CAP", value=c.RAIL_CAP, unit="t/yr per lane", hard_or_soft="HARD", provenance="ASSUMED"),
        dict(constraint_id="C-SRC", scope="IMP", type="SOURCING_RESTRICTION", value=c.IMPORT[4], unit="t/yr cap", hard_or_soft="HARD", provenance="ASSUMED")]
save(pd.DataFrame(con), "constraints.csv")
save(pd.DataFrame([
 ("S0","Base case",1.0,1.0,"",0,"",0),("S1","Fuel +15%",1.15,1.0,"",0,"",0),("S2","Demand +20%",1.0,1.2,"",0,"",0),
 ("S3","Plant outage: Daharki, 3 months",1.0,1.0,"P1",0.25,"",0),("S4","One DC unavailable",1.0,1.0,"",0,"BUSIEST_COMMON_DC",0),
 ("S5","Volume-based freight discount",1.0,1.0,"",0,"",1)],
 columns=["scenario_id","scenario","fuel_index","demand_multiplier","outage_plant","annual_capacity_loss_share","closed_dc","freight_discount_active"]).assign(provenance="ASSUMED (set by assignment brief)"), "scenarios.csv")
save(pd.DataFrame([
 (1,"SFG_001","Bulk prilled urea embedded in finished bag","kg",1000.0,50.0,"Approved Milestone 2 physical BOM; 50 kg per bag"),
 (2,"PKG_001","Laminated printed PP woven bag","pc",20/0.99,90.0,"20 bags per tonne; 1% reject allowance"),
 (3,"PKG_003","Stitching thread","kg",0.08/0.97,900.0,"4 g per bag; 3% scrap allowance")],
 columns=["line","component","description","uom","qty_per_tonne","unit_cost_pkr","note"]).assign(
  bom_version="v1.0", parent=c.PRODUCT, parent_uom="tonne (20 bags x 50 kg)",
  cost_pkr_per_t=lambda d: (d.qty_per_tonne*d.unit_cost_pkr).round(2),
  provenance="APPROVED MILESTONE 2 BOM; cost placeholders ASSUMED"), "bom_v1_0.csv")

# ---------- demand (integer bags, so totals reconcile exactly) ----------
shares, season, zones = n.zone_shares(), n.seasonal_index(), list(c.ZONES)
months = pd.period_range("2024-01","2025-12",freq="M"); dem = []
for y in (2024, 2025):
    ms = [m for m in months if m.year == y]
    w = np.array([[shares[z]*season[m.month]*rng.lognormal(0,0.06) for z in zones] for m in ms])
    ful = apportion(c.ANNUAL_SALES[y]*20, w.ravel()).reshape(w.shape)
    unf_total = round(c.ANNUAL_SALES[y]*20*c.UNFILLED[y]/(1-c.UNFILLED[y]))
    pk = np.array([season[m.month]**2 for m in ms])[:,None]
    unf = apportion(unf_total, (ful*pk*rng.uniform(.5,1.5,w.shape)).ravel()).reshape(w.shape)
    for i, m in enumerate(ms):
        for j, z in enumerate(zones):
            dem.append(dict(month=str(m), product=c.PRODUCT, zone_id=z, unconstrained_demand_t=(ful[i,j]+unf[i,j])*c.BAG_T, fulfilled_demand_t=ful[i,j]*c.BAG_T,
                seasonality_index=round(season[m.month],6),
                event_flag="WHEAT_SOWING" if m.month in (11,12) else "MONSOON" if m.month in (7,8) else "NONE",
                provenance="SYNTHETIC split of REAL annual sales; seed 42"))
demand = pd.DataFrame(dem).round({"unconstrained_demand_t": 2, "fulfilled_demand_t": 2})   # never round the index
save(demand, "demand_monthly.csv")

# ---------- shipments: the as-is rule, applied month by month ----------
asis = [d for d, v in c.DCS.items() if v[3]]
L = lanes.set_index("lane_id"); snap = pd.Timestamp(c.SNAPSHOT)
fuel = dict(zip(map(str, months), np.round(1+0.05*np.sin(np.arange(24)/3.2)+rng.normal(0,.01,24),4)))
yr_flows = {}
for y in (2024, 2025):
    dz_ = demand[demand.month.str[:4]==str(y)].groupby("zone_id").fulfilled_demand_t.sum().to_dict()
    yr_flows[y], _ = n.baseline_flows(dz_, {p: max(v[4], v[4]*sum(dz_.values())/sum(x[4] for x in c.PLANTS.values())) for p, v in c.PLANTS.items()}, asis)
TARGET = {"PRIMARY":820,"SECONDARY":300,"DIRECT":310}
ships = []; oseq = 0
def emit(o, d, leg, month, bags, short, mode="ROAD"):
    """Split a lane-month volume into consignments (one consignment = several trucks)."""
    global oseq
    if bags <= 0: return
    r = L.loc[f"{o}-{d}-{mode}"]; pay = c.FREIGHT[r.rate_key][2]
    k = max(1, round(bags*c.BAG_T/TARGET[leg])); q = apportion(bags, rng.uniform(.6,1.4,k))
    sh = np.zeros(k, int)
    if short > 0:
        hit = rng.choice(k, max(1, round(.12*k)), replace=False); sh[hit] = apportion(short, rng.uniform(.5,1.5,len(hit)))
    start = pd.Period(month).start_time; nd = pd.Period(month).days_in_month; left = 0
    for i in range(k):
        if q[i] == 0: continue
        if left == 0: oseq += 1; left = rng.integers(1,4)
        left -= 1
        disp = start + pd.Timedelta(days=int(rng.integers(0,nd)))
        promised = disp + pd.Timedelta(days=math.ceil(r.lead_time_days)+1)
        cong = 1.18 if month[5:] in ("11","12") else 1.12 if month[5:] in ("07","08") else 1.0
        act = disp + pd.Timedelta(days=max(1, math.ceil(r.lead_time_days*cong*rng.lognormal(.10,.38))))
        is_open = act > snap
        t = q[i]*c.BAG_T; trucks = math.ceil(t/pay*rng.uniform(1.0,1.10))
        dmg = int(rng.poisson(c.DAMAGE[leg]*q[i])); ot = None if is_open else int(act <= promised); full = int(sh[i] == 0)
        ships.append(dict(order_id=f"ORD-{oseq:06d}", lane_id=r.name, origin_id=o, destination_id=d, leg_type=leg, mode=mode, month=month,
            dispatch_date=disp.date(), promised_date=promised.date(), delivered_date=None if is_open else act.date(),
            status="IN_TRANSIT" if is_open else "DELIVERED", ordered_t=round((q[i]+sh[i])*c.BAG_T,2), quantity_t=round(t,2), bags=int(q[i]), trucks=trucks,
            truck_capacity_t=pay, road_km=r.road_km, fuel_index=fuel[month],
            freight_pkr=round(t*n.lane_rate(r.rate_key, r.road_km, fuel[month])*rng.normal(1,.02)),
            damaged_bags=None if is_open else dmg, on_time=ot, in_full=None if is_open else full, otif=None if is_open else ot*full,
            final_delivery_flag=int(leg != "PRIMARY"), provenance="SYNTHETIC (seed 42)"))
stock = {d: 0 for d in asis}; dcstock = []
out = {}                                           # (month, dc) -> outbound bags
for m in map(str, months):
    fl = yr_flows[int(m[:4])]
    for r in demand[demand.month==m].itertuples():
        z = r.zone_id; legs = [(o, t) for (o, d), t in fl.items() if d == z]
        b = apportion(round(r.fulfilled_demand_t*20), [t for _, t in legs]); s = apportion(round((r.unconstrained_demand_t-r.fulfilled_demand_t)*20), b)
        for (o, _), bi, si in zip(legs, b, s):
            emit(o, z, "SECONDARY" if o in c.DCS else "DIRECT", m, int(bi), int(si))
            if o in c.DCS: out[(m,o)] = out.get((m,o),0)+int(bi)
ml = list(map(str, months))
for i, m in enumerate(ml):
    fl = yr_flows[int(m[:4])]
    for d in asis:
        o_now = out.get((m,d),0); o_next = out.get((ml[min(i+1,23)],d),0); opening = stock[d]
        target = min(int(0.20*o_next), int(c.DCS[d][6]*20*.9)); inflow = max(0, o_now+target-opening)
        srcs = [(o, t) for (o, dd), t in fl.items() if dd == d]; before = len(ships)
        for (o, _), bi in zip(srcs, apportion(inflow, [t for _, t in srcs])): emit(o, d, "PRIMARY", m, int(bi), 0)
        lost = sum((s["damaged_bags"] or 0) for s in ships[before:])
        stock[d] = opening + inflow - lost - o_now
        dcstock.append(dict(month=m, dc_id=d, opening_t=opening*.05, inbound_t=inflow*.05, inbound_damage_t=lost*.05, outbound_t=o_now*.05, closing_t=stock[d]*.05,
                            storage_capacity_t=c.DCS[d][6], provenance="SYNTHETIC; dispatch-month basis"))
df = pd.DataFrame(ships).sort_values(["dispatch_date","lane_id","order_id"], kind="stable").reset_index(drop=True)
df.insert(0, "shipment_id", [f"SHP-{i+1:06d}" for i in range(len(df))])
for col in ("damaged_bags","on_time","in_full","otif"): df[col] = df[col].astype("Int64")
save(df, "shipments.csv"); save(pd.DataFrame(dcstock).round(2), "dc_stock_monthly.csv")
