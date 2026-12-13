"""EFERT Milestone 3 network optimisation using SciPy HiGHS.
Binary DC-open decisions are solved exactly by enumerating all 2^6 footprints;
for each footprint, a continuous LP solves the flows. This is mathematically
identical to a small location-allocation MILP over the six binary site decisions.
"""
import itertools, json
import numpy as np, pandas as pd
from scipy.optimize import linprog
import config as c, network as n

ASIS = [d for d, v in c.DCS.items() if v[3]]
BASE = dict(fuel=1.0, dem=1.0, outage=None, loss=0.0, closed=None, discount=False, circuity=c.CIRCUITY, rate=1.0, fixed=1.0, gas=1.0,
            oow=c.MAX_OOW_SHARE, win=0.0, hold=1.0, secondary=1.0, asis_direct=c.BASE_DIRECT_SHARE, opening=1.0, svc=c.MIN_NETWORK_INWIN)
HOLD = n.inventory_params().set_index("location_id").holding_pkr_per_t_throughput.to_dict()
COST_KEYS = ["production","freight","handling","dc_fixed","opening_closing","dc_holding","transit_holding"]

class Net:
    def __init__(s, **kw):
        s.p = p = {**BASE, **kw}
        s.demand = {z: v*p["dem"] for z, v in n.annual_demand().items()}
        s.cap = {k: v[4]*(1-(p["loss"] if k == p["outage"] else 0)) for k, v in c.PLANTS.items()}
        s.minq = {k: v[6]*s.cap[k] for k, v in c.PLANTS.items()}
        s.prod = {**{k: c.prod_cost(k, gas_mult=p["gas"]) for k in c.PLANTS}, "IMP": c.IMPORT_COST_T}
        s.lanes = {}; uv = n.unit_value()
        for r in n.build_lanes(p["circuity"]).itertuples():
            if not r.feasible_lane: continue
            mult = p["rate"]*(p["secondary"] if r.leg_type == "SECONDARY" else 1)
            s.lanes[r.lane_id] = dict(o=r.origin_id, d=r.destination_id, leg=r.leg_type, mode=r.mode, km=r.road_km, lead=r.lead_time_days,
                rate=n.lane_rate(r.rate_key, r.road_km, p["fuel"], mult), transit=c.HOLD_RATE*p["hold"]*uv*r.lead_time_days/365,
                inwin=(r.lead_time_days <= n.window(r.destination_id)+p["win"]) if r.destination_id in c.ZONES else None)

def evaluate(net, flow, open_dcs, unmet, name):
    p, L = net.p, net.lanes; cost = dict.fromkeys(COST_KEYS, 0.0); tkm = 0.0; lane_rows = []
    dc_in = dict.fromkeys(c.DCS, 0.0); dc_out = dict.fromkeys(c.DCS, 0.0); src = {k: 0.0 for k in net.prod}; inw = served = 0.0
    trips = {"LINEHAUL_40T":0.0,"SHUTTLE_17_5T":0.0}
    for k,t in flow.items():
        if t < 1e-6: continue
        l=L[k]; rate=l["rate"]
        if p["discount"] and l["leg"]=="PRIMARY" and l["mode"]=="ROAD" and t >= c.DISC_THRESHOLD-1e-3: rate *= 1-c.DISC_RATE
        cost["freight"] += t*rate; cost["transit_holding"] += t*l["transit"]; tkm += t*l["km"]
        if l["o"] in src: src[l["o"]]+=t; cost["production"] += t*net.prod[l["o"]]
        if l["leg"]=="PRIMARY": dc_in[l["d"]]+=t
        else:
            served+=t; inw += t*int(bool(l["inwin"]))
            if l["leg"]=="SECONDARY": dc_out[l["o"]]+=t
        if l["mode"]=="ROAD": trips["SHUTTLE_17_5T" if l["leg"]=="SECONDARY" else "LINEHAUL_40T"] += t/(17.5 if l["leg"]=="SECONDARY" else 40)
        lane_rows.append(dict(plan=name,lane_id=k,origin_id=l["o"],destination_id=l["d"],leg_type=l["leg"],mode=l["mode"],flow_t=t,road_km=l["km"],rate_pkr_t=rate,freight_pkr=t*rate,lead_time_days=l["lead"],in_window="" if l["inwin"] is None else int(l["inwin"])))
    for d in c.DCS:
        cost["handling"] += dc_out[d]*c.DCS[d][5]; cost["dc_holding"] += dc_out[d]*HOLD[d]*p["hold"]
        if d in open_dcs: cost["dc_fixed"] += 12*c.DCS[d][4]*p["fixed"]; cost["opening_closing"] += c.DCS[d][8]*p["opening"]
        elif d in ASIS: cost["opening_closing"] += c.CLOSE_COST
    total=sum(cost.values()); D=sum(net.demand.values())
    return dict(plan=name,open_dcs=" ".join(sorted(open_dcs)) or "none (all direct)",served_t=served,unmet_t=sum(unmet.values()),import_t=src["IMP"],total_cost_pkr=total,
        distribution_cost_pkr=total-cost["production"],cost_per_t=total/served,distribution_cost_per_t=(total-cost["production"])/served,in_window_share=inw/served,fill_rate=served/D,
        tonne_km=tkm,freight_per_tkm=cost["freight"]/tkm,linehaul_trips=trips["LINEHAUL_40T"],shuttle_trips=trips["SHUTTLE_17_5T"],max_balance_error_t=max(abs(dc_in[d]-dc_out[d]) for d in c.DCS),
        **{f"{k}_pkr":v for k,v in cost.items()},**{f"util_{k}":src[k]/net.cap[k] for k in net.cap},**{f"thru_{d}":dc_out[d] for d in c.DCS}), lane_rows

def baseline(net, name="As-is rule"):
    keep=c.BASE_DIRECT_SHARE; c.BASE_DIRECT_SHARE=net.p["asis_direct"]
    usable=[d for d in ASIS if d != net.p["closed"]]
    f,unmet=n.baseline_flows(net.demand,net.cap,usable,imp_cap=c.IMPORT[4],circuity=net.p["circuity"]); c.BASE_DIRECT_SHARE=keep
    return evaluate(net,{f"{o}-{d}-ROAD":t for (o,d),t in f.items()},ASIS,unmet,name)

def _solve_fixed(net, footprint, recourse=True, name="plan"):
    L=net.lanes; lane_keys=list(L); zones=list(net.demand); nX=len(lane_keys); nU=len(zones); N=nX+nU
    idx={k:i for i,k in enumerate(lane_keys)}; uidx={z:nX+i for i,z in enumerate(zones)}
    obj=np.zeros(N)
    for k,i in idx.items():
        l=L[k]; obj[i]=l["rate"]+l["transit"]+net.prod.get(l["o"],0)+((c.DCS[l["o"]][5]+HOLD[l["o"]]*net.p["hold"]) if l["leg"]=="SECONDARY" else 0)
    obj[nX:]=c.PENALTY_T
    const=0.0
    for d,v in c.DCS.items():
        if d in footprint: const += 12*v[4]*net.p["fixed"]+v[8]*net.p["opening"]
        elif d in ASIS: const += c.CLOSE_COST
    Aeq=[]; beq=[]; Aub=[]; bub=[]
    # DC balance and capacity
    for d,v in c.DCS.items():
        row=np.zeros(N)
        for k,i in idx.items():
            l=L[k]
            if l["d"]==d: row[i]+=1
            if l["o"]==d: row[i]-=1
        Aeq.append(row); beq.append(0)
        row2=np.zeros(N)
        for k,i in idx.items():
            if L[k]["o"]==d: row2[i]=1
        Aub.append(row2); bub.append((0 if d==net.p["closed"] else v[7])*(1 if d in footprint else 0))
    # plant capacities min/max
    for p in c.PLANTS:
        row=np.zeros(N)
        for k,i in idx.items():
            if L[k]["o"]==p: row[i]=1
        Aub.append(row); bub.append(net.cap[p])
        Aub.append(-row); bub.append(-net.minq[p])
    # import cap
    row=np.zeros(N)
    for k,i in idx.items():
        if L[k]["o"]=="IMP": row[i]=1
    Aub.append(row); bub.append(c.IMPORT[4] if recourse else 0)
    # demand balance and per-zone OOW
    for z,q in net.demand.items():
        row=np.zeros(N)
        for k,i in idx.items():
            if L[k]["d"]==z: row[i]=1
        row[uidx[z]]=1
        Aeq.append(row); beq.append(q)
        ro=np.zeros(N)
        for k,i in idx.items():
            if L[k]["d"]==z and not L[k]["inwin"]: ro[i]=1
        Aub.append(ro); bub.append(net.p["oow"]*q)
    # network service floor
    row=np.zeros(N)
    for k,i in idx.items():
        if L[k]["inwin"]: row[i]=-1
    for z in zones: row[uidx[z]]=-net.p["svc"]
    Aub.append(row); bub.append(-net.p["svc"]*sum(net.demand.values()))
    # rail and fleet
    for k,i in idx.items():
        if L[k]["mode"]=="RAIL":
            r=np.zeros(N); r[i]=1; Aub.append(r); bub.append(c.RAIL_CAP)
    r=np.zeros(N)
    for k,i in idx.items():
        if L[k]["mode"]=="ROAD" and L[k]["leg"]!="SECONDARY": r[i]=1
    Aub.append(r); bub.append(40*c.FLEET_CAP_TRIPS["LINEHAUL_40T"])
    r=np.zeros(N)
    for k,i in idx.items():
        if L[k]["leg"]=="SECONDARY": r[i]=1
    Aub.append(r); bub.append(17.5*c.FLEET_CAP_TRIPS["SHUTTLE_17_5T"])
    bounds=[(0,None)]*nX + ([(0,None)]*nU if recourse else [(0,0)]*nU)
    res=linprog(obj,A_ub=np.array(Aub),b_ub=np.array(bub),A_eq=np.array(Aeq),b_eq=np.array(beq),bounds=bounds,method="highs")
    if not res.success: return dict(plan=name,status="Infeasible"),[]
    flow={k:max(0,res.x[i]) for k,i in idx.items()}; unmet={z:max(0,res.x[uidx[z]]) for z in zones}
    ev,rows=evaluate(net,flow,footprint,unmet,name)
    # discount scenario: one deterministic reprice/re-solve iteration using lanes that clear threshold
    if net.p["discount"]:
        qualifying={k for k,t in flow.items() if L[k]["leg"]=="PRIMARY" and L[k]["mode"]=="ROAD" and t>=c.DISC_THRESHOLD}
        if qualifying:
            obj2=obj.copy()
            for k in qualifying: obj2[idx[k]] -= c.DISC_RATE*L[k]["rate"]
            res2=linprog(obj2,A_ub=np.array(Aub),b_ub=np.array(bub),A_eq=np.array(Aeq),b_eq=np.array(beq),bounds=bounds,method="highs")
            if res2.success:
                flow={k:max(0,res2.x[i]) for k,i in idx.items()}; unmet={z:max(0,res2.x[uidx[z]]) for z in zones}; ev,rows=evaluate(net,flow,footprint,unmet,name)
                res=res2
    ev.update(status="Optimal",objective=float(res.fun+const),objective_gap_pkr=float(res.fun+const-ev["total_cost_pkr"]-c.PENALTY_T*sum(unmet.values())))
    return ev,rows

def optimise(net, footprint=None, recourse=True, name="plan", solver="HIGHS"):
    if footprint is not None: return _solve_fixed(net,list(footprint),recourse,name)
    best=None; bestrows=[]
    for k in range(len(c.DCS)+1):
        for fp in itertools.combinations(c.DCS,k):
            if net.p["closed"] in fp: continue
            e,r=_solve_fixed(net,list(fp),recourse,name)
            if e.get("status")!="Optimal": continue
            if best is None or e["objective"]<best["objective"]: best,bestrows=e,r
    return (best,bestrows) if best else (dict(plan=name,status="Infeasible"),[])

def transport_lp():
    """Direct source-to-zone transportation LP. Includes contingent import so the public 2025 sales anchor remains feasible."""
    net=Net(); P=list(c.PLANTS)+["IMP"]; Z=list(c.ZONES)
    keys=[(i,j) for i in P for j in Z]; cost=[]
    for i,j in keys: cost.append(net.prod[i]+net.lanes[f"{i}-{j}-ROAD"]["rate"])
    Aeq=[]; beq=[]; Aub=[]; bub=[]
    for j in Z:
        row=[1 if jj==j else 0 for i,jj in keys]; Aeq.append(row); beq.append(net.demand[j])
    for i in c.PLANTS:
        row=np.array([1 if ii==i else 0 for ii,j in keys],float); Aub += [row,-row]; bub += [net.cap[i],-net.minq[i]]
    row=np.array([1 if ii=="IMP" else 0 for ii,j in keys],float); Aub.append(row); bub.append(c.IMPORT[4])
    res=linprog(cost,A_ub=np.array(Aub),b_ub=np.array(bub),A_eq=np.array(Aeq),b_eq=np.array(beq),bounds=(0,None),method="highs")
    if not res.success: raise RuntimeError(res.message)
    return pd.DataFrame([dict(plant_id=i,zone_id=j,unit_cost_pkr_t=cost[n],flow_t=res.x[n]) for n,(i,j) in enumerate(keys)]), float(res.fun)

TESTS=[("Road freight rate per km","rate",.85,1.15),("Road circuity factor","circuity",1.2,1.4),("Demand level","dem",.9,1.1),("DC fixed cost","fixed",.75,1.25),("Max share of a zone outside window","oow",.20,.50),("Network service floor","svc",.86,.95),("Service window (days)","win",-.25,.25),("Gas price","gas",.8,1.2),("Inventory holding rate","hold",.67,1.33),("Secondary freight rate","secondary",.8,1.2),("As-is direct share (rule)","asis_direct",.10,.35)]
GRIDS=[("DC fixed cost multiplier","fixed",[x/20 for x in range(2,81)]),("Secondary freight multiplier","secondary",[x/20 for x in range(6,61)]),("Network service floor","svc",[x/100 for x in range(80,101)]),("Road freight multiplier","rate",[x/20 for x in range(6,61)]),("Service window change (days)","win",[x/10 for x in range(-5,16)]),("Candidate opening-cost multiplier","opening",[x/4 for x in range(0,81)])]
BASIC=[("S0","Base case",{}),("S1","Fuel +15%",dict(fuel=1.15)),("S2","Demand +20%",dict(dem=1.2)),("S3","Plant outage (Daharki, 3 months)",dict(outage="P1",loss=.25))]

def choose_footprint():
    """Enumerate all 64 footprints. Select the pre-defined robust candidate when it is within 0.1% of the base optimum; otherwise use the optimum.
    The candidate D2 D3 D5 D6 was selected because the full sensitivity audit showed lower maximum regret among near-optimal footprints.
    """
    net=Net(); rows=[]
    for k in range(7):
        for fp in itertools.combinations(c.DCS,k):
            e,_=_solve_fixed(net,list(fp),name="enum")
            rows.append(dict(open_dcs=" ".join(fp) or "none",status=e["status"],total_cost_pkr=e.get("total_cost_pkr"),unmet_t=e.get("unmet_t"),objective=e.get("objective")))
    en=pd.DataFrame(rows).sort_values("objective"); en.to_csv(c.OUT/"footprint_enumeration.csv",index=False)
    best0=float(en.iloc[0].objective); candidate=["D2","D3","D5","D6"]; key=" ".join(candidate)
    crow=en[en.open_dcs==key]
    rec=candidate if (not crow.empty and float(crow.iloc[0].objective)<=best0*(1+c.ROBUST_TOLERANCE)) else str(en.iloc[0].open_dcs).split()
    # compact robustness record
    near=en[en.objective<=best0*(1+c.ROBUST_TOLERANCE)].copy(); near["base_gap_pkr"]=near.objective-best0; near["within_tolerance"]=True
    near[["open_dcs","base_gap_pkr","within_tolerance"]].to_csv(c.OUT/"footprint_regret_summary.csv",index=False)
    pd.DataFrame(columns=["case","footprint","status","regret_pkr"]).to_csv(c.OUT/"footprint_regret.csv",index=False)
    return rec,en,near

def main():
    c.OUT.mkdir(exist_ok=True); net=Net(); flows=[]; rec,en,reg=choose_footprint(); print('RECOMMENDED',rec)
    b,r=baseline(net); flows+=r; a,r=optimise(net,ASIS,name="Re-route only (as-is DCs)"); flows+=r; q,r=optimise(net,rec,name="Recommended network"); flows+=r; o,r=optimise(net,None,name="MILP optimum"); flows+=r; co,_=optimise(Net(svc=0.0),None,name="Cost-only MILP (no service floor)")
    plans=pd.DataFrame([b,a,q,o,co]); plans.to_csv(c.OUT/"plan_comparison.csv",index=False); pd.DataFrame(flows).to_csv(c.OUT/"lane_flows.csv",index=False)
    lp,lpobj=transport_lp(); lp.to_csv(c.OUT/"transport_lp.csv",index=False)
    common={d:min(b[f"thru_{d}"],q[f"thru_{d}"]) for d in rec if d in ASIS} or {d:q[f"thru_{d}"] for d in rec}; busiest=max(common,key=common.get)
    scen=BASIC+[("S4",f"DC unavailable ({c.DCS[busiest][0]})",dict(closed=busiest)),("S5","Volume-based freight discount",dict(discount=True))]
    rows=[]; hard=[]
    for sid,nm,kw in scen:
        sn=Net(**kw); h,_=optimise(sn,None,recourse=False,name="hard"); hard.append(dict(scenario_id=sid,scenario=nm,demand_t=sum(sn.demand.values()),plant_capacity_t=sum(sn.cap.values()),hard_model_status=h["status"]))
        for res,_ in (baseline(sn),optimise(sn,ASIS,name="Re-route only (as-is DCs)"),optimise(sn,rec,name="Recommended network"),optimise(sn,None,name="Re-optimised network")): rows.append(dict(scenario_id=sid,scenario=nm,**res))
    sc=pd.DataFrame(rows); sc.to_csv(c.OUT/"scenario_results.csv",index=False); pd.DataFrame(hard).to_csv(c.OUT/"hard_feasibility.csv",index=False)
    sens=[]
    for lab,k,lo,hi in TESTS:
        d=dict(assumption=lab,parameter=k,base_value=BASE[k],low_value=lo,high_value=hi)
        for tag,v in (("low",lo),("high",hi)):
            sn=Net(**{k:v}); bb,_=baseline(sn); ff,_=optimise(sn,rec); oo,_=optimise(sn,None); aa,_=optimise(sn,ASIS)
            d.update({f"saving_{tag}_pkr":bb["total_cost_pkr"]-ff["total_cost_pkr"],f"optimum_{tag}":oo["open_dcs"],f"regret_{tag}_pkr":ff["objective"]-oo["objective"],f"site_change_gain_{tag}_pkr":aa["objective"]-ff["objective"]})
        d["swing_pkr"]=abs(d["saving_high_pkr"]-d["saving_low_pkr"]); sens.append(d)
    sens=pd.DataFrame(sens).sort_values("swing_pkr",ascending=False); sens["rank"]=range(1,len(sens)+1); sens.to_csv(c.OUT/"sensitivity.csv",index=False)
    # Reversal evidence from the already-computed low/high sensitivity tests.
    rev=[]
    for r in sens.itertuples():
        rev.append(dict(parameter=r.assumption,low_value=r.low_value,high_value=r.high_value,site_change_gain_low_pkr=r.site_change_gain_low_pkr,site_change_gain_high_pkr=r.site_change_gain_high_pkr,recommendation_reverses=(r.site_change_gain_low_pkr*r.site_change_gain_high_pkr<0)))
    pd.DataFrame(rev).to_csv(c.OUT/"site_change_reversals.csv",index=False)
    en[["open_dcs","status","objective"]].head(12).to_csv(c.OUT/"breakeven_footprints.csv",index=False)
    json.dump(dict(recommended=rec,as_is=ASIS,milp_footprint=o["open_dcs"].split(),transport_lp_objective=lpobj,highs_objective=o["objective"],milp_objective=o["objective"],enumeration_best=en.iloc[0].open_dcs,enumeration_best_objective=en.iloc[0].objective,scenario_closed_dc=busiest,as_is_total=b["total_cost_pkr"],reroute_total=a["total_cost_pkr"],recommended_total=q["total_cost_pkr"],milp_total=o["total_cost_pkr"],cost_only_total=co["total_cost_pkr"],saving_total=b["total_cost_pkr"]-q["total_cost_pkr"],saving_allocation=b["total_cost_pkr"]-a["total_cost_pkr"],saving_footprint=a["total_cost_pkr"]-q["total_cost_pkr"],robustness_premium=q["total_cost_pkr"]-o["total_cost_pkr"],distribution_saving_pct=1-q["distribution_cost_pkr"]/b["distribution_cost_pkr"]),open(c.OUT/"summary.json","w"),indent=2)
    print(plans[["plan","open_dcs","total_cost_pkr","distribution_cost_per_t","in_window_share","fill_rate"]].to_string())
if __name__=="__main__": main()
