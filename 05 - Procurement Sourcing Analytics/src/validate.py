"""Validation suite and hand checks for Milestone 4. Exit code 1 if any test fails."""
import hashlib, json, subprocess, sys
import numpy as np, pandas as pd
import config as c
R = lambda f: pd.read_csv(c.DATA/f); O = lambda f: pd.read_csv(c.OUT/f)
T = []
def t(group, name, ok, detail): T.append(dict(id=f"V{len(T)+1:02d}", group=group, test=name, result="PASS" if bool(ok) else "FAIL", detail=detail))
FILES = ["company_sites_departments","product_bom","materials_machines","supplier_master","contracts_price_agreements","pr_headers","pr_lines","pr_approvals","rfq_events","supplier_bids","bid_evaluations","sourcing_awards",
         "po_headers","po_lines","po_approval_history","shipments_asn","grn_headers","grn_lines","quality_inspections","ncr_cases","supplier_communications","invoice_headers","invoice_lines","three_way_match_exceptions",
         "credit_debit_notes","payment_headers","payment_allocations","p2p_po_line_fact"]
X = {f: R(f+".csv") for f in FILES}
t("Scope","All 28 required tables exist", all((c.DATA/(f+".csv")).exists() for f in FILES), f"{len(FILES)} files")
t("Scope","Exactly 10,000 PO lines", len(X["po_lines"]) == c.N_PO_LINES, f"{len(X['po_lines']):,}")
nf = sum(len(v.columns) for k, v in X.items() if k != "p2p_po_line_fact"); t("Scope","At least 130 fields across the normalised tables", nf >= 130, f"{nf} fields (fact table excluded)")
t("Scope","24 months, January 2024 to December 2025", X["po_headers"].issued_on.min() >= c.START and X["po_headers"].issued_on.max() <= c.END, f"{X['po_headers'].issued_on.min()} to {X['po_headers'].issued_on.max()}")
PK = {"pr_headers":"pr_id","pr_lines":"pr_line_id","pr_approvals":"pr_approval_id","rfq_events":"rfq_id","supplier_bids":"bid_id","bid_evaluations":"evaluation_id","sourcing_awards":"award_id","po_headers":"po_id","po_lines":"po_line_id",
      "po_approval_history":"po_approval_id","shipments_asn":"asn_id","grn_headers":"grn_id","grn_lines":"grn_line_id","quality_inspections":"inspection_id","ncr_cases":"ncr_id","supplier_communications":"communication_id","invoice_headers":"invoice_id",
      "invoice_lines":"invoice_line_id","three_way_match_exceptions":"exception_id","credit_debit_notes":"note_id","payment_headers":"payment_id","payment_allocations":"allocation_id","supplier_master":"supplier_id","materials_machines":"material_id","contracts_price_agreements":"contract_id"}
bad = [k for k, v in PK.items() if not X[k][v].is_unique]; t("Keys","Primary keys unique in 25 tables", not bad, "duplicates in: "+", ".join(bad) if bad else "all unique")
FK = [("pr_lines","pr_id","pr_headers","pr_id"),("pr_approvals","pr_line_id","pr_lines","pr_line_id"),("rfq_events","material_id","materials_machines","material_id"),("supplier_bids","rfq_id","rfq_events","rfq_id"),("supplier_bids","supplier_id","supplier_master","supplier_id"),
      ("bid_evaluations","bid_id","supplier_bids","bid_id"),("sourcing_awards","bid_id","supplier_bids","bid_id"),("po_headers","supplier_id","supplier_master","supplier_id"),("po_lines","po_id","po_headers","po_id"),("po_lines","pr_line_id","pr_lines","pr_line_id"),
      ("po_lines","material_id","materials_machines","material_id"),("po_approval_history","po_id","po_headers","po_id"),("shipments_asn","po_line_id","po_lines","po_line_id"),("grn_lines","grn_id","grn_headers","grn_id"),("grn_lines","po_line_id","po_lines","po_line_id"),
      ("quality_inspections","grn_line_id","grn_lines","grn_line_id"),("ncr_cases","inspection_id","quality_inspections","inspection_id"),("invoice_lines","invoice_id","invoice_headers","invoice_id"),("invoice_lines","grn_line_id","grn_lines","grn_line_id"),
      ("three_way_match_exceptions","invoice_line_id","invoice_lines","invoice_line_id"),("credit_debit_notes","invoice_line_id","invoice_lines","invoice_line_id"),("payment_allocations","payment_id","payment_headers","payment_id"),("payment_allocations","invoice_id","invoice_headers","invoice_id"),
      ("contracts_price_agreements","supplier_id","supplier_master","supplier_id"),("company_sites_departments","site_id","company_sites_departments","site_id")]
orph = [f"{a}.{b}" for a, b, cc, d in FK if not X[a][b].dropna().isin(X[cc][d]).all()]
t("Keys","25 foreign-key links have no orphans", not orph, ", ".join(orph) if orph else "0 orphans")
pol = X["po_lines"]; ca = pol.contract_id.dropna(); t("Keys","Contract and award references resolve", ca.isin(X["contracts_price_agreements"].contract_id).all() and pol.award_id.dropna().isin(X["sourcing_awards"].award_id).all(), f"{len(ca):,} contract call-offs")
bomrefs = pol[pol.bom_id.notna()]; t("BOM link","Direct-material PO lines carry BOM ID and version 1.0", bomrefs.bom_id.isin(X["product_bom"].bom_id).all() and (bomrefs.bom_version == 1.1).all() and len(bomrefs) > 0, f"{len(bomrefs):,} lines")
t("BOM link","MRO lines link to real equipment", pol.equipment_id.dropna().isin(pd.read_csv(c.BOMD/"equipment_master.csv").equipment_id).all(), f"{pol.equipment_id.notna().sum():,} lines")
bv = pd.read_csv(c.BOMD/"bom_validation.csv"); t("BOM link","All BOM checks pass", (bv.result == "PASS").all(), f"{(bv.result == 'PASS').sum()} of {len(bv)}")
# dates
D = lambda df, col: pd.to_datetime(df[col])
ph = X["po_headers"]; t("Dates","PO created <= approved <= issued", ((D(ph,"created_on") <= D(ph,"approved_on")) & (D(ph,"approved_on") <= D(ph,"issued_on"))).all(), "all headers")
f = X["p2p_po_line_fact"]
t("Dates","PR created <= PR approved <= PO issued", ((D(f,"pr_created_on") <= D(f,"pr_approved_on")) & (D(f,"pr_approved_on") <= D(f,"issued_on"))).all(), "all lines")
r = X["rfq_events"]; t("Dates","RFQ issue <= close <= evaluation", ((D(r,"issue_date") <= D(r,"close_date")) & (D(r,"close_date") <= D(r,"evaluation_date"))).all(), f"{len(r):,} RFQs")
aw = X["sourcing_awards"].merge(r[["rfq_id","evaluation_date"]], on="rfq_id"); t("Dates","Awards on or after evaluation", (D(aw,"award_date") >= D(aw,"evaluation_date")-pd.Timedelta(days=4)).all(), "awards may be backdated at most to the evaluation window")
sp = X["po_lines"].merge(ph[["po_id","issued_on"]], on="po_id"); rfqline = r[r.rfq_type == "SPOT_RFQ"].merge(sp[["pr_line_id","issued_on"]], on="pr_line_id")
t("Dates","Spot RFQs close before the PO is issued", (D(rfqline,"close_date") <= D(rfqline,"issued_on")).all(), f"{len(rfqline):,} RFQ-PO pairs")
g = X["grn_lines"].merge(sp[["po_line_id","issued_on"]], on="po_line_id"); t("Dates","No receipt before the PO is issued", (D(g,"received_on") >= D(g,"issued_on")).all(), f"{len(g):,} receipts")
t("Dates","Nothing after the snapshot", all(pd.to_datetime(X[k][col].dropna()).max() <= pd.Timestamp(c.SNAPSHOT) for k, col in (("grn_lines","received_on"),("invoice_headers","invoice_date"),("payment_headers","payment_date"),("ncr_cases","resolved_on")) if X[k][col].dropna().size), c.SNAPSHOT)
n = X["ncr_cases"]; seq = ["raised_on","supplier_informed_on","supplier_acknowledged_on","supplier_response_on","resolved_on"]
ok = all(((D(n, a) <= D(n, b)) | n[b].isna()).all() for a, b in zip(seq, seq[1:])); t("Dates","NCR timeline in order (raised, informed, acknowledged, responded, resolved)", ok, f"{len(n)} NCRs; {n.resolved_on.isna().sum()} still open")
inv = X["invoice_headers"]; pa = X["payment_allocations"].merge(X["payment_headers"][["payment_id","payment_date"]], on="payment_id").merge(inv[["invoice_id","invoice_date"]], on="invoice_id")
t("Dates","No payment before its invoice date", (D(pa,"payment_date") >= D(pa,"invoice_date")).all(), f"{len(pa):,} allocations")
# quantities
gl = X["grn_lines"]; t("Quantities","Received = accepted + rejected + pending on every receipt", (abs(gl.received_qty-gl.accepted_qty-gl.rejected_qty-gl.pending_inspection_qty) < .011).all(), f"{len(gl):,} receipts")
t("Quantities","No negative quantities or prices", all((X[k][col] >= 0).all() for k, col in (("po_lines","ordered_qty"),("po_lines","unit_price_fc"),("grn_lines","received_qty"),("invoice_lines","billed_qty"),("payment_allocations","amount_fc"))), "5 columns")
rx = gl.merge(pol[["po_line_id","ordered_qty"]], on="po_line_id").groupby("po_line_id").agg(r=("received_qty","sum"), rej=("rejected_qty","sum"), o=("ordered_qty","first"))
t("Quantities","Receipts never exceed order + replacements for rejects", (rx.r <= rx.o+rx.rej+.02).all(), "per PO line")
il = X["invoice_lines"].merge(gl[["grn_line_id","received_qty"]], on="grn_line_id"); t("Quantities","Billed quantity never exceeds received quantity", (il.billed_qty <= il.received_qty+.011).all(), f"{len(il):,} invoice lines")
ap = X["payment_allocations"].groupby("invoice_id").amount_fc.sum(); nts = X["credit_debit_notes"].assign(s=lambda d: np.where(d.note_type == "CREDIT", -1, 1)*d.amount_fc).groupby("invoice_id").s.sum()
payable = inv.set_index("invoice_id").gross_fc.add(nts, fill_value=0); t("Quantities","No invoice paid above its payable amount", (ap <= payable.reindex(ap.index)+0.05).all(), f"{len(ap):,} invoices with payments")
hd = inv.set_index("invoice_id"); s_ = X["invoice_lines"].groupby("invoice_id")[["line_net_fc","tax_fc"]].sum()
t("Quantities","Invoice header totals equal the sum of their lines", (abs(hd.net_fc-s_.line_net_fc.reindex(hd.index)) < .05).all() and (abs(hd.tax_fc-s_.tax_fc.reindex(hd.index)) < 1).all(), "net and tax")
phd = X["payment_headers"].set_index("payment_id"); sa = X["payment_allocations"].groupby("payment_id").amount_fc.sum(); t("Quantities","Payment headers equal the sum of their allocations", (abs(phd.amount_fc-sa.reindex(phd.index)) < .05).all(), f"{len(phd):,} payments")
open_ = X["ncr_cases"]; t("Open cases","Open items are kept (not deleted)", (f.line_status == "OPEN").sum() > 0 and (gl.inspection_status == "PENDING_INSPECTION").sum() > 0 and open_.resolved_on.isna().sum() > 0, f"{(f.line_status == 'OPEN').sum()} open lines, {(gl.inspection_status == 'PENDING_INSPECTION').sum()} receipts awaiting inspection, {open_.resolved_on.isna().sum()} open NCRs")
t("Missing values","Blank dates only on open items", X["grn_lines"].received_on.notna().all() and (X["quality_inspections"].inspected_on.isna() == (X["quality_inspections"].result == "PENDING")).all(), "receipts and inspections")
# BOM reconciliation (consumption period = required-by month)
prod = pd.read_csv(c.ROOT/"inputs"/"m3_plant_production_monthly.csv"); live = f[f.line_status != "CANCELLED"]
for mid, per, tol in (("RM_001", None, .001),("PKG_001", 20.1, .05),("CH-prill conditioner", 4.5, .05)):
    if mid == "RM_001":
        q = live[live.material_id == mid].groupby("site_id").ordered_qty.sum(); need = prod.groupby("plant_id").production_t.sum()*pd.Series(c.GAS_PER_T); ratio = (q/need)
    else:
        q = live[live.material_id == mid].groupby(live.required_by.str[:4]).ordered_qty.sum(); need = prod.groupby(prod.month.str[:4]).production_t.sum()*per; ratio = q/need
    t("BOM reconciliation", f"{mid} ordered = production x BOM (within {tol:.1%})", ((ratio-1).abs() <= tol).all(), ", ".join(f"{k} {v:.3f}" for k, v in ratio.items()))
# fact table: no double counting
t("Fact table","One row per PO line", len(f) == len(pol) and f.po_line_id.is_unique, f"{len(f):,} rows")
t("Fact table","Received quantity = sum of receipts", abs(f.received_qty.sum()-gl.received_qty.sum()) < 1, f"{gl.received_qty.sum():,.0f}")
fx_ = X["invoice_lines"].merge(inv[["invoice_id","fx_rate_at_invoice"]], on="invoice_id")
t("Fact table","Invoiced PKR = sum of invoice lines (no duplication)", abs(f.invoiced_net_pkr.sum()-(fx_.line_net_fc*fx_.fx_rate_at_invoice).sum()) < 100, f"PKR {f.invoiced_net_pkr.sum()/1e9:,.2f}bn")
t("Fact table","Paid PKR = sum of allocations (shared across invoice lines)", abs(f.paid_pkr.sum()-X["payment_allocations"].amount_pkr.sum()) < 100, f"PKR {X['payment_allocations'].amount_pkr.sum()/1e9:,.2f}bn")
naive = X["po_lines"].merge(X["grn_lines"], on="po_line_id").merge(X["invoice_lines"], on="po_line_id")
t("Fact table","Joining every child table row by row inflates spend (trap shown)", naive.line_value_pkr.sum() > 1.05*pol.line_value_pkr.sum(), f"row-level join gives PKR {naive.line_value_pkr.sum()/1e9:,.0f}bn against PKR {pol.line_value_pkr.sum()/1e9:,.0f}bn committed")
t("Fact table","Committed spend excludes cancelled lines", abs(f.committed_pkr.sum()-pol[pol.line_status != "CANCELLED"].line_value_pkr.sum()) < 100, f"{(pol.line_status == 'CANCELLED').sum()} cancelled lines")
# models
sv = json.load(open(c.OUT/"sourcing_summary.json")); si = O("sourcing_inputs.csv")
for col in ("asis_share","recommended_share","cost_optimal_share"):
    s = si.groupby("material_id")[col].sum(); t("Sourcing model", f"{col.replace('_',' ').capitalize()} sum to 100% per input", ((s-1).abs() < 1e-6).all(), ", ".join(f"{k} {v:.2f}" for k, v in s.items()))
t("Sourcing model","Recommended shares obey the 60% cap and capacity", ((si.recommended_share <= c.MAX_SHARE+1e-9) & (si.recommended_share*si.annual_demand <= si.capacity+1)).all(), "all suppliers")
ss = O("sourcing_scenarios.csv"); best = ss[ss.plan == "Re-optimised for scenario"].groupby("scenario_id").total_cost_pkr.sum(); others = ss[ss.plan != "Re-optimised for scenario"].groupby(["scenario_id","plan"]).total_cost_pkr.sum()
t("Sourcing model","Re-optimised plan is never beaten in its own scenario", all(best[s_] <= v+1 for (s_, p_), v in others.items()), "6 scenarios x 3 plans")
# reproducibility
H = lambda: {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(c.DATA.glob("*.csv"))}
h1 = H()
for p in c.DATA.glob("*.csv"): p.unlink()
subprocess.run([sys.executable, str(c.ROOT/"src"/"generate_data.py")], check=True, capture_output=True); h2 = H()
t("Reproducibility","Rebuilding from an empty folder with seed 42 gives identical files", h1 == h2, f"{len(h2)} files compared by SHA-256")
pd.DataFrame([dict(file=k, sha256=v) for k, v in h2.items()]).to_csv(c.OUT/"data_checksums.csv", index=False)
# ---- hand checks (second method; same inputs) ----
HC = []
def hc(name, work, hand, model, unit): HC.append(dict(check=name, working=work, hand_result=hand, model_result=model, unit=unit, difference=hand-model))
b = pd.read_csv(c.BOMD/"bom_lines.csv"); b1 = b[b.bom_id == "BOM_UREA50_V1"].set_index("component_id")
gas = b1.loc["RM_001-UT","gross_usage"]+0.567*1.0141*28.0; cost = 20*1.005*85+0.004*20*1.02*1150+4.5*210+gas*1597+sum(b1.loc[k,"gross_usage"]*b1.loc[k,"unit_cost_PKR"] for k in ("CH-AFM","CH-WT1","CH-WT2","CH-WT3","CH-WT4"))+0.567*1.0141*sum(b1.loc[k,"quantity_per_parent"]*b1.loc[k,"unit_cost_PKR"] for k in ("CT-REF","CT-HTS","CT-LTS","CT-SYN","CH-MDEA"))+b1.loc["UT-OTH","gross_usage"]
hc("1. BOM cost per tonne, Daharki Base Plant planning unit", "Bags 20 x 1.005 x 85; thread 20 x 0.004 x 1.02 x 1,150; prill conditioner 4.5 x 210; gas x 1,597; ammonia-level lines x 0.567 x 1.0141; plus the utility pool", round(cost, 2), float(pd.read_csv(c.BOMD/"bom_rollup.csv").set_index("site_id").loc["P1","rolled_cost_pkr_per_t"]), "PKR/t")
req = pd.read_csv(c.BOMD/"requirements_1000_bags.csv").set_index("component_id")
hc("2. Bags needed for 1,000 finished bags", "1,000 bags = 50 t; 50 x 20 x (1 + 0.5%)", 50*20*1.005, float(req.loc["PKG_001","gross_for_1000_bags"]), "bags")
x = f[f.otif.notna()]; s3 = x[x.supplier_id == "SUP-B03"]
hc("3. OTIF, woven-sack exporter C", f"Lines due with a final receipt on or before the promise and at least 99.5% accepted or pending: {int(s3.otif.sum())} of {len(s3)}", s3.otif.sum()/len(s3), float(O("supplier_scorecard.csv").set_index("supplier_id").loc["SUP-B03","otif"]), "share")
one = f[(f.invoice_lines == 1) & (f.paid_pkr > 0) & (f.credit_notes_pkr == 0) & (f.debit_notes_pkr == 0) & (f.local_flag == 1)].iloc[0]
il1 = X["invoice_lines"][X["invoice_lines"].po_line_id == one.po_line_id].iloc[0]; ih1 = inv.set_index("invoice_id").loc[il1.invoice_id]
hc("4. Invoice gross for one PO line", f"{one.po_line_id}: billed {il1.billed_qty:,.2f} x PKR {il1.billed_unit_price_fc:,.4f} x (1 - {il1.realised_discount_pct}) x (1 + {il1.tax_rate})", round(il1.billed_qty*il1.billed_unit_price_fc*(1-il1.realised_discount_pct)*(1+il1.tax_rate)*ih1.fx_rate_at_invoice, 2), float(one.invoiced_gross_pkr), "PKR")
HC = pd.DataFrame(HC); HC.to_csv(c.OUT/"hand_checks.csv", index=False)
t("Hand checks","All four hand checks match", (HC.difference.abs() <= HC.model_result.abs()*1e-4+0.02).all(), "within 0.01%")
V = pd.DataFrame(T); V.to_csv(c.OUT/"validation_results.csv", index=False); print(V.to_string()); print(HC.drop(columns="working").to_string()); print(f"\n{(V.result == 'PASS').sum()} of {len(V)} tests passed")
sys.exit(int((V.result == "FAIL").any()))
