"""Shared network maths: distances, lanes, unit costs, demand shares and the as-is dispatch rule."""
import math
import numpy as np, pandas as pd
import config as c

def haversine(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    h = math.sin((la2-la1)/2)**2 + math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2
    return 2*6371.0*math.asin(math.sqrt(h))

def coords():
    d = {p: v[1:3] for p, v in c.PLANTS.items()}
    d["IMP"] = c.IMPORT[2:4]
    d.update({k: v[1:3] for k, v in c.DCS.items()})
    d.update({k: v[3:5] for k, v in c.ZONES.items()})
    return d

def window(z): return c.WINDOW_DAYS.get(z, c.DEFAULT_WINDOW)

def build_lanes(circuity=c.CIRCUITY):
    xy, rows = coords(), []
    def add(o, d, leg, mode):
        key = f"{leg}_{mode}"
        fixed, perkm, payload, minch, speed = c.FREIGHT[key]
        km = round(haversine(xy[o], xy[d])*circuity, 1)
        lead = round(0.5 + km/speed + (c.RAIL_LOAD_DAYS if mode == "RAIL" else 0), 2)
        feasible = 1 if not (leg == "SECONDARY" and km > 700) else 0
        inw = int(lead <= window(d)) if d in c.ZONES else ""
        rows.append(dict(lane_id=f"{o}-{d}-{mode}", origin_id=o, destination_id=d, leg_type=leg, mode=mode,
            rate_key=key, road_km=km, distance_method=f"haversine x {circuity:.2f} circuity (ESTIMATED)",
            feasible_lane=feasible, lead_time_days=lead, in_service_window=inw,
            annual_lane_cap_t=c.RAIL_CAP if mode == "RAIL" else ""))
    src = list(c.PLANTS)+["IMP"]
    for o in src:
        for d in c.DCS: add(o, d, "PRIMARY", "ROAD")
        for z in c.ZONES: add(o, z, "DIRECT", "ROAD")
    for o in c.PLANTS:
        for d in c.RAIL_DCS:
            if haversine(xy[o], xy[d])*circuity >= c.RAIL_MIN_KM: add(o, d, "PRIMARY", "RAIL")
    for d in c.DCS:
        for z in c.ZONES: add(d, z, "SECONDARY", "ROAD")
    return pd.DataFrame(rows)

def lane_rate(rate_key, km, fuel=1.0, rate_mult=1.0):
    """PKR per tonne on a lane; only FUEL_SHARE of the per-km rate follows diesel."""
    fixed, perkm, _, minch, _ = c.FREIGHT[rate_key]
    return max(minch, fixed + perkm*rate_mult*km*(1-c.FUEL_SHARE+c.FUEL_SHARE*fuel))

def unit_value():
    cap = sum(v[4] for v in c.PLANTS.values())
    return sum(c.prod_cost(p)*v[4] for p, v in c.PLANTS.items())/cap

def zone_shares():
    tot = sum(c.DISTRICTS.values())
    return {z: sum(c.DISTRICTS[d] for d in v[5])/tot for z, v in c.ZONES.items()}

def seasonal_index():
    """Mean of five fiscal-year profiles, each normalised first; averages exactly 1.0."""
    idx = {m: float(np.mean([v[k]/(c.NFDC_FY_TOTALS[k]/12) for k in range(5)])) for m, v in c.NFDC_MONTHLY.items()}
    mean = np.mean(list(idx.values()))
    return {m: idx[m]/mean for m in sorted(idx)}

def annual_demand(year=2025):
    """Unconstrained base demand by zone (t/yr), tied to public sales / (1 - unfilled share)."""
    tot = c.ANNUAL_SALES[year]/(1-c.UNFILLED[year])
    return {z: s*tot for z, s in zone_shares().items()}

def inventory_params():
    """Inventory v1.0: each DC sized on the zones for which it is the nearest of all six sites."""
    xy, dem, uv = coords(), annual_demand(), unit_value()
    near = {z: min(c.DCS, key=lambda d: haversine(xy[d], xy[z])) for z in c.ZONES}
    rows = []
    for d in c.DCS:
        zs = [z for z in c.ZONES if near[z] == d] or [min(c.ZONES, key=lambda z: haversine(xy[d], xy[z]))]
        daily = [dem[z]/365 for z in zs]
        mu, sd = sum(daily), math.sqrt(sum((0.60*x)**2 for x in daily))
        lt = 0.5 + min(haversine(xy[p], xy[d]) for p in c.PLANTS)*c.CIRCUITY/400
        ss = c.Z_SL*sd*math.sqrt(lt + c.REVIEW_DAYS)
        rows.append(dict(sku=c.PRODUCT, location_id=d, reference_zones="|".join(zs), service_level=c.SL, z_value=c.Z_SL,
            mean_daily_t=round(mu,2), sd_daily_t=round(sd,2), lead_time_days=round(lt,2), review_days=c.REVIEW_DAYS,
            safety_stock_t=round(ss,1), rop_t=round(mu*lt+ss,1), cycle_days=c.CYCLE_DAYS,
            safety_days=round(ss/mu,3), annual_holding_rate=c.HOLD_RATE, unit_value_pkr_t=round(uv,2),
            holding_pkr_per_t_throughput=round(c.HOLD_RATE*uv*(ss/mu + c.CYCLE_DAYS/2)/365, 2),
            source="Inventory v1.0 (to be carried into Assignment 1)", provenance="DERIVED from ASSUMED CV 0.60"))
    return pd.DataFrame(rows)

def baseline_flows(dem, cap, open_dcs, imp_cap=0.0, dc_cap=None, circuity=c.CIRCUITY):
    """AS-IS RULE (ASSUMED; not EFERT's actual policy).
    R1 a zone nearer to a plant than to any open DC is served 100% direct from that nearest plant;
    R2 other zones: 20% direct, 80% via the nearest open DC; overflow goes to the next nearest DC that has
       space and a feasible lane (<= 700 km), and otherwise direct;
    R3 supply left after R1 is shared pro rata to remaining plant capacity on every R2 lane;
    R4 if supply is short, imports fill up to their cap, then every zone is cut by the same fraction.
    Returns ({(o,d): t}, {zone: unmet t})."""
    xy = coords(); dist = lambda a, b: haversine(xy[a], xy[b])
    dc_cap = dc_cap or {d: c.DCS[d][7] for d in c.DCS}
    total = sum(dem.values()); supply = sum(cap.values())
    imp = min(imp_cap, max(0.0, total-supply)); f = min(1.0, (supply+imp)/total)
    q = {z: v*f for z, v in dem.items()}; unmet = {z: dem[z]-q[z] for z in dem}
    left, flows = dict(cap), {}
    def push(o, d, t):
        if t > 1e-9: flows[(o, d)] = flows.get((o, d), 0) + t
    rest = {}
    for z in q:
        p = min(cap, key=lambda p: dist(p, z)); dc = min(open_dcs, key=lambda d: dist(d, z))
        take = min(q[z], left[p]) if dist(p, z) < dist(dc, z) else 0.0
        push(p, z, take); left[p] -= take; rest[z] = q[z]-take
    pool = {**{p: v for p, v in left.items() if v > 1e-9}}
    if imp > 0: pool["IMP"] = imp
    s = sum(pool.values()); share = {o: v/s for o, v in pool.items()}
    room = {d: dc_cap[d] for d in open_dcs}
    for z in sorted(rest, key=lambda z: -rest[z]):
        via = (1-c.BASE_DIRECT_SHARE)*rest[z]; direct = rest[z]-via
        ok = [d for d in open_dcs if dist(d, z)*circuity <= 700]        # feasible secondary lanes only
        for d in sorted(ok, key=lambda d: dist(d, z)):
            t = min(via, room[d]); room[d] -= t; via -= t
            push(d, z, t)
            for o in share: push(o, d, t*share[o])
            if via <= 1e-9: break
        for o in share: push(o, z, (direct+via)*share[o])   # no DC space left -> direct
    return flows, unmet
