"""Generate the linked source-to-pay dataset (seed 42). Every transaction row is SYNTHETIC.
Direct-material quantities come from Milestone 3 plant production x approved BOM v1.0 plus separate procurement/MRO links, so purchases reconcile to product demand."""
import math
import numpy as np, pandas as pd
import config as c, bom, suppliers as SP
rng = np.random.default_rng(c.SEED); c.DATA.mkdir(exist_ok=True)
D = lambda s: pd.Timestamp(s); DAY = pd.Timedelta(days=1); SNAP = D(c.SNAPSHOT)
def save(df, name): df.to_csv(c.DATA/name, index=False); print(f"{name:34s}{len(df):>8,} rows")
B, MM, EQM, LNK, ROLL, explode = bom.build(); bom.validate(B, MM, EQM, LNK, ROLL)
MMi = MM.set_index("material_id"); SUP = pd.DataFrame(SP.S, columns=["supplier_id","supplier_name","group","country","local","currency","terms_days","price_idx","defect_rate","on_time_prob","delay_mean_days","risk","annual_capacity"]).set_index("supplier_id")
months = pd.period_range(c.START[:7], c.END[:7], freq="M"); ML = [str(m) for m in months]
# ---------- FX and price drift (SYNTHETIC paths anchored to REAL ~280 PKR/USD) ----------
usd = c.USD_PKR0*np.exp(np.cumsum(rng.normal(0, .004, len(ML)))); usd = usd*(c.USD_PKR0/usd.mean())
FXM = {m: {"PKR":1.0,"USD":usd[i],"EUR":usd[i]*c.EUR_USD*(1+rng.normal(0,.01)),"CNY":usd[i]*c.CNY_USD} for i, m in enumerate(ML)}
def fx(cur, date): return FXM[str(pd.Timestamp(date).to_period("M")) if str(pd.Timestamp(date).to_period("M")) in FXM else ML[-1]][cur]
def drift(date): return (1+c.INFLATION_M)**max(0, (pd.Timestamp(date).to_period("M")-months[0]).n)
def ref_pkr(mid, date):
    r = MMi.loc[mid]; base = r.std_unit_price*(fx(r.currency, date) if r.currency != "PKR" else 1.0)
    return base*(drift(date) if r.currency == "PKR" and mid not in ("RM_001","UT-OTH") else 1.0)
def drift_series(d, jan=False):
    m = d.issue.dt.to_period("M") if not jan else pd.to_datetime(d.issue.dt.year.astype(str)+"-01-01").dt.to_period("M")
    loc = (d.currency == "PKR") & ~d.mid.isin(["RM_001","UT-OTH"]) if "currency" in d else ~d.mid.isin(["RM_001","UT-OTH"])
    base = pd.to_datetime(d.issue.dt.year.astype(str)+"-01-01").dt.to_period("M")
    k = np.array([(a-b).n for a, b in zip(m, base)])
    return np.where(loc, (1+c.INFLATION_M)**k, 1.0)
def quote_pkr(mid, sid, date): return ref_pkr(mid, date)*SUP.loc[sid,"price_idx"]
prod = pd.read_csv(c.ROOT/"inputs"/"m3_plant_production_monthly.csv")
PROD = {(r.month, r.plant_id): r.production_t for r in prod.itertuples()}
per_t = {s: explode(f"BOM_UREA50_V1{s}") for s in ("P1","P2","P3")}
# ---------- annual rate contracts (awarded by RFQ in January) ----------
RFQ, BIDS, EVAL, AWD, CON = [], [], [], [], []
def run_rfq(rfq_id, mid, qty, bidders, issue, kind, site, pr_line_id=None, award_split=None):
    """Bids, evaluation and award. Returns list of (supplier, share, unit price in supplier currency, landed PKR, award_id)."""
    days = int(rng.integers(14, 31)) if any(SUP.loc[b,"local"] == 0 for b in bidders) else int(rng.integers(6, 18))
    close = issue+days*DAY; ev = close+int(rng.integers(2, 9))*DAY; ref = ref_pkr(mid, issue); rows = []
    for k, b in enumerate(bidders):
        cur = SUP.loc[b,"currency"]; landed = quote_pkr(mid, b, issue)*rng.lognormal(0, .05)
        unit_fc = landed/(1.08 if SUP.loc[b,"local"] == 0 else 1.0)/fx(cur, issue)
        tech = float(np.clip(100-SUP.loc[b,"defect_rate"]*350-(1-SUP.loc[b,"on_time_prob"])*55+rng.normal(0,3), 45, 99))
        lt = int(MMi.loc[mid,"std_lead_time_days"]*rng.uniform(.8, 1.3)+(20 if SUP.loc[b,"local"] == 0 and MMi.loc[mid,"import_flag"] == 0 else 0))
        rows.append(dict(bid_id=f"{rfq_id}-B{k+1}", rfq_id=rfq_id, supplier_id=b, bid_date=(issue+int(rng.integers(2, days))*DAY).date(), currency=cur, unit_price_fc=round(unit_fc, 4), fx_rate=round(fx(cur, issue), 4),
                         landed_unit_price_pkr=round(landed, 4), quoted_lead_time_days=lt, validity_days=int(rng.choice([30,60,90])), technically_compliant=int(tech >= 55)))
    bmin = min(r["landed_unit_price_pkr"] for r in rows if r["technically_compliant"]) if any(r["technically_compliant"] for r in rows) else min(r["landed_unit_price_pkr"] for r in rows)
    for r in rows:
        com = 100*bmin/r["landed_unit_price_pkr"]; tech = 100-SUP.loc[r["supplier_id"],"defect_rate"]*350-(1-SUP.loc[r["supplier_id"],"on_time_prob"])*55
        tech = float(np.clip(tech+rng.normal(0,2), 45, 99)); r["_tot"] = c.SOURCING_WEIGHTS[0]*tech+c.SOURCING_WEIGHTS[1]*com if r["technically_compliant"] else 0
        EVAL.append(dict(evaluation_id=r["bid_id"].replace("-B","-E"), bid_id=r["bid_id"], rfq_id=rfq_id, evaluated_on=ev.date(), technical_score=round(tech,1), commercial_score=round(com,1), total_score=round(r["_tot"],1), evaluation_weights="40% technical / 60% commercial"))
    rank = sorted(rows, key=lambda r: -r["_tot"])
    for i, r in enumerate(rank): r["rank"] = i+1
    winners = []
    split = award_split or [1.0]
    order = rank if rng.random() > .05 or len(rank) == 1 else [rank[1], rank[0]]+rank[2:]       # 5% override: not the top-ranked bid
    override = order[0] is not rank[0]
    for j, sh in enumerate(split[:len(order)]):
        r = order[j]; aid = f"AWD-{len(AWD)+1:05d}"
        AWD.append(dict(award_id=aid, rfq_id=rfq_id, bid_id=r["bid_id"], supplier_id=r["supplier_id"], award_date=(ev+int(rng.integers(1, 5))*DAY).date(), material_id=mid, awarded_share=sh, awarded_unit_price_fc=r["unit_price_fc"],
            currency=r["currency"], awarded_landed_unit_price_pkr=r["landed_unit_price_pkr"], estimated_unit_price_pkr=round(ref, 4), override_of_top_bid=int(override and j == 0),
            override_reason=("Urgent delivery need" if rng.random() < .5 else "Technical preference of user department") if (override and j == 0) else ""))
        winners.append((r["supplier_id"], sh, r["unit_price_fc"], r["landed_unit_price_pkr"], aid, r["quoted_lead_time_days"]))
    for r in rows: r.pop("_tot"); BIDS.append(r)
    RFQ.append(dict(rfq_id=rfq_id, rfq_type=kind, material_id=mid, site_id=site, pr_line_id=pr_line_id or "", issue_date=issue.date(), close_date=close.date(), evaluation_date=ev.date(), suppliers_invited=len(bidders)+int(rng.integers(0, 2)),
                    bids_received=len(bidders), estimated_qty=round(qty, 2), uom=MMi.loc[mid,"uom"], status="AWARDED"))
    return winners
SPLIT = {"PKG_001":[.55,.30,.15], "CH-prill conditioner":[.70,.30]}
for y in (2024, 2025):
    for mid, grp in SP.MAT_GROUP.items():
        if grp in ("GAS","UTIL") or mid.startswith("CT-"): continue
        bidders = [s for s in SUP.index if SUP.loc[s,"group"] == grp and not (s == "SUP-B04" and y == 2024)]
        yq = sum(PROD.get((f"{y}-{m:02d}", s), 0)*per_t[s].get(mid, 0) for m in range(1, 13) for s in ("P1","P2","P3")) if mid in per_t["P1"] else 0
        if mid.startswith("LB-"): yq = {"LB-TUR":90_000,"LB-CMP":60_000,"LB-GRS":15_000}[mid]
        win = run_rfq(f"RFQ-C{y}-{mid}", mid, yq, bidders, D(f"{y-1}-11-20"), "ANNUAL_RATE_CONTRACT", "HO", award_split=SPLIT.get(mid))
        for sid, sh, pfc, lpk, aid, lt in win:
            th = round(yq*sh*.8, 0); disc = .025 if mid in ("PKG_001","CH-prill conditioner") else (.015 if mid.startswith("CH-WT") else 0)
            CON.append(dict(contract_id=f"CON-{y}-{mid}-{sid[-3:]}", supplier_id=sid, material_id=mid, contract_type="RATE_CONTRACT", award_id=aid, valid_from=f"{y}-01-01", valid_to=f"{y}-12-31", currency=SUP.loc[sid,"currency"],
                            agreed_unit_price_fc=pfc, agreed_share=sh, committed_annual_qty=round(yq*sh, 0), uom=MMi.loc[mid,"uom"], volume_discount_threshold_qty=th if disc else "", volume_discount_pct=disc, payment_terms_days=int(SUP.loc[sid,"terms_days"]),
                            incoterm="DAP plant" if SUP.loc[sid,"local"] else "CFR Karachi", lead_time_days=lt, status="EXPIRED" if y == 2024 else "ACTIVE"))
    for sid, mid, sites in (("SUP-G01","RM_001",["P1"]),("SUP-G02","RM_001",["P2","P3"]),("SUP-U01","UT-OTH",["P1"]),("SUP-U02","UT-OTH",["P2","P3"])):
        CON.append(dict(contract_id=f"CON-{y}-{mid}-{sid[-3:]}", supplier_id=sid, material_id=mid, contract_type="REGULATED_SUPPLY", sites="|".join(sites), award_id="", valid_from=f"{y}-01-01", valid_to=f"{y}-12-31", currency="PKR", agreed_unit_price_fc=MMi.loc[mid,"std_unit_price"],
                        agreed_share=1.0, committed_annual_qty="", uom=MMi.loc[mid,"uom"], volume_discount_threshold_qty="", volume_discount_pct=0, payment_terms_days=15, incoterm="Pipeline/grid", lead_time_days=1, status="EXPIRED" if y == 2024 else "ACTIVE"))
CONdf = pd.DataFrame(CON)
def contracts_for(mid, date): y = pd.Timestamp(date).year; return CONdf[(CONdf.material_id == mid) & (CONdf.valid_from == f"{y}-01-01")]
# ---------- demand lines (one per future PO line) ----------
L = []      # dicts: site, dept, mid, qty, issue (tentative), method, supplier, contract, priority, source, equipment, award
def add(**k): L.append(k)
TAR = {"P1":"2024-03","P2":"2024-10","P3":"2025-02"}       # SYNTHETIC turnaround months
for m in ML:
    first = pd.Period(m).start_time
    for s in ("P1","P2","P3"):
        p = PROD[(m, s)]; need = first
        for mid in ("PKG_001","PKG_003","CH-prill conditioner","CH-WT1","CH-WT2","CH-WT3","CH-WT4","LB-TUR","LB-CMP","LB-GRS","RM_001","UT-OTH") + (("CH-MDEA","CH-AFM") if int(m[5:]) % 3 == 1 else ()):
            if mid == "RM_001": q = p*per_t[s]["RM_001-UT"]+p*per_t[s]["RM_001-NH3"]; mult = 1
            elif mid in ("CH-MDEA","CH-AFM"): q = sum(PROD[(str(pd.Period(m)+k), s)]*per_t[s][mid] for k in range(3) if (str(pd.Period(m)+k), s) in PROD); mult = 1
            elif mid.startswith("LB-"): q = {"LB-TUR":3_600,"LB-CMP":2_500,"LB-GRS":600}[mid]*rng.uniform(.6, 1.4)/1; mult = 1
            else: q = p*per_t[s][mid]; mult = 1
            q *= rng.normal(1, .02) if mid not in ("RM_001","UT-OTH") else 1
            con = contracts_for(mid, need); con = con[con.sites.isna() | con.sites.astype(str).str.contains(s)]
            for r in con.itertuples():
                qq = q*r.agreed_share; off = mid not in ("RM_001","UT-OTH") and rng.random() < .03     # spot buy outside the contract
                sid = r.supplier_id
                if off:
                    alts = [x for x in SUP.index if SUP.loc[x,"group"] == SP.MAT_GROUP[mid] and x != sid]; sid = rng.choice(alts) if alts else sid
                lead = int(r.lead_time_days) if not pd.isna(r.lead_time_days) else 7
                issue = need-(lead+int(rng.integers(3, 12)))*DAY if mid not in ("RM_001","UT-OTH") else first
                need_l = need+20*DAY if mid in ("PKG_001","CH-prill conditioner","PKG_003","CH-WT4") else need     # multi-drop lines: last delivery by the 3rd week
                add(site=s, dept="BAG" if mid.startswith("PK") else ("MAINT" if mid.startswith("LB") else "PROD"), mid=mid, qty=qq, issue=issue, need=need_l, method="SPOT_PURCHASE" if off else ("REGULATED_CALL_OFF" if mid in ("RM_001","UT-OTH") else "CONTRACT_CALL_OFF"),
                    supplier=sid, contract=None if off else r.contract_id, priority="ROUTINE", source="MRP (BOM x production plan)", equipment="", award=None if off else r.award_id, period=m)
# catalysts: bought once before each plant's turnaround (international competitive bidding)
CHARGE = {"CT-REF":24_000,"CT-HTS":60_000,"CT-LTS":45_000,"CT-SYN":40_000}
for s, tm in TAR.items():
    for mid, kg in CHARGE.items():
        need = pd.Period(tm).start_time; issue = need-int(MMi.loc[mid,"std_lead_time_days"]+40)*DAY
        if issue < D(c.START): issue = D(c.START)+int(rng.integers(0, 10))*DAY
        add(site=s, dept="PROD", mid=mid, qty=kg*rng.uniform(.9, 1.1), issue=issue, need=need, method="COMPETITIVE_RFQ", supplier=None, contract=None, priority="PLANNED", source="Turnaround catalyst change", equipment=f"EQ-{s}-{'R103' if mid == 'CT-SYN' else 'H101'}", award=None, period=None)
n_fixed = len(L); n_serv = 1_100; n_mro = c.N_PO_LINES-n_fixed-n_serv
spares = MM[MM.category.isin(["MRO_SPARES","GENERAL_MRO"])].material_id.tolist()   # lubricants are bought on rate contracts
w = np.array([(3 if MMi.loc[x,"criticality"] == "C" else 2 if MMi.loc[x,"criticality"] == "B" else 1)*(1.6 if x.startswith("GN") else 1) for x in spares], float); w /= w.sum()
span = (D(c.END)-D(c.START)).days
def tar_weight(s, d):  # more maintenance buying in the 4 months before a turnaround
    t0 = pd.Period(TAR[s]).start_time; return 2.5 if pd.Timedelta(0) <= t0-d <= pd.Timedelta(days=120) else 1.0
def sample_date(s):
    while True:
        d = D(c.START)+int(rng.integers(0, span+1))*DAY
        if rng.random() < tar_weight(s, d)/2.5: return d
for i in range(n_mro):
    s = rng.choice(["P1","P2","P3"], p=[.42,.33,.25]); mid = rng.choice(spares, p=w); r = MMi.loc[mid]; d = sample_date(s)
    pr_ = r.std_unit_price_pkr; q = max(1, int(round(rng.lognormal(math.log(max(1, 250_000/pr_)), .6)))) if pr_ < 250_000 else int(rng.choice([1,1,1,2,2,3]))
    if r.uom == "metre": q = int(rng.integers(20, 200))
    if r.uom == "kg": q = int(rng.integers(50, 1500))
    brk = rng.random() < .12; crit = r.criticality
    eq = f"EQ-{s}-{r.equipment_class}" if isinstance(r.equipment_class, str) and r.equipment_class else ""
    if brk: method = "EMERGENCY"
    elif r.sourcing_type == "SINGLE_SOURCE_OEM": method = "SINGLE_SOURCE_OEM"
    elif q*pr_ >= c.RFQ_THRESHOLD_PKR: method = "COMPETITIVE_RFQ"
    else: method = "DIRECT_QUOTE"
    add(site=s, dept="MAINT" if not mid.startswith("GN-05") else "HSE", mid=mid, qty=q, issue=d, need=None, method=method, supplier=None, contract=None, priority="BREAKDOWN" if brk else ("URGENT" if rng.random() < .15 else "ROUTINE"),
        source="Breakdown work order" if brk else ("Preventive maintenance plan" if rng.random() < .7 else "Spares stock replenishment"), equipment=eq, award=None, period=None)
svc = MM[MM.material_type == "OUTSOURCED_SERVICE"].material_id.tolist()
for i in range(n_serv):
    s = rng.choice(["P1","P2","P3","HO"], p=[.36,.28,.24,.12]); mid = rng.choice(svc, p=[.22,.14,.16,.18,.14,.08,.08]) if s != "HO" else "SV-IT"; d = sample_date(s if s != "HO" else "P1")
    q = int(rng.integers(20, 400)) if MMi.loc[mid,"uom"] == "man-day" else (1 if mid != "SV-IT" else 1)
    method = "COMPETITIVE_RFQ" if q*MMi.loc[mid,"std_unit_price"] >= 1_000_000 and len(SP.SERVICE_GROUP[mid]) > 1 else "DIRECT_QUOTE"
    add(site=s, dept="MAINT" if s != "HO" else "TECH", mid=mid, qty=q, issue=d, need=None, method=method, supplier=None, contract=None, priority="ROUTINE", source="Service request", equipment="", award=None, period=None)
assert len(L) == c.N_PO_LINES, len(L)
# ---------- sourcing for non-contract lines ----------
def group_suppliers(mid, method):
    r = MMi.loc[mid]
    if mid.startswith("SV-"): return SP.SERVICE_GROUP[mid]
    if mid.startswith("CT-"): return ["SUP-K01","SUP-K02","SUP-K03"]
    if mid.startswith("GN-"): return [x for x in SUP.index if SUP.loc[x,"group"] == "GEN"] if r.import_flag == 0 else ["SUP-O04","SUP-O06"]
    eqc = r.equipment_class
    if method in ("SINGLE_SOURCE_OEM",): return [next(x for x in SUP.index if SUP.loc[x,"group"] == SP.OEM[eqc])]
    if r.import_flag: return [next(x for x in SUP.index if SUP.loc[x,"group"] == SP.OEM[eqc]), "SUP-O06"] if SP.OEM[eqc] != "OEM_R" else ["SUP-O06","SUP-O03"]
    return [x for x in SUP.index if SUP.loc[x,"group"] == SP.LOCAL[eqc]]
rf = 0
for k, x in enumerate(L):
    if x["supplier"] is not None: continue
    cand = group_suppliers(x["mid"], x["method"])
    if x["method"] == "COMPETITIVE_RFQ" and len(cand) >= 2:
        rf += 1; win = run_rfq(f"RFQ-{rf:05d}", x["mid"], x["qty"], cand, x["issue"]-int(rng.integers(25, 45))*DAY, "SPOT_RFQ", x["site"], pr_line_id=f"__{k}")
        x.update(supplier=win[0][0], award=win[0][4], lt_q=win[0][5], price_fc=win[0][2])
    else:
        if x["method"] == "COMPETITIVE_RFQ": x["method"] = "SINGLE_SOURCE_OEM" if MMi.loc[x["mid"],"import_flag"] else "DIRECT_QUOTE"
        x["supplier"] = cand[0] if x["method"] in ("SINGLE_SOURCE_OEM",) or len(cand) == 1 else rng.choice(cand)
# ---------- PR / PO structures ----------
def lead_days(x):
    if "lt_q" in x: return int(x["lt_q"])
    base = MMi.loc[x["mid"],"std_lead_time_days"] if x["mid"] not in ("RM_001","UT-OTH") else 30
    if SUP.loc[x["supplier"],"local"] == 0 and MMi.loc[x["mid"],"import_flag"] == 0: base += 20
    if x["method"] == "EMERGENCY": base = max(2, base*.5)
    return int(max(1, base*rng.uniform(.85, 1.2)))
MULTI = ("PKG_001","CH-prill conditioner","PKG_003","CH-WT4")
for x in L:
    x["lt"] = lead_days(x)
    if x["mid"] == "PKG_001": n = int(rng.integers(3, 6))
    elif x["mid"] in ("CH-prill conditioner","PKG_003","CH-WT4"): n = int(rng.integers(1, 4))
    elif not (x["mid"].startswith("SV-") or x["mid"] in ("RM_001","UT-OTH","LB-TUR","LB-CMP","LB-GRS")) and rng.random() < .12: n = 2
    else: n = 1
    x["nparts"] = n; x["gap"] = int(28/n) if x["mid"] in MULTI else 10
df = pd.DataFrame(L); df["k"] = range(len(df))
df["week"] = df.issue.dt.to_period("W").astype(str); df["mon"] = df.issue.dt.to_period("M").astype(str)
df["hkey"] = np.where(df.method.isin(["CONTRACT_CALL_OFF","REGULATED_CALL_OFF","SPOT_PURCHASE"]), df.site+"|"+df.supplier+"|"+df.mon+"|"+df.method,
             np.where(df.method == "EMERGENCY", "E"+df.k.astype(str), df.site+"|"+df.supplier+"|"+df.week+"|"+df.method))
df = df.sort_values(["issue","hkey","k"]).reset_index(drop=True)
hk = {h: i+1 for i, h in enumerate(dict.fromkeys(df.hkey))}; df["po_id"] = df.hkey.map(lambda h: f"PO-{hk[h]:06d}")
df["po_line_no"] = df.groupby("po_id").cumcount()+1
df = df[df.po_line_no <= 8].copy() if (df.groupby("po_id").size() > 8).any() and False else df
hissue = df.groupby("po_id").issue.min(); df["issue"] = df.po_id.map(hissue)
df.loc[df.issue < D(c.START), "issue"] = D(c.START)
df["po_line_id"] = df.po_id+"-"+df.po_line_no.astype(str).str.zfill(2)
# prices
def unit_price(x):
    mid, sid, cur = x.mid, x.supplier, SUP.loc[x.supplier,"currency"]
    if x.contract and isinstance(x.contract, str):
        cp = CONdf.set_index("contract_id").loc[x.contract,"agreed_unit_price_fc"]
        if x.method == "REGULATED_CALL_OFF": return cp, cp
        return cp*(1+(rng.uniform(.01, .06) if rng.random() < .04 else 0)), cp
    if isinstance(getattr(x, "price_fc", None), float) and not np.isnan(x.price_fc): return x.price_fc, None
    p = quote_pkr(mid, sid, x.issue)*rng.lognormal(0, .06)
    if x.method == "EMERGENCY": p *= rng.uniform(1.10, 1.30)
    if x.method == "SPOT_PURCHASE": p *= rng.uniform(1.04, 1.15)
    if SUP.loc[sid,"local"] == 0: p /= 1.08
    return p/fx(cur, x.issue), None
pp = [unit_price(r) for r in df.itertuples()]; df["unit_price_fc"] = [round(a, 4) for a, _ in pp]; df["contract_price_fc"] = [b for _, b in pp]
df["currency"] = df.supplier.map(SUP.currency); df["fx_po"] = [round(fx(cu, d), 4) for cu, d in zip(df.currency, df.issue)]
df["unit_price_pkr"] = df.unit_price_fc*df.fx_po*np.where(df.supplier.map(SUP.local) == 0, 1.08, 1.0)   # landed basis for import lines
UOM_INT = {"bag","each","man-day","job","month"}
df["uom"] = df.mid.map(MMi.uom); df["qty"] = [round(q) if u in UOM_INT else round(q, 2) for q, u in zip(df.qty, df.uom)]
df.loc[df.mid == "PKG_001", "qty"] = (df.loc[df.mid == "PKG_001","qty"]/1000).round()*1000
df["std_price_pkr"] = [ref_pkr(m, f"{d.year}-01-01") for m, d in zip(df.mid, df.issue)]
reg = df.method == "REGULATED_CALL_OFF"
AEST = {a["award_id"]: a["estimated_unit_price_pkr"] for a in AWD}
df["pr_est_price_pkr"] = df.std_price_pkr*drift_series(df)*rng.lognormal(.02, .05, len(df))
has_award = df.award.notna() & df.award.isin(AEST.keys())
df.loc[has_award, "pr_est_price_pkr"] = df.loc[has_award, "award"].map(AEST)*np.where(df.loc[has_award, "method"] == "CONTRACT_CALL_OFF", drift_series(df[has_award])/drift_series(df[has_award], jan=True), 1.0)
df.loc[reg, "pr_est_price_pkr"] = df.loc[reg, "std_price_pkr"]
df["promised"] = df.issue+(df["lt"]+(df.nparts-1)*df.gap)*DAY            # line promise = last scheduled delivery
reg = df.method == "REGULATED_CALL_OFF"
df.loc[reg, "promised"] = df.loc[reg, "issue"].dt.to_period("M").dt.end_time.dt.normalize(); df.loc[reg, "lt"] = (df.loc[reg, "promised"]-df.loc[reg, "issue"]).dt.days
df.loc[df.need.isna(), "need"] = df.issue+(df["lt"]+rng.integers(-12, 25, len(df)))*DAY
df.loc[df.method == "EMERGENCY", "need"] = df.issue+(np.maximum(1, df["lt"]-rng.integers(2, 12, len(df))))*DAY
df["line_value_fc"] = df.qty*df.unit_price_fc; df["line_value_pkr"] = df.qty*df.unit_price_pkr
# ---------- PR, approvals, RFQ dates ----------
PRH, PRL, PRA, POH, POA = [], [], [], [], []; PRK, PAPP = {}, {}
def levels(v): return next(l for lim, l in c.APPROVAL_LIMITS if v <= lim)
ROLES = {1:"Section head",2:"Plant manager",3:"General manager, procurement"}
rfqmap = {r["pr_line_id"]: r for r in RFQ if r["pr_line_id"]}
prn = 0
for po, g in df.groupby("po_id", sort=False):
    issue = g.issue.iloc[0]; v = g.line_value_pkr.sum(); lv = levels(v); t = issue-int(rng.integers(0, 2))*DAY; hist = []
    for l in range(lv, 0, -1):
        dt = t; t = t-int(max(0, rng.gamma(1.5, 1.2 if v < 5e6 else 2.0)))*DAY; hist.append((l, t, dt))
    created = t-int(rng.integers(0, 2))*DAY
    for l, sub, dec in sorted(hist):
        POA.append(dict(po_approval_id=f"{po}-A{l}", po_id=po, approval_level=l, approver_role=ROLES[l], submitted_on=sub.date(), decided_on=dec.date(), decision="APPROVED", comment="" if rng.random() > .08 else "Approved after clarification on price"))
    sid = g.supplier.iloc[0]
    POH.append(dict(po_id=po, supplier_id=sid, site_id=g.site.iloc[0], buyer_id=f"BUY-{int(rng.integers(1, 13)):02d}", po_type={"CONTRACT_CALL_OFF":"CALL_OFF","REGULATED_CALL_OFF":"CALL_OFF"}.get(g.method.iloc[0], "STANDARD"), sourcing_method=g.method.iloc[0],
        created_on=created.date(), approved_on=hist[0][2].date() if hist else created.date(), issued_on=issue.date(), currency=g.currency.iloc[0], fx_rate_at_po=g.fx_po.iloc[0], payment_terms_days=int(SUP.loc[sid,"terms_days"]),
        incoterm="DAP plant" if SUP.loc[sid,"local"] else "CFR Karachi", approval_levels=lv, header_value_fc=round(g.line_value_fc.sum(), 2), header_value_pkr=round(v, 2)))
    for r in g.itertuples():
        # PR: one PR line per PO line; direct-material splits share one PR line per site-material-month
        key = f"{r.site}|{r.mid}|{r.period}" if r.method == "CONTRACT_CALL_OFF" and r.period else None
        PRK[r.Index] = key or f"K{r.k}"; PAPP[r.Index] = created-int(rng.integers(1, 4))*DAY
df["pr_key"] = pd.Series(PRK); df["pr_approved"] = pd.to_datetime(pd.Series(PAPP))
# realign spot-RFQ dates so they sit between PR approval and PO creation
created_on = pd.DataFrame(POH).set_index("po_id").created_on
BY = {}; [BY.setdefault(("b", b["rfq_id"]), []).append(b) for b in BIDS]; [BY.setdefault(("e", e["rfq_id"]), []).append(e) for e in EVAL]; [BY.setdefault(("a", a["rfq_id"]), []).append(a) for a in AWD]
kidx = pd.Series(df.index, index=df.k)
for r in RFQ:
    if not r["pr_line_id"]: continue
    k = int(r["pr_line_id"][2:]); ix = kidx[k]; row = df.loc[ix]; cr = pd.Timestamp(created_on[row.po_id])
    span_ = (pd.Timestamp(r["evaluation_date"])-pd.Timestamp(r["issue_date"])).days+4
    new_issue = cr-span_*DAY; shift = new_issue-pd.Timestamp(r["issue_date"])
    for f in ("issue_date","close_date","evaluation_date"): r[f] = (pd.Timestamp(r[f])+shift).date()
    for b in BY.get(("b", r["rfq_id"]), []): b["bid_date"] = (pd.Timestamp(b["bid_date"])+shift).date()
    for e in BY.get(("e", r["rfq_id"]), []): e["evaluated_on"] = (pd.Timestamp(e["evaluated_on"])+shift).date()
    for a in BY.get(("a", r["rfq_id"]), []): a["award_date"] = min(pd.Timestamp(a["award_date"])+shift, cr).date()
    df.loc[ix, "pr_approved"] = new_issue-int(rng.integers(1, 5))*DAY
    r["pr_line_id"] = f"PRL-{k}"
prmap = {}
for key, g in df.groupby("pr_key", sort=False):
    prn += 1; prl = f"PRL-{prn:06d}"; prmap[key] = prl
    appr = g.pr_approved.min(); v = (g.qty*g.pr_est_price_pkr).sum(); lv = levels(v); t = appr; hist = []
    for l in range(lv, 0, -1):
        dt = t; t = t-int(max(0, rng.gamma(1.4, 1.5)))*DAY; hist.append((l, t, dt))
    created = t-int(rng.integers(0, 3))*DAY; r0 = g.iloc[0]
    PRL.append(dict(pr_line_id=prl, pr_id=None, line_no=1, material_id=r0.mid, bom_id=f"BOM_UREA50_V1{r0.site}" if r0.mid in per_t.get(r0.site, {}) or r0.mid == "RM_001" else "", bom_version="1.1" if (r0.mid in per_t.get(r0.site, {}) or r0.mid == "RM_001") else "",
        component_id={"RM_001":"RM_001-NH3|RM_001-UT"}.get(r0.mid, r0.mid) if (r0.mid in per_t.get(r0.site, {}) or r0.mid == "RM_001") else "", requested_qty=round(g.qty.sum(), 2), uom=r0.uom, estimated_unit_price_pkr=round(g.pr_est_price_pkr.mean(), 4),
        required_by=g.need.min().date(), demand_source=r0.source, priority=r0.priority, equipment_id=r0.equipment, work_order_id=f"WO-{prn:06d}" if r0.equipment else "", line_status="CONVERTED_TO_PO",
        _site=r0.site, _dept=r0.dept, _created=created, _appr=appr, _hist=hist))
df["pr_line_id"] = df.pr_key.map(prmap)
for r in RFQ:
    if r["pr_line_id"].startswith("PRL-") and not r["pr_line_id"][4:].startswith("0"):
        k = int(r["pr_line_id"][4:]); r["pr_line_id"] = df.loc[kidx[k], "pr_line_id"]
# extra PR lines that never became POs (rejected, cancelled, still waiting): 4%
for i in range(int(.04*len(PRL))):
    prn += 1; src = PRL[int(rng.integers(0, len(PRL)))]; st = rng.choice(["REJECTED","CANCELLED","AWAITING_SOURCING"], p=[.35,.25,.40]); cr = D(c.START)+int(rng.integers(0, span))*DAY
    if st == "AWAITING_SOURCING": cr = SNAP-int(rng.integers(3, 40))*DAY
    PRL.append({**src, "pr_line_id": f"PRL-{prn:06d}", "line_status": st, "requested_qty": src["requested_qty"], "required_by": (cr+30*DAY).date(), "_created": cr, "_appr": cr+int(rng.integers(1, 6))*DAY,
                "_hist": [(1, cr, cr+int(rng.integers(1, 6))*DAY)], "work_order_id": ""})
# PR headers: group PR lines by site, department and creation week
prl = pd.DataFrame(PRL); prl["wk"] = prl._created.dt.to_period("W").astype(str)
prl["hk"] = prl._site+"|"+prl._dept+"|"+prl.wk
for j, (h, g) in enumerate(prl.groupby("hk", sort=True)):
    pid = f"PR-{j+1:06d}"; prl.loc[g.index, "pr_id"] = pid; prl.loc[g.index, "line_no"] = range(1, len(g)+1)
    cr = g._created.min(); PRH.append(dict(pr_id=pid, site_id=g._site.iloc[0], department_id=g._dept.iloc[0], requester_id=f"EMP-{int(rng.integers(1, 160)):04d}", created_on=cr.date(), header_required_by=min(g.required_by),
        priority="BREAKDOWN" if (g.priority == "BREAKDOWN").any() else ("URGENT" if (g.priority == "URGENT").any() else "ROUTINE"), lines=len(g)))
    for r in g.to_dict("records"):
        for l, sub, dec in sorted(r["_hist"]):
            sub = max(sub, cr); dec = max(dec, sub)
            rej = r["line_status"] == "REJECTED" and l == max(x[0] for x in r["_hist"])
            PRA.append(dict(pr_approval_id=f"{r['pr_line_id']}-A{l}", pr_id=pid, pr_line_id=r["pr_line_id"], approval_level=l, approver_role=ROLES[l], submitted_on=sub.date(), decided_on=dec.date(), decision="REJECTED" if rej else "APPROVED",
                            comment="Budget not available this quarter" if rej else ""))
prl["created_on"] = prl._created.dt.date
# ---------- deliveries, GRN, inspection, NCR ----------
ASN, GRH, GRL, QI, NCR, COM = [], [], [], [], [], []
DEFECT = {"PACKAGING":["Bag fabric GSM below specification; seams split during filling","PE liner thinner than 25 micron; liner punctured on the bagging line","Print misregistered; brand and batch text unreadable"],
          "CHEMICALS":["Formaldehyde content outside the 59-61% specification","Drums received with damaged seals and moisture ingress","Certificate of analysis missing for the batch"],
          "CATALYST":["Pellet crush strength below datasheet value","Fines above 1% in sieve test"],"LUBRICANTS":["Viscosity at 40 C outside grade limits","Water content above 200 ppm"],
          "MRO_SPARES":["Dimensional mismatch with drawing; part will not fit","Wrong material grade supplied (SS304 instead of SS316)","Surface cracks found by dye-penetrant test","Missing test certificate and traceability marking"],
          "GENERAL_MRO":["Quantity short against packing list","Item damaged in transit"]}
RESP = ["Supplier accepted the defect and will replace the material","Supplier disputes the test method and asked for a joint inspection","Supplier traced the cause to a raw-material lot and quarantined it","Supplier offered a price credit instead of replacement"]
CA = ["Supplier added an outgoing inspection step and shares test certificates before dispatch","Supplier changed its raw-material source and requalified the product","Supplier retrained its operators and updated the work instruction","Packaging changed to prevent transit damage"]
grn_n = asn_n = qi_n = ncr_n = com_n = 0; RECV = {}
def deliver(r, qty, ship_promise, tag=""):
    """One shipment: ASN (goods), GRN, inspection, NCR. Returns accepted, rejected, pending, grn_line_id or None."""
    global grn_n, asn_n, qi_n, ncr_n, com_n
    sid = r.supplier; imp = SUP.loc[sid,"local"] == 0; svc = r.mid.startswith("SV-") or r.mid in ("RM_001","UT-OTH")
    late = rng.random() > SUP.loc[sid,"on_time_prob"]**(1/(1.0 if r.method != "EMERGENCY" else 1.5))
    delay = int(rng.gamma(1.6, SUP.loc[sid,"delay_mean_days"]*(1.8 if imp else 1))) + 1 if late else -int(rng.integers(0, 3))
    arrive = ship_promise+delay*DAY
    if r.mid in ("RM_001","UT-OTH"): arrive = pd.Period(r.issue, "M").end_time.normalize()
    if arrive > SNAP: return None
    asn = ""
    if not svc:
        asn_n += 1; asn = f"ASN-{asn_n:06d}"; ship = arrive-int((rng.integers(18, 35) if imp else rng.integers(1, 4)))*DAY
        ASN.append(dict(asn_id=asn, po_line_id=r.po_line_id, supplier_id=sid, ship_date=ship.date(), shipped_qty=qty, mode="Sea" if imp else "Road", carrier=f"CARRIER-{int(rng.integers(1, 9)):02d}",
                        port_arrival_date=(arrive-int(rng.integers(3, 9))*DAY).date() if imp else "", eta_site=(ship_promise).date(), bill_of_lading=f"BL-{asn_n:06d}" if imp else ""))
    grn_n += 1; gid = f"GRN-{grn_n:06d}"; glid = f"{gid}-01"
    GRH.append(dict(grn_id=gid, site_id=r.site, supplier_id=sid, received_on=arrive.date(), asn_id=asn, receipt_type="SERVICE_ENTRY" if r.mid.startswith("SV-") else ("METER_READING" if r.mid in ("RM_001","UT-OTH") else "GOODS_RECEIPT"), store_keeper=f"EMP-{int(rng.integers(160, 190)):04d}"))
    pend = (not svc) and (SNAP-arrive).days < 4
    acc = rej = 0.0; pq = 0.0; status = "ACCEPTED"
    if pend: pq = qty; status = "PENDING_INSPECTION"
    elif svc: acc = qty
    else:
        bad = rng.random() < SUP.loc[sid,"defect_rate"]*(1.5 if r.method == "EMERGENCY" else 1)
        if bad:
            frac = rng.uniform(.02, .10) if r.uom in ("bag","kg","litre","metre") else 1.0
            rej = round(qty*frac) if r.uom in UOM_INT else round(qty*frac, 2); rej = max(rej, 1 if r.uom in UOM_INT else .01); acc = qty-rej; status = "PARTLY_REJECTED" if acc > 0 else "REJECTED"
        else: acc = qty
    GRL.append(dict(grn_line_id=glid, grn_id=gid, po_line_id=r.po_line_id, material_id=r.mid, received_qty=qty, accepted_qty=round(acc, 2), rejected_qty=round(rej, 2), pending_inspection_qty=round(pq, 2), uom=r.uom, received_on=arrive.date(), inspection_status=status))
    if not svc:
        qi_n += 1; qid = f"QI-{qi_n:06d}"
        QI.append(dict(inspection_id=qid, grn_line_id=glid, inspected_on="" if pend else (arrive+int(rng.integers(0, 4))*DAY).date(), sample_size=min(qty, 125 if r.uom == "bag" else max(1, int(qty*.2)) if r.uom in UOM_INT else 3), defects_found=0 if not rej else int(rng.integers(1, 20)),
                       result="PENDING" if pend else ("FAIL" if rej else "PASS"), inspector_id=f"QC-{int(rng.integers(1, 15)):02d}", method="AQL sampling" if r.uom == "bag" else ("Lab test" if MMi.loc[r.mid,"category"] in ("CHEMICALS","CATALYST","LUBRICANTS") else "Visual and dimensional")))
        if rej:
            ncr_n += 1; nid = f"NCR-{ncr_n:05d}"; raised = arrive+int(rng.integers(0, 4))*DAY; inf = raised+int(rng.choice([0,1,1,2,3,6,10]))*DAY; ack = inf+int(rng.integers(0, 5))*DAY
            rsp = ack+int(rng.gamma(2, 4))*DAY; res = rsp+int(rng.gamma(2, 9))*DAY; cat = MMi.loc[r.mid,"category"]
            ok = lambda d: d <= SNAP
            NCR.append(dict(ncr_id=nid, inspection_id=qid, grn_line_id=glid, po_line_id=r.po_line_id, supplier_id=sid, material_id=r.mid, severity="CRITICAL" if MMi.loc[r.mid,"criticality"] == "A" and rej == qty else ("MAJOR" if rej/qty > .05 or rej == qty else "MINOR"),
                defect_narrative=rng.choice(DEFECT.get(cat, DEFECT["GENERAL_MRO"])), affected_qty=rej, raised_on=raised.date(), supplier_informed_on=inf.date() if ok(inf) else "", supplier_acknowledged_on=ack.date() if ok(ack) else "",
                supplier_response_on=rsp.date() if ok(rsp) else "", supplier_response=rng.choice(RESP) if ok(rsp) else "", corrective_action=rng.choice(CA) if ok(res) else "", resolved_on=res.date() if ok(res) else "",
                status="CLOSED" if ok(res) else ("SUPPLIER_RESPONDED" if ok(rsp) else ("ACKNOWLEDGED" if ok(ack) else "OPEN")), disposition="REPLACE" if rng.random() < .5 else "CREDIT"))
            for kind, d_, txt in (("NCR notification", inf, "Buyer sent the NCR with photos and the inspection report"),("Supplier acknowledgement", ack, "Supplier acknowledged receipt of the NCR"),("Supplier response", rsp, NCR[-1]["supplier_response"]),("NCR closure", res, "Buyer closed the NCR after verifying the corrective action")):
                if ok(d_): com_n += 1; COM.append(dict(communication_id=f"COM-{com_n:06d}", supplier_id=sid, ncr_id=nid, po_line_id=r.po_line_id, sent_on=d_.date(), direction="OUTBOUND" if kind in ("NCR notification","NCR closure") else "INBOUND", channel=rng.choice(["Email","Supplier portal","Phone"]), topic=kind, summary=txt))
            if NCR[-1]["disposition"] == "REPLACE" and ok(rsp+10*DAY): RECV.setdefault(r.po_line_id, []).append(("REPLACE", rej, rsp+int(rng.integers(5, 20))*DAY))
    if delay > 7:
        com_n += 1; COM.append(dict(communication_id=f"COM-{com_n:06d}", supplier_id=sid, ncr_id="", po_line_id=r.po_line_id, sent_on=(ship_promise+3*DAY).date(), direction="OUTBOUND", channel="Email", topic="Expediting", summary="Buyer chased a late delivery and asked for a revised date"))
    return acc, rej, pq, glid
df["status"] = "OPEN"; cancel = rng.random(len(df)) < .008
recv_rows = []
for r in df.itertuples():
    if cancel[r.Index] and r.method not in ("REGULATED_CALL_OFF",): df.loc[r.Index, "status"] = "CANCELLED"; continue
    n = int(r.nparts)
    if r.uom in UOM_INT and r.qty < n: n = 1
    parts = np.diff(np.round(np.linspace(0, r.qty, n+1), 0 if r.uom in UOM_INT else 2)); tot_acc = 0
    for j, q in enumerate(parts):
        prom = r.promised-(n-1-j)*int(r.gap)*DAY
        out = deliver(r, float(q), max(prom, r.issue+DAY))
        if out: recv_rows.append((r.po_line_id, out))
    for kind, q, d_ in RECV.get(r.po_line_id, []):
        if d_ <= SNAP:
            rr = r._replace(method="REPLACEMENT"); out = deliver(rr, float(q), d_)
GRLdf = pd.DataFrame(GRL)
g = GRLdf.groupby("po_line_id")[["received_qty","accepted_qty","rejected_qty","pending_inspection_qty"]].sum()
df = df.join(g, on="po_line_id"); df[["received_qty","accepted_qty","rejected_qty","pending_inspection_qty"]] = df[["received_qty","accepted_qty","rejected_qty","pending_inspection_qty"]].fillna(0)
good = df.accepted_qty+df.pending_inspection_qty
df.loc[df.status != "CANCELLED", "status"] = np.where(good[df.status != "CANCELLED"] >= df.qty[df.status != "CANCELLED"]-1e-6, "CLOSED_RECEIVED", np.where(df.received_qty[df.status != "CANCELLED"] > 0, "PARTLY_RECEIVED", "OPEN"))
# ---------- invoices, three-way match, notes ----------
INH, INL, EXC, NOTE = [], [], [], []
cum = {}
GRLdf = GRLdf.merge(pd.DataFrame(GRH)[["grn_id","supplier_id","site_id"]], on="grn_id").merge(df[["po_line_id","po_id","mid","unit_price_fc","currency","contract","method","fx_po","qty"]], on="po_line_id")
GRLdf["rmon"] = pd.to_datetime(GRLdf.received_on).dt.to_period("M").astype(str)
GRLdf["ikey"] = np.where(GRLdf.method.isin(["CONTRACT_CALL_OFF","REGULATED_CALL_OFF"]), GRLdf.supplier_id+"|"+GRLdf.site_id+"|"+GRLdf.rmon, GRLdf.grn_id)
CONi = CONdf.set_index("contract_id"); inn = ex_n = nt_n = 0; credited = {}
for key, gg in GRLdf.sort_values(["received_on","grn_line_id"]).groupby("ikey", sort=False):
    sid = gg.supplier_id.iloc[0]; imp = SUP.loc[sid,"local"] == 0; last = pd.Timestamp(gg.received_on.max())
    idate = (pd.Period(last, "M").end_time.normalize() if gg.method.iloc[0] in ("CONTRACT_CALL_OFF","REGULATED_CALL_OFF") else last+int(rng.integers(0, 8))*DAY)
    if imp: idate = last-int(rng.integers(20, 30))*DAY
    if (gg.method.iloc[0] in ("CONTRACT_CALL_OFF","REGULATED_CALL_OFF") and idate > SNAP) or (not imp and rng.random() < .25 and (SNAP-last).days < 20) or idate > SNAP: continue
    inn += 1; iid = f"INV-{inn:06d}"; cur = gg.currency.iloc[0]; fxi = fx(cur, idate); lines = []
    tax = 0.0 if imp else (c.PST_SERVICES if gg.mid.iloc[0].startswith("SV-") else c.GST_GOODS)
    for j, r in enumerate(gg.itertuples()):
        billed = r.received_qty if (rng.random() < .5 or r.rejected_qty == 0) else r.accepted_qty+r.pending_inspection_qty
        bp = r.unit_price_fc*(1+rng.uniform(.01, .08)) if (rng.random() < .03 and r.method != "REGULATED_CALL_OFF") else r.unit_price_fc
        ent = 0.0
        if isinstance(r.contract, str) and CONi.loc[r.contract,"volume_discount_pct"]:
            y = r.received_on.year if hasattr(r.received_on, "year") else int(str(r.received_on)[:4]); ck = (r.contract,)
            cum[ck] = cum.get(ck, 0)+r.accepted_qty
            if cum[ck] > float(CONi.loc[r.contract,"volume_discount_threshold_qty"]): ent = float(CONi.loc[r.contract,"volume_discount_pct"])
        real = ent if (ent == 0 or rng.random() < .70) else 0.0
        net = billed*bp*(1-real)
        ilid = f"{iid}-{j+1:02d}"; lines.append(net)
        INL.append(dict(invoice_line_id=ilid, invoice_id=iid, po_line_id=r.po_line_id, grn_line_id=r.grn_line_id, material_id=r.mid, billed_qty=billed, billed_unit_price_fc=round(bp, 4), po_unit_price_fc=r.unit_price_fc,
            agreed_discount_pct=ent, realised_discount_pct=real, line_net_fc=round(net, 2), tax_rate=tax, tax_fc=round(net*tax, 2), line_gross_fc=round(net*(1+tax), 2)))
        ex = []
        if billed > r.accepted_qty+r.pending_inspection_qty+1e-6: ex.append(("QTY_BILLED_ABOVE_ACCEPTED", (billed-r.accepted_qty-r.pending_inspection_qty)*bp*(1-real)))
        if bp > r.unit_price_fc*1.005: ex.append(("PRICE_ABOVE_PO", billed*(bp-r.unit_price_fc)*(1-real)))
        if real < ent: ex.append(("DISCOUNT_NOT_APPLIED", billed*bp*(ent-real)))
        if r.pending_inspection_qty > 0: ex.append(("AWAITING_INSPECTION", 0.0))
        for typ, amt in ex:
            ex_n += 1; caught = typ == "AWAITING_INSPECTION" or rng.random() < (.92 if typ != "DISCOUNT_NOT_APPLIED" else .60)
            res_d = idate+int(rng.integers(5, 40))*DAY
            outcome = "OPEN" if (not caught or res_d > SNAP) else rng.choice(["CREDIT_NOTE","SUPPLIER_REVISED_INVOICE","ACCEPTED_BY_BUYER"], p=[.65,.20,.15])
            if typ == "AWAITING_INSPECTION": outcome = "OPEN"
            if caught or typ == "AWAITING_INSPECTION":
                EXC.append(dict(exception_id=f"EXC-{ex_n:06d}", invoice_line_id=ilid, invoice_id=iid, po_line_id=r.po_line_id, exception_type=typ, variance_fc=round(amt, 2), currency=cur, detected_on=(idate+int(rng.integers(1, 6))*DAY).date(),
                                resolution=outcome, resolved_on=res_d.date() if outcome != "OPEN" else "", payment_blocked=int(outcome == "OPEN" or outcome in ("CREDIT_NOTE","SUPPLIER_REVISED_INVOICE"))))
                room = net*(1+tax)-credited.get(ilid, 0)                 # credits on a line can never exceed its value
                if outcome in ("CREDIT_NOTE","SUPPLIER_REVISED_INVOICE") and amt > 0 and room > 0.01:
                    cn = round(min(amt*(1+tax), room), 2); credited[ilid] = credited.get(ilid, 0)+cn
                    nt_n += 1; NOTE.append(dict(note_id=f"CDN-{nt_n:06d}", note_type="CREDIT", invoice_id=iid, invoice_line_id=ilid, po_line_id=r.po_line_id, supplier_id=sid, reason=typ, amount_fc=cn, currency=cur, issued_on=res_d.date()))
        if imp and rng.random() < .06:
            nt_n += 1; NOTE.append(dict(note_id=f"CDN-{nt_n:06d}", note_type="DEBIT", invoice_id=iid, invoice_line_id=ilid, po_line_id=r.po_line_id, supplier_id=sid, reason="PORT_DEMURRAGE_RECHARGED", amount_fc=round(net*rng.uniform(.005, .02), 2), currency=cur, issued_on=(idate+int(rng.integers(20, 50))*DAY).date() if idate+50*DAY < SNAP else idate.date()))
    tot = sum(lines); INH.append(dict(invoice_id=iid, supplier_id=sid, supplier_invoice_no=f"{sid[-3:]}/{inn:06d}", site_id=gg.site_id.iloc[0], invoice_date=idate.date(), received_on=(idate+int(rng.integers(1, 9))*DAY).date(), currency=cur, fx_rate_at_invoice=round(fxi, 4),
        net_fc=round(tot, 2), tax_fc=round(tot*tax, 2), gross_fc=round(tot*(1+tax), 2), payment_terms_days=int(SUP.loc[sid,"terms_days"]) if not imp else 0, due_date=(idate+(int(SUP.loc[sid,"terms_days"]) if not imp else 0)*DAY).date(),
        payment_instrument="Letter of credit at sight" if imp else "Bank transfer"))
INHdf, INLdf, EXCdf, NOTEdf = pd.DataFrame(INH), pd.DataFrame(INL), pd.DataFrame(EXC), pd.DataFrame(NOTE)
# ---------- payments ----------
PAYH, PAYA = [], []; pa_n = 0
blocked = EXCdf[EXCdf.payment_blocked == 1].groupby("invoice_id").resolved_on.apply(lambda s: "OPEN" if (s == "").any() else max(s)).to_dict() if len(EXCdf) else {}
nadj = NOTEdf.assign(sg=np.where(NOTEdf.note_type == "CREDIT", -1, 1)*NOTEdf.amount_fc).groupby("invoice_id").sg.sum().to_dict()
plan = []
for r in INHdf.itertuples():
    due = pd.Timestamp(r.due_date); payable = r.gross_fc+nadj.get(r.invoice_id, 0)
    b = blocked.get(r.invoice_id)
    if b == "OPEN" or payable <= 0.01: continue          # still blocked, or fully settled by credit notes
    base = max(due, pd.Timestamp(b)+int(rng.integers(3, 12))*DAY) if b else due
    u = rng.random(); pdte = base+(int(rng.integers(-8, 0)) if u < .10 else int(rng.integers(0, 4)) if u < .70 else int(rng.integers(4, 46)))*DAY
    if r.payment_instrument.startswith("Letter"): pdte = pd.Timestamp(r.invoice_date)+int(rng.integers(0, 5))*DAY
    if r.supplier_id in ("SUP-G01","SUP-G02","SUP-U01","SUP-U02"): pdte = due+int(rng.integers(-2, 2))*DAY          # utilities are paid on schedule
    pdte = max(pdte, pd.Timestamp(r.received_on))
    pdte = pdte+((3-pdte.weekday()) % 7)*DAY                                # weekly payment run on Thursday
    parts = [1.0] if rng.random() > .06 else [rng.uniform(.4, .7)]
    if len(parts) == 1 and parts[0] == 1.0: plan.append((r.supplier_id, pdte, r.invoice_id, payable, r.currency))
    else:
        plan.append((r.supplier_id, pdte, r.invoice_id, payable*parts[0], r.currency)); d2 = pdte+int(rng.integers(14, 60))*DAY; d2 = d2+((3-d2.weekday()) % 7)*DAY
        plan.append((r.supplier_id, d2, r.invoice_id, payable*(1-parts[0]), r.currency))
plan = [p for p in plan if p[1] <= SNAP]
pl = pd.DataFrame(plan, columns=["sid","d","inv","amt","cur"]).sort_values(["d","sid","inv"])
for j, ((sid, d_), gg) in enumerate(pl.groupby(["sid","d"], sort=False)):
    pid = f"PAY-{j+1:06d}"; fxp = fx(gg.cur.iloc[0], d_); tot = 0
    for r in gg.itertuples():
        pa_n += 1; amt = round(r.amt, 2); tot += amt
        PAYA.append(dict(allocation_id=f"PAL-{pa_n:06d}", payment_id=pid, invoice_id=r.inv, amount_fc=amt, currency=r.cur, fx_rate_at_payment=round(fxp, 4), amount_pkr=round(amt*fxp, 2)))
    PAYH.append(dict(payment_id=pid, supplier_id=sid, payment_date=d_.date(), method="LC settlement" if SUP.loc[sid,"local"] == 0 else "Bank transfer", currency=gg.cur.iloc[0], amount_fc=round(tot, 2), fx_rate=round(fxp, 4), amount_pkr=round(tot*fxp, 2), payment_run=f"RUN-{d_.strftime('%Y%m%d')}"))
# ---------- write tables ----------
site_rows = [dict(site_id=s, site_name=v[0], location=v[1], site_type=v[2], department_id=d, department_name=n_, cost_centre=f"CC-{s}-{d}", provenance="REAL sites (EFERT briefing, NFDC); departments and cost centres ASSUMED") for s, v in c.SITES.items() for d, n_ in c.DEPTS.items()]
save(pd.DataFrame(site_rows), "company_sites_departments.csv")
save(B.assign(provenance=B.provenance_tag).drop(columns=["extended_cost_PKR_per_parent"], errors="ignore"), "product_bom.csv")
mmx = MM.merge(EQM.groupby("equipment_class").equipment_name.first().rename("equipment_class_name"), left_on="equipment_class", right_index=True, how="left")
save(mmx, "materials_machines.csv")
sup = SUP.reset_index().rename(columns={"group":"supplier_group","local":"local_flag"}); sup["annual_capacity"] = sup.annual_capacity.astype("Int64")
sup["qualification_status"] = np.where(sup.risk == "HIGH", "CONDITIONAL", "APPROVED"); sup["provenance"] = "SYNTHETIC (fictional supplier; parameters ASSUMED)"
save(sup.rename(columns={"on_time_prob":"target_on_time_prob","defect_rate":"base_defect_rate","price_idx":"price_index","delay_mean_days":"typical_delay_days"}), "supplier_master.csv")
save(CONdf, "contracts_price_agreements.csv")
prh = pd.DataFrame(PRH); save(prh, "pr_headers.csv")
save(prl.drop(columns=[x for x in prl.columns if x.startswith("_")]+["wk","hk"]), "pr_lines.csv"); save(pd.DataFrame(PRA), "pr_approvals.csv")
save(pd.DataFrame(RFQ), "rfq_events.csv"); save(pd.DataFrame(BIDS), "supplier_bids.csv"); save(pd.DataFrame(EVAL), "bid_evaluations.csv"); save(pd.DataFrame(AWD), "sourcing_awards.csv")
save(pd.DataFrame(POH), "po_headers.csv")
pol = df.rename(columns={"mid":"material_id","supplier":"supplier_id","site":"site_id","qty":"ordered_qty","contract":"contract_id","award":"award_id","need":"required_by","promised":"promised_date","method":"sourcing_method","lt":"promised_lead_time_days"})
pol["bom_id"] = [f"BOM_UREA50_V1{s}" if (m in per_t.get(s, {}) or m == "RM_001") else "" for s, m in zip(pol.site_id, pol.material_id)]; pol["bom_version"] = np.where(pol.bom_id != "", "1.1", "")
pol["equipment_id"] = pol.equipment.fillna(""); pol["line_status"] = pol.status
for col in ("required_by","promised_date"): pol[col] = pd.to_datetime(pol[col]).dt.date
POL = pol[["po_line_id","po_id","po_line_no","pr_line_id","material_id","bom_id","bom_version","equipment_id","site_id","supplier_id","sourcing_method","contract_id","award_id","ordered_qty","uom","currency","unit_price_fc","contract_price_fc","fx_po",
           "unit_price_pkr","std_price_pkr","pr_est_price_pkr","line_value_fc","line_value_pkr","promised_lead_time_days","required_by","promised_date","priority","line_status"]].rename(columns={"fx_po":"fx_rate_at_po","unit_price_pkr":"unit_price_landed_pkr","std_price_pkr":"standard_price_pkr","pr_est_price_pkr":"pr_estimated_price_pkr"})
POL[["unit_price_landed_pkr","standard_price_pkr","pr_estimated_price_pkr","line_value_fc","line_value_pkr"]] = POL[["unit_price_landed_pkr","standard_price_pkr","pr_estimated_price_pkr","line_value_fc","line_value_pkr"]].round(2)
save(POL, "po_lines.csv"); save(pd.DataFrame(POA), "po_approval_history.csv"); save(pd.DataFrame(ASN), "shipments_asn.csv")
save(pd.DataFrame(GRH), "grn_headers.csv"); save(pd.DataFrame(GRL), "grn_lines.csv"); save(pd.DataFrame(QI), "quality_inspections.csv"); save(pd.DataFrame(NCR), "ncr_cases.csv"); save(pd.DataFrame(COM), "supplier_communications.csv")
save(INHdf, "invoice_headers.csv"); save(INLdf, "invoice_lines.csv"); save(EXCdf, "three_way_match_exceptions.csv"); save(NOTEdf, "credit_debit_notes.csv"); save(pd.DataFrame(PAYH), "payment_headers.csv"); save(pd.DataFrame(PAYA), "payment_allocations.csv")
pd.DataFrame([dict(month=m, USD_PKR=round(FXM[m]["USD"], 4), EUR_PKR=round(FXM[m]["EUR"], 4), CNY_PKR=round(FXM[m]["CNY"], 4), provenance="SYNTHETIC path averaging the REAL ~280 PKR/USD anchor") for m in ML]).to_csv(c.DATA/"fx_rates_monthly.csv", index=False)
import build_fact; build_fact.main()
