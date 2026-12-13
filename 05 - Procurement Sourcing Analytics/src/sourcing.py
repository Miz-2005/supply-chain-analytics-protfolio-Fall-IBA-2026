"""Sourcing decision model (Step 8 and section 4). For four critical inputs, choose supplier shares that minimise expected
total cost of ownership (TCO), then test the as-is shares and the recommended shares under the five required scenarios.
Supplier price, quality, delivery and lead-time inputs are DERIVED from the SYNTHETIC 2024-25 transactions; risk and cost rates are ASSUMED."""
import json, math
import numpy as np, pandas as pd, pulp
import config as c
R = lambda f: pd.read_csv(c.DATA/f)
CATS = {"PKG_001":"Woven PP bags","CH-prill conditioner":"prill conditioner anti-caking agent","CH-MDEA":"MDEA solvent","CT-SYN":"Ammonia synthesis catalyst"}
BASE = dict(fx=1.0, price=1.0, defect=1.0, lt=1.0, fail=1.0, failure_event=False, local_price=1.0, defect_cost=c.DEFECT_COST_MULT, late_cost=c.LATE_COST_MULT, margin=c.UREA_MARGIN_PKR_T, max_share=c.MAX_SHARE, hold=c.HOLD_RATE)
def inputs():
    f = R("p2p_po_line_fact.csv"); sup = R("supplier_master.csv").set_index("supplier_id"); bids = R("supplier_bids.csv"); rfq = R("rfq_events.csv"); con = R("contracts_price_agreements.csv")
    prod = pd.read_csv(c.ROOT/"inputs"/"m3_plant_production_monthly.csv"); p25 = prod[prod.month.str[:4] == "2025"].production_t.sum()
    bom = pd.read_csv(c.BOMD/"bom_lines.csv"); rows = []
    for mid in CATS:
        per_t = bom[(bom.component_id == mid)].groupby("site_id").gross_usage.first().mean()*(0.567*1.0141 if mid in ("CH-MDEA","CT-SYN") else 1)
        demand = p25*per_t if mid != "CT-SYN" else 40_000*3/4          # catalyst: about one 40 t charge per plant every 4 years
        b = bids.merge(rfq[["rfq_id","material_id","issue_date"]], on="rfq_id"); b = b[(b.material_id == mid)]
        for sid in b.supplier_id.unique():
            x = f[(f.material_id == mid) & (f.supplier_id == sid) & (f.line_status != "CANCELLED")]
            hist = len(x) > 0
            k = con[(con.material_id == mid) & (con.supplier_id == sid)].sort_values("valid_from")
            fxm = R("fx_rates_monthly.csv"); fx25 = fxm[fxm.month.str[:4] == "2025"][[f"{cu}_PKR" for cu in ("USD","EUR","CNY")]].mean()
            if len(k):        # contract price, landed, at the 2025 average exchange rate
                cu = k.currency.iloc[-1]; price = k.agreed_unit_price_fc.iloc[-1]*(1.0 if cu == "PKR" else fx25[f"{cu}_PKR"]*1.08)
                src = "contract"
            else:
                price = b[b.supplier_id == sid].landed_unit_price_pkr.mean(); src = "bids"
            acc = 1-x.rejected_qty.sum()/x.received_qty.sum() if hist and x.received_qty.sum() > 0 else 1-sup.loc[sid,"base_defect_rate"]
            otif = x.otif.mean() if hist and x.otif.notna().any() else sup.loc[sid,"target_on_time_prob"]
            lt = x.actual_lead_time_days.mean() if hist and x.actual_lead_time_days.notna().any() else b[b.supplier_id == sid].quoted_lead_time_days.mean()
            sd = x.delay_days.std() if hist and x.delay_days.notna().sum() > 2 else sup.loc[sid,"typical_delay_days"]*1.2
            share = x[x.year == "CY2025"].ordered_qty.sum()
            cap = sup.loc[sid,"annual_capacity"] if not pd.isna(sup.loc[sid,"annual_capacity"]) else demand*1.5
            rows.append(dict(material_id=mid, material=CATS[mid], supplier_id=sid, supplier_name=sup.loc[sid,"supplier_name"], local=int(sup.loc[sid,"local_flag"]), risk=sup.loc[sid,"risk"], fail_prob=c.FAIL_PROB[sup.loc[sid,"risk"]],
                annual_demand=demand, capacity=min(cap, demand*1.5), landed_price_pkr=price, defect_rate=1-acc, otif=otif, lead_time_days=lt, lt_sd_days=max(1.0, sd if not pd.isna(sd) else 3), qty_2025=share, has_history=int(hist),
                urea_t_per_unit=(1/per_t if mid != "CT-SYN" else 1/0.010), price_source=src, history_lines=len(x)))
    P = pd.DataFrame(rows); P["asis_share"] = P.qty_2025/P.groupby("material_id").qty_2025.transform("sum")
    if P[P.material_id == "CT-SYN"].asis_share.isna().all() or P[P.material_id == "CT-SYN"].qty_2025.sum() == 0:
        g = f[f.material_id == "CT-SYN"].groupby("supplier_id").ordered_qty.sum(); P.loc[P.material_id == "CT-SYN", "asis_share"] = P[P.material_id == "CT-SYN"].supplier_id.map(g/g.sum()).fillna(0)
    P["asis_share"] = P.asis_share.fillna(0)
    return P
def unit_tco(r, p):
    price = r.landed_price_pkr*p["price"]*(p["fx"] if not r.local else 1.0)*(p["local_price"] if r.local else 1.0)
    d = min(.9, r.defect_rate*p["defect"]); late = min(.95, (1-r.otif)*p["lt"]); sd = r.lt_sd_days*p["lt"]
    parts = dict(price=price, quality=d*price*p["defect_cost"], delivery=late*price*p["late_cost"], safety_stock=p["hold"]*price*c.Z_LT*sd/365, risk=r.fail_prob*p["fail"]*c.OUTAGE_MONTHS/12*price*c.SPOT_PREMIUM)
    return parts
def splits(n, step=5):
    """Every share vector in 5% steps that sums to 100%."""
    N = 100//step
    def rec(k, left):
        if k == 1: yield (left,); return
        for v in range(left+1): 
            for rest in rec(k-1, left-v): yield (v,)+rest
    for t in rec(n, N): yield np.array(t, float)/N
def feasible(g, x, p):
    used = x > 1e-9
    return (x <= p["max_share"]+1e-9).all() and ((x[used] >= c.MIN_SHARE-1e-9).all()) and (x*g.annual_demand.iloc[0] <= g.capacity.values+1e-6).all()
def cat_cost(g, x, p, failed=None):
    """Annual cost of one category for share vector x (same order as g). Returns total, extra failure cost, units short, on-time share."""
    D = g.annual_demand.iloc[0]; q = x*D; tc = np.array([sum(unit_tco(r, p).values()) for r in g.itertuples()]); tot = float((tc*q).sum()); extra = short = 0.0
    if failed is not None and failed in list(g.supplier_id):
        j = list(g.supplier_id).index(failed); lost = q[j]*c.OUTAGE_MONTHS/12; pf = unit_tco(g.iloc[j], p)["price"]
        for k, r in enumerate(g.itertuples()):
            if k == j or lost <= 0: continue
            room = max(0, r.capacity*c.SURGE*c.OUTAGE_MONTHS/12-q[k]*c.OUTAGE_MONTHS/12)*(0.5 if q[k] == 0 else 1.0)       # an idle supplier ramps up slowly
            take = min(lost, room); lost -= take; extra += take*unit_tco(r, p)["price"]*c.SURGE_PREMIUM
        spot = min(lost, q[j]*c.OUTAGE_MONTHS/12*c.SPOT_SHARE); lost -= spot; extra += spot*pf*c.SPOT_PREMIUM; short = lost
        extra += short*g.iloc[j].urea_t_per_unit*p["margin"]*c.SHORTAGE_IMPACT[g.material_id.iloc[0]]
    ot = float((q*np.minimum(1, g.otif.values/(p["lt"] if p["lt"] > 1 else 1))).sum()/D)
    return tot+extra, extra, short, ot
def optimise(P, p):
    """Lowest expected cost for one parameter set (grid search, exact at 5% steps)."""
    out = {}
    for mid, g in P.groupby("material_id", sort=False):
        g = g.reset_index(drop=True); best = None
        for x in splits(len(g)):
            if not feasible(g, x, p): continue
            v = cat_cost(g, x, p)[0]
            if best is None or v < best[0]: best = (v, x)
        for k, r in g.iterrows(): out[(mid, r.supplier_id)] = best[1][k]
    return out
def robust(P, cases, failed):
    """Minimax regret over the scenario cases: the split whose worst shortfall against the best split in each case is smallest."""
    out, table = {}, []
    for mid, g in P.groupby("material_id", sort=False):
        g = g.reset_index(drop=True); X = [x for x in splits(len(g)) if feasible(g, x, cases[0][1])]
        M = np.array([[cat_cost(g, x, p, failed.get(mid) if p.get("failure_event") else None)[0] for (_, p) in cases] for x in X])
        reg = M-M.min(axis=0); worst = reg.max(axis=1); k = int(np.lexsort((M.mean(axis=1), worst))[0])
        for j, r in g.iterrows(): out[(mid, r.supplier_id)] = X[k][j]
        table.append(dict(material_id=mid, candidate_splits=len(X), max_regret_pkr=float(worst[k]), mean_cost_pkr=float(M[k].mean())))
    return out, pd.DataFrame(table)
def evaluate(P, shares, p, failed=None):
    rows = []
    for mid, g in P.groupby("material_id", sort=False):
        g = g.reset_index(drop=True); x = np.array([shares.get((mid, s), 0) for s in g.supplier_id]); D = g.annual_demand.iloc[0]
        tot, extra, short, ot = cat_cost(g, x, p, (failed or {}).get(mid) if failed else None)
        parts = {k: sum(unit_tco(r, p)[k]*x[i]*D for i, r in enumerate(g.itertuples())) for k in ("price","quality","delivery","safety_stock","risk")}
        rows.append(dict(material_id=mid, material=CATS[mid], annual_demand=D, total_cost_pkr=tot, extra_failure_cost_pkr=extra, units_short=short, urea_t_at_risk=short*g.urea_t_per_unit.iloc[0]*c.SHORTAGE_IMPACT[mid],
                         on_time_share=ot, max_supplier_share=float(x.max()), suppliers_used=int((x > 1e-9).sum()), import_share=float(x[g.local.values == 0].sum()), **{f"{k}_pkr": v for k, v in parts.items()}))
    return pd.DataFrame(rows)
def main():
    P = inputs(); asis = {(r.material_id, r.supplier_id): r.asis_share for r in P.itertuples()}
    biggest = {mid: max((s for (m, s) in asis if m == mid), key=lambda s: asis[(mid, s)]) for mid in CATS}
    SC = [("S0","Base case",{}),("S1","Supplier failure (largest current supplier out for 3 months)",dict(failure_event=True)),("S2","FX +15%",dict(fx=1.15)),("S3","Material cost +12%",dict(price=1.12)),
          ("S4","Defect rate doubles",dict(defect=2.0)),("S5","Promised lead time +25%",dict(lt=1.25))]
    cases = [(nm, {**BASE, **kw}) for _, nm, kw in SC]
    cheap = optimise(P, BASE); rec, rt = robust(P, cases, biggest); rt.to_csv(c.OUT/"sourcing_robust_choice.csv", index=False)
    P["cost_optimal_share"] = [cheap[(r.material_id, r.supplier_id)] for r in P.itertuples()]; P["recommended_share"] = [rec[(r.material_id, r.supplier_id)] for r in P.itertuples()]
    P.to_csv(c.OUT/"sourcing_inputs.csv", index=False)
    res = []
    for sid_, nm, kw in SC:
        p = {**BASE, **kw}; fail = biggest if p.get("failure_event") else None; reo = optimise(P, p) if not fail else None
        if fail:   # re-optimise against the failure itself
            reo = {}
            for mid, g in P.groupby("material_id", sort=False):
                g = g.reset_index(drop=True); X = [x for x in splits(len(g)) if feasible(g, x, p)]; v = [cat_cost(g, x, p, fail.get(mid))[0] for x in X]; xb = X[int(np.argmin(v))]
                for j, r in g.iterrows(): reo[(mid, r.supplier_id)] = xb[j]
        for plan, sh in (("As-is shares", asis), ("Lowest-cost shares", cheap), ("Recommended shares", rec), ("Re-optimised for scenario", reo)):
            e = evaluate(P, sh, p, fail); e.insert(0, "plan", plan); e.insert(0, "scenario", nm); e.insert(0, "scenario_id", sid_); res.append(e)
    res = pd.concat(res); res.to_csv(c.OUT/"sourcing_scenarios.csv", index=False)
    T = res.groupby(["scenario_id","scenario","plan"], sort=False).agg(total_cost_pkr=("total_cost_pkr","sum"), extra_failure_cost_pkr=("extra_failure_cost_pkr","sum"), urea_t_at_risk=("urea_t_at_risk","sum")).reset_index()
    T.to_csv(c.OUT/"sourcing_scenario_totals.csv", index=False); print(T.to_string())
    print(P[["material_id","supplier_id","local","risk","landed_price_pkr","otif","lt_sd_days","price_source","history_lines","asis_share","cost_optimal_share","recommended_share"]].round(3).to_string())
    def expected(sh, p):
        base = evaluate(P, sh, p).total_cost_pkr.sum()
        fl = sum(c.FAIL_PROB[P[(P.material_id == mid) & (P.supplier_id == biggest[mid])].risk.iloc[0]]*p["fail"]*evaluate(P[P.material_id == mid], sh, p, biggest).extra_failure_cost_pkr.sum() for mid in CATS)
        return base+fl
    tests = [("Supplier failure probability (multiplier)","fail",0.5,2.0),("Shortage cost per tonne of urea (PKR)","margin",15_000,40_000),("Cost of a defective unit (x price)","defect_cost",1.0,2.5),("Local supplier prices (multiplier)","local_price",.95,1.10),
             ("Exchange rate for imports (multiplier)","fx",.90,1.15),("Holding rate","hold",.12,.24),("Late-delivery cost (x price)","late_cost",.05,.30)]
    sens = []
    for lab, k, lo, hi in tests:
        d = dict(assumption=lab, parameter=k, base_value=BASE[k], low_value=lo, high_value=hi)
        for tag, v in (("low", lo), ("high", hi)): p = {**BASE, k: v}; d[f"saving_{tag}_pkr"] = expected(asis, p)-expected(rec, p)
        d["swing_pkr"] = abs(d["saving_high_pkr"]-d["saving_low_pkr"]); sens.append(d)
    sens = pd.DataFrame(sens).sort_values("swing_pkr", ascending=False); sens["rank"] = range(1, len(sens)+1); sens.to_csv(c.OUT/"sourcing_sensitivity.csv", index=False); print(sens.to_string())
    rev = []
    for lab, k, grid in (("Import exchange-rate multiplier","fx",[x/100 for x in range(70, 151)]),("Local supplier price multiplier","local_price",[1+x/100 for x in range(0, 41)]),
                         ("Late-delivery cost (x price)","late_cost",[x/100 for x in range(0, 61)]),("Supplier failure probability multiplier","fail",[x/10 for x in range(0, 41)])):
        prev, found = None, False
        for g_ in grid:
            p = {**BASE, k: g_}; s_ = expected(asis, p)-expected(rec, p); pos = s_ > 0
            if prev is not None and pos != prev: rev.append(dict(parameter=lab, base_value=BASE[k], changes_at=g_, recommendation_pays_after=pos, saving_pkr=s_)); found = True
            prev = pos
        if not found: rev.append(dict(parameter=lab, base_value=BASE[k], changes_at="no reversal in tested range", recommendation_pays_after=prev, saving_pkr=s_))
    pd.DataFrame(rev).to_csv(c.OUT/"sourcing_reversals.csv", index=False); print(pd.DataFrame(rev).to_string())
    g = lambda sid_, plan, col="total_cost_pkr": float(T[(T.scenario_id == sid_) & (T.plan == plan)][col].iloc[0])
    S = dict(expected_asis=expected(asis, BASE), expected_recommended=expected(rec, BASE), expected_cheapest=expected(cheap, BASE), failed_suppliers=biggest,
             scenario=[dict(scenario_id=sid_, scenario=nm, asis=g(sid_,"As-is shares"), recommended=g(sid_,"Recommended shares"), cheapest=g(sid_,"Lowest-cost shares"), best=g(sid_,"Re-optimised for scenario"),
                            urea_t_at_risk_asis=g(sid_,"As-is shares","urea_t_at_risk"), urea_t_at_risk_rec=g(sid_,"Recommended shares","urea_t_at_risk")) for sid_, nm, _ in SC])
    S["expected_saving"] = S["expected_asis"]-S["expected_recommended"]; json.dump(S, open(c.OUT/"sourcing_summary.json","w"), indent=2, default=str); print(json.dumps({k: v for k, v in S.items() if k != "scenario"}, indent=1, default=str))
if __name__ == "__main__": main()
