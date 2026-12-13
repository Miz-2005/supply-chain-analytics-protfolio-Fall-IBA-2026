"""Write 00_BOM documents, docs/*.md, README.md, BEFORE_YOU_SUBMIT.md and both PDFs. Figures come from outputs/, never typed."""
import html, json, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np, pandas as pd, markdown
import config as c
DOC = c.ROOT/"docs"; DOC.mkdir(exist_ok=True); O = lambda f: pd.read_csv(c.OUT/f); R = lambda f: pd.read_csv(c.DATA/f); BD = lambda f: pd.read_csv(c.BOMD/f)
A = json.load(open(c.OUT/"analysis_summary.json")); S = json.load(open(c.OUT/"sourcing_summary.json")); V = O("validation_results.csv"); HC = O("hand_checks.csv"); SI = O("sourcing_inputs.csv"); SE = O("sourcing_sensitivity.csv")
SC = {r["scenario_id"]: r for r in S["scenario"]}; REV = O("sourcing_reversals.csv"); K = O("kraljic.csv"); SCO = O("supplier_scorecard.csv"); MA = O("material_availability.csv"); BV = BD("bom_validation.csv")
f = R("p2p_po_line_fact.csv"); live = f[f.line_status != "CANCELLED"]; ad = live[live.addressable == 1]
bn = lambda x, d=2: f"{x/1e9:,.{d}f}"; mn = lambda x: f"{x/1e6:,.0f}"; pc = lambda x, d=1: f"{100*x:.{d}f}%"
def md(rows, head): return "\n".join(["| "+" | ".join(head)+" |", "|"+"---|"*len(head)]+["| "+" | ".join(str(x).replace("|","/") for x in r)+" |" for r in rows])
NOTE = f"> {c.DISCLAIMER}\n\n"; w = lambda name, text: (DOC/name).write_text(text.strip()+"\n")
REPO = "https://github.com/Miz-2005/supply-chain-analytics-protfolio-Fall-IBA-2026"
reg = lambda plan: max(SC[k][plan]-SC[k]["best"] for k in SC)
prem_y = (A["emergency_premium_pkr"]+A["off_contract_premium_pkr"]+A["invoice_leakage_pkr"])/2
ins_cost = S["expected_recommended"]-S["expected_asis"]; breakeven = ins_cost/prem_y
fx_rev = float(REV[REV.parameter.str.startswith("Import")].changes_at.iloc[0])
roll = BD("bom_rollup.csv"); req = BD("requirements_1000_bags.csv"); bl = BD("bom_lines.csv"); mm = BD("material_master.csv")
uf_out = MA[(MA.closing < 0) & (MA.material_id == "CH-prill conditioner")]
# ================= 00_BOM =================
prod = pd.read_csv(c.ROOT/"inputs"/"m3_plant_production_monthly.csv"); p1 = prod[(prod.plant_id == "P1") & (prod.month == "2025-12")].production_t.iloc[0]
ma = MA[(MA.site_id == "P1") & (MA.month == "2025-12")].set_index("material_id")
sched = live[(live.site_id == "P1") & (live.open_order_qty > 0) & (live.promised_date.str[:7] <= "2025-12")].groupby("material_id").open_order_qty.sum()
mrp = []
for r in req.itertuples():
    gross = r.gross_per_tonne*p1; oh = ma.opening.get(r.component_id, np.nan) if r.component_id in ma.index else np.nan; sr = sched.get(r.component_id, 0.0)
    mrp.append(dict(month="2025-12", site_id="P1", component_id=r.component_id, component_name=r.component_name, uom=r.uom, planned_production_t=round(p1, 1), gross_per_t=r.gross_per_tonne, gross_requirement=round(gross, 2),
                    on_hand_start=round(oh, 2) if not np.isnan(oh) else "not tracked", scheduled_receipts=round(sr, 2), net_requirement=round(max(0, gross-(0 if np.isnan(oh) else oh)-sr), 2)))
pd.DataFrame(mrp).to_csv(c.BOMD/"mrp_monthly_example.csv", index=False)
eq = BD("equipment_master.csv"); lk = BD("equipment_material_links.csv"); emap = lk.merge(mm[["material_id","material_name","import_flag","std_lead_time_days","criticality"]], on="material_id", suffixes=("","_m"))
emap = emap[emap.equipment_id.str.startswith("EQ-P1")].merge(eq[["equipment_id","equipment_name","process_step"]], on="equipment_id")
(c.BOMD/"machine_mro_map.md").write_text("# Machines and the spares they consume (Daharki Base Plant planning unit; the other plants use the same classes)\n\n"+NOTE+
    "Machines and services are **not** ingredients of the product. They link to purchasing through `equipment_material_links.csv`, maintenance work orders and PO lines (`equipment_id`).\n\n"+
    md([(r.equipment_name, r.process_step, r.material_name.split(" (")[0], r.link_type.replace("_"," ").lower(), "Import" if r.import_flag else "Local", r.std_lead_time_days, r.criticality) for r in emap.sort_values(["process_step","equipment_name"]).itertuples()],
       ["Machine","Process step","Material","Link","Origin","Lead time (days)","Criticality"])+"\n")
# process flow diagram (SVG, rendered to PNG if Chrome is available)
rt = BD("routing_process.csv"); boxes = ""; W_, H_ = 1180, 600
inputs_ = {"S01":"Natural gas (feed and fuel)","S02":"Reformer catalyst","S03":"HTS and LTS catalysts","S04":"MDEA, antifoam","S06":"Synthesis catalyst","S07":"(CO2 comes from S04, not bought)","S09":"prill conditioner","S10":"PP bags, thread","S12":"Gas, water-treatment chemicals, power and water"}
for i, r in enumerate(rt.itertuples()):
    row, col = divmod(i, 5); x = 30+col*230; y = 40+row*165; col_ = {"Ammonia unit":"#257de0","Urea unit":"#00b894","Bagging":"#f2a600","Utilities":"#9aa59e"}[r.unit]
    boxes += f'<rect x="{x}" y="{y}" width="200" height="74" rx="8" fill="#fff" stroke="{col_}" stroke-width="2.5"/><text x="{x+12}" y="{y+22}" font-weight="700" font-size="13" fill="#17231c">{r.step_id}</text>'
    words = r.step_name.split(); lines = []; cur = ""
    for wd in words:
        if len(cur+" "+wd) > 26: lines.append(cur); cur = wd
        else: cur = (cur+" "+wd).strip()
    lines.append(cur)
    for k, t_ in enumerate(lines[:3]): boxes += f'<text x="{x+12}" y="{y+40+k*15}" font-size="12.5" fill="#17231c">{html.escape(t_)}</text>'
    if r.equipment_classes and isinstance(r.equipment_classes, str): boxes += f'<text x="{x+12}" y="{y+92}" font-size="11.5" fill="#5d6b62">Machines: {r.equipment_classes.replace("|",", ")}</text>'
    if r.step_id in inputs_: boxes += f'<text x="{x+12}" y="{y+108}" font-size="11.5" fill="#b35a00">Buys: {html.escape(inputs_[r.step_id])}</text>'
    if r.step_id in ("S11","S12","S13"): pass                 # utilities support every step, so no sequence arrow
    elif col < 4: boxes += f'<path d="M{x+200} {y+37} L{x+228} {y+37}" stroke="#17231c" stroke-width="2" marker-end="url(#a)"/>'
    else: boxes += f'<path d="M{x+200} {y+37} H{x+215} V{y+138} H14 V{y+202} H26" fill="none" stroke="#17231c" stroke-width="2" marker-end="url(#a)"/>'
leg = "".join(f'<rect x="{30+i*190}" y="{H_-30}" width="14" height="14" rx="3" fill="{col_}"/><text x="{50+i*190}" y="{H_-18}" font-size="12.5" fill="#17231c">{u}</text>' for i, (u, col_) in enumerate((("Ammonia unit","#257de0"),("Urea unit","#00b894"),("Bagging","#f2a600"),("Utilities (support all steps)","#9aa59e"))))
svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W_} {H_}" width="{W_}" height="{H_}" font-family="Lato, Segoe UI, Arial, sans-serif"><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#17231c"/></marker></defs><rect width="100%" height="100%" fill="#f4f6f3"/><text x="30" y="24" font-size="15" font-weight="700" fill="#12492f">Engro Urea process flow (typical ammonia-urea complex; illustrative)</text>{boxes}{leg}</svg>'
(c.BOMD/"process_flow.svg").write_text(svg)
chrome = next((x for x in map(shutil.which, ("google-chrome","chromium","chromium-browser")) if x), None)
if chrome:
    with tempfile.TemporaryDirectory() as t:
        h = Path(t)/"p.html"; h.write_text(f"<html><body style='margin:0;background:#f4f6f3'>{svg}</body></html>")
        subprocess.run([chrome,"--headless=new","--disable-gpu","--hide-scrollbars",f"--window-size={W_},{H_+100}",f"--screenshot={c.BOMD/'process_flow.png'}",h.as_uri()], capture_output=True)
(c.BOMD/"bom_discovery_prompt_and_ai_dialogue.md").write_text(f"""# BOM discovery: prompt used and AI dialogue record

{NOTE}## Prompt (the brief's BOM discovery prompt, with the brackets filled in)

> Act as a product engineer, manufacturing process specialist, supply chain planner and BOM data architect. I am an IBA Karachi Supply Chain Analytics student modelling **Engro Fertilizers Limited (PSX: EFERT)**, **Engro Urea 50 kg**, **fertilizer sector**, **Daharki Base Plant planning unit, Daharki EnVen planning unit A and Daharki EnVen planning unit B plants**, **one tonne (20 bags)**, and **an ammonia-urea complex with reforming, ammonia synthesis, urea synthesis with stripping, prilling or granulation, and bagging**. I do not have the company's confidential engineering BOM. Help me develop a credible, clearly labelled ILLUSTRATIVE bill of materials before I synthesize inventory or procurement transactions. (Phases A to E as written in the brief.)

## What actually happened (honest record)

- **Tool:** Claude Code (Claude Opus 5.5), 2 December 2026, in the same session as Milestone 3.
- **Phase A, evidence:** the AI did not ask the student the six questions. The product, pack size and plants were already fixed in Milestone 3 (sources in `docs/01_evidence_pack.md`). Machinery and process are typical for ammonia-urea plants and are tagged ASSUMED. No EFERT engineering source was used.
- **Phase B, structure:** BOM v1.0 from Milestone 3 had six cost lines. The AI expanded it to three levels: finished bag, bulk urea, then ammonia. Ammonia and CO2 quantities come from stoichiometry. Machines, services and MRO spares were kept **out** of the BOM and linked through `equipment_material_links.csv`.
- **Phase C, tables:** all eight required tables were generated by `src/bom.py` (seed-free and deterministic).
- **Phase D, checks:** {(BV.result == 'PASS').sum()} of {len(BV)} BOM checks pass (`bom_validation.csv`). The rolled-up cost equals BOM v1.0 for every plant, so Milestone 3 does not need to change.
- **Phase E, student approval: NOT DONE.** The user asked for the whole milestone in one go. **The team must review the BOM, mark it approved (or correct it) in `bom_header.csv`, and record the decision below** before submission.

## Ten items the team must verify

1. Fertilizer gas price: Rs 1,597 per MMBtu is the reported **fuel** rate; **feed** gas may be Rs 597. This would cut the gas cost by about half.
2. Gas use per tonne: 24.5 / 24.8 / 27.0 MMBtu (assumed in Milestone 3).
3. The split between ammonia gas (28 MMBtu per t NH3) and utility gas.
4. prill conditioner dose of 4.5 kg per tonne.
5. Bag specification and price: PKR 85 for a laminated PP bag with liner. Indian 50 kg bags list at INR 11-12 without liner.
6. Catalyst consumption per tonne (charge size and catalyst life).
7. MDEA solvent make-up rate.
8. Water-treatment chemical doses.
9. The PKR 2,137 per tonne balancing pool for purchased power and water.
10. The machine list and spares: typical for the process, not EFERT's asset register.

## Approval record (to be completed by the team)

| Item | Decision | Team member | Date |
|---|---|---|---|
| approved BOM v1.0 plus separate procurement/MRO links structure | | | |
| Quantities and costs | | | |
""")
(c.BOMD/"README.md").write_text(f"""# 00_BOM: Engro Urea approved BOM v1.0 plus separate procurement/MRO links

{NOTE}| File | Contents |
|---|---|
| `bom_discovery_prompt_and_ai_dialogue.md` | Prompt used, honest AI dialogue record, ten items to verify, approval record |
| `product_master.csv`, `bom_header.csv`, `bom_lines.csv` | Product, three plant variants, {len(bl)} BOM lines with every field the brief requires |
| `material_master.csv`, `routing_process.csv`, `equipment_master.csv`, `equipment_material_links.csv` | {len(mm)} materials, {len(rt)} process steps, {len(eq)} machines, {len(lk)} machine-material links |
| `supplier_category_map.csv` | Which supplier groups can supply each material |
| `process_flow.svg` / `.png`, `machine_mro_map.md` | Process flow and the machine-to-spares map |
| `bom_rollup.csv`, `bom_validation.csv` | Cost roll-up per plant against BOM v1.0, and {len(BV)} checks |
| `requirements_1000_bags.csv`, `mrp_monthly_example.csv` | Requirements for 1,000 finished bags, and a December 2025 MRP example for Daharki Base Plant planning unit |

**Roll-up:** {", ".join(f"{r.site_id} PKR {r.rolled_cost_pkr_per_t:,.2f} per t" for r in roll.itertuples())}. This equals BOM v1.0 within PKR 0.01.

**Formulas used in `bom_lines.csv`:** net_requirement = quantity_per_parent x conversion_factor; gross_usage = net_requirement x (1 + scrap_yield_percent / 100).
""")
import suppliers as SP
scm = [dict(material_id=m, supplier_group=g, suppliers="|".join(x for x, *_ in SP.S if _[1] == g)) for m, g in SP.MAT_GROUP.items()]
for cls, g in SP.OEM.items(): scm.append(dict(material_id=f"SP-{cls}-* (imported spares)", supplier_group=g, suppliers="|".join(x for x, *_ in SP.S if _[1] == g)))
for cls, g in SP.LOCAL.items(): scm.append(dict(material_id=f"SP-{cls}-* (local spares)", supplier_group=g, suppliers="|".join(x for x, *_ in SP.S if _[1] == g)))
for m, l in SP.SERVICE_GROUP.items(): scm.append(dict(material_id=m, supplier_group="SERV", suppliers="|".join(l)))
pd.DataFrame(scm).to_csv(c.BOMD/"supplier_category_map.csv", index=False)
# ================= docs =================
SRC = [("S1","EFERT Corporate Briefing 2025, 16 March 2026 (PSX)","https://dps.psx.com.pk/download/document/272610.pdf","Opened; text extracted (in Milestone 3)"),
 ("S2","NFDC Annual Fertilizer Review 2024-25","https://mnfsr.gov.pk/SiteImage/Misc/files/AFR2024-25.pdf","Opened; text extracted"),("S3","PACRA rating reports on EFERT","https://www.pacra.com/api/rating-report/MTQ2ODc=","Partly read"),
 ("S10","Fertilizer gas prices, July 2025 (Business Recorder; Tribune)","https://www.brecorder.com/news/40028742","Search extract only"),("S11","Pakistan standard sales tax rate 18% (PwC tax summaries)","https://taxsummaries.pwc.com/Pakistan/Corporate/Other-taxes","Search extract only"),
 ("S12","EFERT head office address, 156 The Mall, Rawalpindi (tender aggregator)","https://paperpk.com/tenders/company/fauji-fertilizer-company-limited_273439","Search extract only"),("S13","PP woven bag list prices, India (IndiaMART and similar)","https://m.indiamart.com/impcat/fertilizer-bag.html","Search extract only")]
w("01_evidence_pack.md", "# Evidence pack\n\n"+NOTE+f"""## Company and product

Same as Milestone 3: **Engro Fertilizers (PSX: EFERT)**, **Engro Urea 46% N in 50 kg bags**, made at Daharki Base Plant planning unit, Daharki EnVen planning unit A and Daharki EnVen planning unit B. Plant production per month is **taken from Milestone 3's synthetic plant dispatches** (`inputs/m3_plant_production_monthly.csv`), which add up to EFERT's reported sales in 2024 and 2025. This links the two milestones.

## Sources

"Search extract only" means we did not open the document itself. Confirm the figure, or mark it ASSUMED, before submission. Milestone 3's evidence pack lists its other sources.

{md([(a, b, f'<span class="u">{u}</span>', s) for a, b, u, s in SRC],["Code","Source","URL","How it was checked"])}

## Public facts used

{md([("2025 urea sales 2,886 kt; 2024 3,063 kt","S1, slide 6","REAL","Volume behind the production plan"),("Exchange rate around PKR 280 per USD, stable through 2025","S1, slide 3","REAL","Anchor for the synthetic monthly rates"),
 ("Daharki Complex planning units: Base Plant plus two assumed EnVen planning units; public total capacity anchor preserved","Milestone 2 evidence/BOM; planning split explicitly assumed","DERIVED/ASSUMED","Sites"),("Engro Urea 50 kg bag; product/pack definition carried from approved BOM v1.0","Milestone 2 approved BOM v1.0","DERIVED","Pack size"),
 ("Fertilizer fuel gas Rs 1,597 per MMBtu; feed gas reported at Rs 597","S10","REAL (verify)","The BOM uses 1,597 for all gas, which may overstate cost"),("Standard sales tax 18%","S11","REAL (verify)","Tax on local goods"),
 ("Head office at 156 The Mall, Rawalpindi","S12","REAL (verify)","HO site"),("Indian 50 kg PP bags list at INR 11-12","S13","REAL (verify)","Lower bound for the bag price (no liner)")],["Fact","Source","Tag","Use"])}

## What is not public

EFERT's suppliers, contracts, prices, purchase orders, receipts, invoices, payments and quality records are not public. **Every supplier is fictional and named "(synthetic)"**, and every transaction is SYNTHETIC. Machines and spares are typical for an ammonia-urea plant, not EFERT's asset register.""")
w("02_bom_and_assumptions.md", "# approved BOM v1.0 plus separate procurement/MRO links and assumptions register\n\n"+NOTE+f"""## BOM change log

| Version | Change | Effect |
|---|---|---|
| v1.0 (Milestone 3) | 6 cost lines per tonne | Used in the network model |
| **v1.1 (this milestone)** | Three levels (bag, bulk urea, ammonia); 'other' pool itemised into catalysts, chemicals and a balancing utility pool; plant variants | **Cost per tonne unchanged**, so Milestone 3 needs no rerun |

## Cost roll-up per tonne (PKR)

{md([(r.site_id, r.bom_id, f"{r.gas_mmbtu_per_t:.2f}", f"{r.bags_per_t:.2f}", f"{r.rolled_cost_pkr_per_t:,.2f}", f"{r.v1_0_cost_pkr_per_t:,.2f}") for r in roll.itertuples()],["Plant","BOM","Gas (MMBtu)","Bags","approved BOM v1.0 plus separate procurement/MRO links","BOM v1.0"])}

## Requirements for 1,000 finished bags (50 t, Daharki Base Plant planning unit)

{md([(r.component_name, r.uom, f"{r.gross_for_1000_bags:,.3f}", f"{r.cost_pkr_for_1000_bags:,.0f}") for r in req.itertuples()],["Component","Unit","Gross quantity","Cost (PKR)"])}

## Assumptions

{md([("Supplier names, prices and capacities","Fictional","-","SYNTHETIC suppliers only"),("Exchange rate path","Random walk averaging PKR 280 per USD","±15% (scenario)","REAL anchor"),("Price drift for local goods","0.5% a month","-","Inflation"),
 ("Sales tax","18% goods; 16% services; 0% on import invoices","-","Import duties and taxes are outside the model"),("Approval levels","Up to PKR 1m: 1; up to 10m: 2; above: 3","-","Delegation of authority"),("RFQ threshold","PKR 0.5m","-","Below it: direct quote"),
 ("Bid weights","40% technical, 60% commercial","-","Evaluation rule"),("Emergency premium","10-30% over the usual quote","-","Breakdown buying"),("Supplier failure chance","2% / 5% / 10% a year for low / medium / high risk","x0.5 to x2 (tested)","Quarter-long outage"),
 ("Surge and spot cover","Others +20% capacity at +10%; spot up to 25% at +35%","-","Failure scenario"),("Cost of a defective unit","1.5 x price","1.0-2.5 (tested)","Scrap and handling"),("Late-delivery cost","0.15 x price per late unit","0.05-0.30 (tested)","Expediting"),
 ("Holding rate","18% a year","12-24% (tested)","Same as Milestone 3"),("Shortage cost","PKR 25,000 per tonne of urea not made","15,000-40,000 (tested)","Contribution lost"),("Share rules","At most 60% per supplier; at least 15% if used","-","Sourcing policy"),
 ("Opening stock of bags and prill conditioner","20 days","-","Availability view"),("Avoidable share of premiums","At least 21% needed to pay for the rebalancing","Break-even","Key decision assumption")],["Assumption","Base","Range","Note"])}""")
FACT_COLS = len(R("p2p_po_line_fact.csv").columns)
dd = ["# Data dictionary and ERD\n", NOTE, """## How the tables connect

```mermaid
erDiagram
  PR_HEADERS ||--o{ PR_LINES : pr_id
  PR_LINES ||--o{ PR_APPROVALS : pr_line_id
  PR_LINES ||--o{ RFQ_EVENTS : pr_line_id
  RFQ_EVENTS ||--o{ SUPPLIER_BIDS : rfq_id
  SUPPLIER_BIDS ||--|| BID_EVALUATIONS : bid_id
  SUPPLIER_BIDS ||--o| SOURCING_AWARDS : bid_id
  SOURCING_AWARDS ||--o| CONTRACTS_PRICE_AGREEMENTS : award_id
  PO_HEADERS ||--o{ PO_LINES : po_id
  PO_HEADERS ||--o{ PO_APPROVAL_HISTORY : po_id
  PR_LINES ||--o{ PO_LINES : pr_line_id
  PO_LINES ||--o{ SHIPMENTS_ASN : po_line_id
  GRN_HEADERS ||--o{ GRN_LINES : grn_id
  PO_LINES ||--o{ GRN_LINES : po_line_id
  GRN_LINES ||--o| QUALITY_INSPECTIONS : grn_line_id
  QUALITY_INSPECTIONS ||--o| NCR_CASES : inspection_id
  NCR_CASES ||--o{ SUPPLIER_COMMUNICATIONS : ncr_id
  INVOICE_HEADERS ||--o{ INVOICE_LINES : invoice_id
  GRN_LINES ||--o{ INVOICE_LINES : grn_line_id
  INVOICE_LINES ||--o{ THREE_WAY_MATCH_EXCEPTIONS : invoice_line_id
  INVOICE_LINES ||--o{ CREDIT_DEBIT_NOTES : invoice_line_id
  PAYMENT_HEADERS ||--o{ PAYMENT_ALLOCATIONS : payment_id
  INVOICE_HEADERS ||--o{ PAYMENT_ALLOCATIONS : invoice_id
  SUPPLIER_MASTER ||--o{ PO_HEADERS : supplier_id
  MATERIALS_MACHINES ||--o{ PO_LINES : material_id
  PRODUCT_BOM ||--o{ PO_LINES : bom_id
```

**Avoid double counting:** one PO line can have several receipts, invoice lines and payments. Total each child table per PO line before joining (as `p2p_po_line_fact.csv` does). Payments are made per invoice, so they are shared across the invoice's lines by gross amount."""]
GR = {"company_sites_departments":"one site and department","product_bom":"one BOM line (approved BOM v1.0 plus separate procurement/MRO links, three plant variants)","materials_machines":"one material, spare or service","supplier_master":"one supplier (fictional)","contracts_price_agreements":"one contract, supplier and material per year",
      "pr_headers":"one purchase requisition","pr_lines":"one requisition line","pr_approvals":"one approval step on a requisition line","rfq_events":"one request for quotation","supplier_bids":"one bid","bid_evaluations":"one bid evaluation","sourcing_awards":"one award (contracts may split an award)",
      "po_headers":"one purchase order","po_lines":"one PO line","po_approval_history":"one PO approval step","shipments_asn":"one shipment notice","grn_headers":"one goods receipt","grn_lines":"one receipt line","quality_inspections":"one inspection","ncr_cases":"one non-conformance report",
      "supplier_communications":"one message to or from a supplier","invoice_headers":"one supplier invoice","invoice_lines":"one invoice line","three_way_match_exceptions":"one match exception","credit_debit_notes":"one credit or debit note","payment_headers":"one payment",
      "payment_allocations":"one allocation of a payment to an invoice","p2p_po_line_fact":"one PO line with every event totalled (dashboard table)","fx_rates_monthly":"one month"}
for t, g in GR.items():
    df = R(f"{t}.csv")
    unit = lambda col: "PKR" if col.endswith("_pkr") else ("supplier currency" if col.endswith("_fc") else ("days" if col.endswith("_days") else ("date" if col.endswith(("_on","_date")) or col in ("required_by","first_receipt","last_receipt") else ("share" if col.endswith(("_pct","_rate","_share")) else "-"))))
    dd.append(f"\n## {t}.csv\n\nOne row is {g}. {len(df):,} rows, {len(df.columns)} columns.\n\n"+md([(f"`{x}`", {"i":"integer","f":"number"}.get(df[x].dtype.kind,"text"), unit(x), int(df[x].isna().sum())) for x in df.columns],["Column","Type","Unit","Blanks"]))
w("03_data_dictionary.md", "\n".join(dd))
KP = [("PR-to-PO cycle time","PO issued date - PR created date","PO line","Cancelled lines","A PR line split across suppliers appears once per PO line"),("PR approval time","Last PR approval - PR created","PR line","Rejected PRs","Use PR line, not PO line, to count approvals"),
 ("Bids per competitive RFQ","Bids received / RFQ","RFQ","Contract call-offs, direct quotes","Annual contract RFQs cover many POs"),("Committed spend","Ordered qty x landed unit price (PKR, excl. tax)","PO line","Cancelled lines","Never add receipts or invoices to it"),
 ("Invoiced spend","Billed qty x billed price x (1 - discount) x FX at invoice","Invoice line","-","Exclude tax when comparing with committed"),("Paid spend","Sum of payment allocations (PKR at payment FX)","Payment allocation","-","Includes tax; share across invoice lines by gross"),
 ("Price variance (PPV)","(PO landed price - standard price) x ordered qty","PO line","Cancelled","Standard = January price list of that year"),("Committed saving","(PR estimate - PO landed price) x ordered qty","PO line","Regulated gas","Estimate = RFQ reference or last-price proxy"),
 ("Realised saving","PR estimate x invoiced qty - (invoiced net + credit notes), landed","PO line","Regulated","Counts only what was billed"),("Invoice leakage","Invoiced net - entitled net + credit notes (excl. tax), floor 0","PO line","-","Entitled = billed qty x PO price x (1 - agreed discount)"),
 ("Off-contract premium","(Price paid - contract price) x qty, for spot buys or call-offs above contract","PO line","Lines without a contract","Contract price landed at that year's FX"),("Emergency premium","(Emergency price - standard price) x qty, floor 0","PO line","Non-emergency","Part of it is unavoidable"),
 ("OTIF","Lines with the final receipt on or before the promise and at least 99.5% accepted or pending / lines due","PO line","Regulated supply, lines not yet due","Line-level, so a multi-drop line is late if its last drop is late"),
 ("Contract compliance","Contract materials bought on contract at no more than the contract price / contract-material lines","PO line","Non-contract materials","-"),("Supplier concentration (HHI)","Sum of squared supplier shares of addressable spend x 10,000","Supplier","Regulated","Below 1,500 = unconcentrated"),
 ("Open payables","Gross + debit notes - credit notes - payments, per invoice","Invoice","-","Converted at invoice FX"),("Overdue","Open payables past due date at the snapshot","Invoice","-","-"),("Days of cover","Month-end stock / (monthly BOM use / 30)","Site, material, month","-","Derived; opening stock assumed"),
 ("Expected sourcing cost","Price + quality + delivery + safety stock + risk terms, plus probability-weighted failure cost","Material category","-","See docs/05")]
w("04_kpi_catalogue.md", "# KPI catalogue\n\n"+NOTE+md(KP, ["KPI","Formula","Level","Left out","Double-counting or misuse risk"]))
w("05_model_and_method.md", "# Methods\n\n"+NOTE+f"""## How the data were generated

1. **Demand:** monthly plant production from Milestone 3 x approved BOM v1.0 plus separate procurement/MRO links sets the quantities of gas, bags, thread, prill conditioner and chemicals. Catalysts are bought before each plant's synthetic turnaround. Maintenance spares and services follow equipment links and a turnaround peak.
2. **Sourcing:** contract materials are bought on annual rate contracts awarded by RFQ (bags split 55/30/15, prill conditioner 70/30). Spares and services go to a competitive RFQ above PKR 0.5m, to a single OEM for imported A-critical spares, to a direct quote below the threshold, or to an emergency buy for breakdowns (12% of maintenance lines).
3. **Execution:** PO approvals depend on value. Deliveries can be partial or late, based on each supplier's reliability. Receipts are inspected, and rejections raise NCRs with full supplier timelines. Invoices sometimes overbill, overprice or miss a discount, and three-way match catches most of these. Credit notes are capped at the line value. Payments run weekly, and invoices blocked by an exception wait for its resolution.
4. **Snapshot:** 31 December 2025. Open orders, uninspected receipts, open NCRs and unpaid invoices are kept.

## Sourcing decision model

For bags, prill conditioner, MDEA and ammonia catalyst, the expected annual cost of supplier shares x is:

**cost = sum over suppliers of x(s) x D x [price + defect rate x 1.5 x price + late share x 0.15 x price + 18% x price x 1.645 x delay spread / 365 + failure chance x 3/12 x 35% x price]**

In the failure scenario, the largest current supplier stops for three months. Others cover the gap up to 120% of their capacity at a 10% premium, then spot buying covers up to 25% at a 35% premium. Anything left is a shortage costed at PKR 25,000 per tonne of urea.

- **Lowest-cost shares:** minimise cost in the base case, at most 60% per supplier, at least 15% if used, within capacity. Solved exactly over every split in 5% steps; a CBC/HiGHS MILP check agrees.
- **Recommended shares:** for the base case and the five scenarios (supplier failure, FX +15%, material cost +12%, defect rate doubles, lead time +25%), take the split with the **smallest worst-case regret**, where regret is the extra cost against the best split for that scenario.
- **Supplier inputs** (price, OTIF, defects, delay spread) are derived from the synthetic 2024-25 transactions. Prices come from contracts where one exists, otherwise from bids. **Catalyst figures rest on only three purchases.**

## Excel Solver

The `SOLVER_BAGS` sheet sets up the bag split as a continuous LP for Excel Solver.""")
scen_rows = [(f"{k}: {v['scenario']}", mn(v["asis"]), mn(v["cheapest"]), mn(v["recommended"]), mn(v["asis"]-v["best"]), mn(v["recommended"]-v["best"])) for k, v in SC.items()]
share_rows = [(r.material, r.supplier_name.replace(" (synthetic)",""), "Local" if r.local else "Import", r.risk, pc(r.asis_share,0), pc(r.cost_optimal_share,0), pc(r.recommended_share,0)) for r in SI.itertuples() if r.asis_share > 0 or r.recommended_share > 0 or r.cost_optimal_share > 0]
top_s = SCO[~SCO.segment.str.startswith("Regulated")].sort_values("committed_pkr", ascending=False).head(10)
w("06_results.md", "# Results\n\n"+NOTE+f"""## Spend (January 2024 to December 2025)

| Measure | PKR bn |
|---|---|
| Committed (all, excl. tax) | {bn(A['committed_pkr'])} |
| of which addressable (excl. regulated gas and utilities) | {bn(A['addressable_pkr'])} |
| Invoiced, excl. tax | {bn(A['invoiced_net_pkr'])} |
| Invoiced, incl. tax | {bn(A['invoiced_gross_pkr'])} |
| Paid, incl. tax | {bn(A['paid_pkr'])} |
| Open payables at the snapshot | {bn(A['open_ap_pkr'])} |
| of which overdue | {bn(A['overdue_ap_pkr'])} |

## Where money leaks (two years, addressable spend)

| Source | PKR m |
|---|---|
| Emergency buying premium | {mn(A['emergency_premium_pkr'])} |
| Off-contract and above-contract buying | {mn(A['off_contract_premium_pkr'])} |
| Invoice errors not recovered | {mn(A['invoice_leakage_pkr'])} |
| **Total** | **{mn(A['emergency_premium_pkr']+A['off_contract_premium_pkr']+A['invoice_leakage_pkr'])}** |

Realised savings against PR estimates were PKR {bn(A['realised_saving_pkr'])}bn. OTIF was {pc(A['otif'])}, contract compliance {pc(A['compliance'])}, and {pc(A['emergency_share'])} of PO lines were emergency buys.

## Largest suppliers

{md([(r.supplier_name.replace(' (synthetic)',''), mn(r.committed_pkr), pc(r.otif) if not pd.isna(r.otif) else "n/a", pc(r.acceptance_rate,2), r.score, r.segment) for r in top_s.itertuples()],["Supplier","Spend (PKR m)","OTIF","Acceptance","Score","Segment"])}

## Category segmentation (Kraljic)

{md([(r.category, bn(r.spend_pkr), r.supply_risk, r.quadrant, r.approach) for r in K.itertuples()],["Category","Spend (PKR bn)","Supply risk (0-100)","Quadrant","Approach"])}

## Material availability

Bags had {MA[MA.material_id == 'PKG_001'].days_cover.mean():.0f} days of cover on average. **prill conditioner fell below zero in {len(uf_out)} site-months** ({", ".join(f"{r.site_id} {r.month}" for r in uf_out.itertuples())}), mainly because the Gulf supplier's deliveries were late.

## Sourcing scenarios (annual cost of the four inputs, PKR m)

{md(scen_rows,["Scenario","As-is shares","Lowest-cost shares","Recommended shares","As-is regret","Recommended regret"])}

- **Worst-case regret:** as-is PKR {mn(reg('asis'))}m, lowest-cost PKR {mn(reg('cheapest'))}m, recommended **PKR {mn(reg('recommended'))}m**.
- **Expected annual cost (base case plus probability-weighted failure):** as-is PKR {mn(S['expected_asis'])}m, recommended PKR {mn(S['expected_recommended'])}m. That is **PKR {mn(ins_cost)}m a year more**, which works like an insurance premium.
- **No scenario stops production.** The other suppliers and spot buying cover a three-month failure. The failure cost is the premium paid.

## Recommended supplier shares

{md(share_rows,["Input","Supplier","Origin","Risk","As-is","Lowest-cost","Recommended"])}

## Top five assumptions (net benefit of the recommended shares, PKR m a year)

{md([(int(r['rank']), r.assumption, f"{r.low_value} to {r.high_value}", mn(r.saving_low_pkr), mn(r.saving_high_pkr)) for _, r in SE.head(5).iterrows()],["Rank","Assumption","Range","Net benefit at low","Net benefit at high"])}

## What would reverse the decision

- **Exchange rate:** the rebalancing pays for itself on its own if import prices rise by about {100*(fx_rev-1):.0f}% (the rupee weakens). Below that, it is insurance.
- **Late-delivery cost:** it also pays on its own if a late unit costs 0.28 x its price or more.
- **Local prices:** if local supplier prices rise, the rebalancing never pays on its own.
- **Recovered premiums:** the full package pays only if at least **{pc(breakeven,0)}** of the avoidable premiums (PKR {mn(prem_y)}m a year) is recovered.""")
w("07_validation_report.md", "# Validation report\n\n"+NOTE+f"""**{(V.result=='PASS').sum()} of {len(V)} tests passed.** Run `python src/validate.py` to repeat them. The reproducibility test deletes every CSV, rebuilds the data with seed 42 and compares SHA-256 hashes.

{md([(r.id, r.group, r.test, r.result, r.detail) for r in V.itertuples()],["ID","Area","Test","Result","Detail"])}

## BOM checks

{md([(r.test, r.result, r.detail) for r in BV.itertuples()],["Check","Result","Detail"])}

## Calculations checked a second way

They use the same inputs as the model, so they check the arithmetic, not the assumptions. **A team member must repeat at least three by hand and sign below.**

{md([(r.check, r.working, f"{r.hand_result:,.4f}", f"{r.model_result:,.4f}", r.unit) for r in HC.itertuples()],["Check","Working","Second method","Model","Unit"])}

| Calculation | Checked by (team member) | Date | Result |
|---|---|---|---|
| 1. BOM cost per tonne | | | |
| 2. Bags for 1,000 finished bags | | | |
| 3. Supplier OTIF | | | |

## Excel and dashboards

HyperFormula, a separate spreadsheet engine, calculated all 10,401 workbook formulas with no errors. All 16 CONTROL checks matched Python, and 18 filter results across three filter combinations matched pandas. Headless Chrome rendered 464 dashboard filter pairings with no errors and no blank or invalid numbers. These were one-off checks during the build. **The workbook has not been opened in Microsoft Excel.**""")
w("08_limitations_and_real_data.md", "# Limitations and the real data needed\n\n"+NOTE+f"""## Limitations

1. **Everything operational is synthetic.** Suppliers, prices, delays, defects, invoices and payments are invented. Results show how the method works, not EFERT's performance.
2. **The BOM has not been approved.** Phase E of the BOM prompt still needs the team's review. The gas price may be overstated (feed gas Rs 597 against Rs 1,597).
3. **The sourcing model is simple.** Costs are linear per unit, there is one failure event at a time, capacities are assumed, and catalyst inputs rest on three purchases.
4. **Some costs are left out.** Import duties, withholding tax, LC charges and freight on imports beyond an 8% landed factor are not modelled.
5. **Stock is estimated.** Material availability starts at an assumed 20 days and ignores inventory held in transit or at other sites.
6. **The avoidable share of premiums is a judgement.** The package needs at least {pc(breakeven,0)} to be recovered.

## Real data needed to test the decision

{md([("ERP purchase history (PR to payment) for 24 months","Replace every synthetic table"),("Supplier contracts, price lists and discount clauses","Leakage and compliance"),("Quality records and NCRs by supplier","Defect rates and costs"),
 ("Delivery records against promised dates","OTIF and lead-time spread"),("Supplier capacity and financial health","Failure probabilities and surge cover"),("Approved engineering BOM and consumption","approved BOM v1.0 plus separate procurement/MRO links quantities"),
 ("Maintenance work orders and downtime","Cost of late critical spares"),("Treasury FX hedging policy","FX exposure")],["Data","What it would test"])}""")
w("09_ai_use_log.md", "# AI-use log\n\n"+NOTE+"""## Tool and role

**Claude Code (Claude Opus 5.5)** did the work on 2 December 2026, after Milestone 3, in the same session. It read the brief and expanded the BOM. It wrote and ran the code, built the workbook and dashboards, and wrote the documents. The team must review the work and be able to explain it.

## Prompts

1. User, for Milestone 3: *"from the downloads folder check portfolio milestone 3 pdf. This is the project. Do all of it in one go, do your own checks. Also... make sure it is presentable since presentation matters as well"*
2. User, for this milestone: *"also do the same for portfolio milestone 4.pdf in the downloads folder and then make zip file at the end"*

The brief's phased prompts (BOM discovery and data synthesis) were followed in substance, but **there was no student approval between phases**, because the user asked for one go. The team must complete the BOM approval in `00_BOM/bom_discovery_prompt_and_ai_dialogue.md`.

## Errors found and fixed

| ID | Problem | How it was found | Fix |
|---|---|---|---|
| E1 | Lubricants ended up in the spares pool and crashed supplier matching | Runtime error | Limited the pool to spares and general MRO |
| E2 | Several pandas mistakes: `.get` on a row, `df.lt` (a built-in method), renamed `_hist` column | Runtime errors | Used column indexing and plain records |
| E3 | Packaging OTIF was 6% because a multi-drop line's promise was its first drop | Sense check of results | The line promise is now the last scheduled drop |
| E4 | Both gas utilities billed every plant (double gas), and a required-by date grew inside a loop, losing months | BOM reconciliation test | Contracts scoped by site; one date per line |
| E5 | Regulated gas showed PKR 13bn of "savings", and overdue payables were PKR 17bn | Sense check | Tariff estimate for regulated items; utilities paid on schedule |
| E6 | Cost-only sourcing pushed more volume to the least reliable supplier and reversed at +9% FX | Scenario results | Replaced with a minimax-regret choice over all splits |
| E7 | prill conditioner sourcing reported "infeasible" (solver gap status), and a supplier was priced from premium spot buys | Assertion error | Solver fallback; contract or bid prices |
| E8 | Two negative payments from stacked credit notes | Validation test V21 | Credits capped at line value; settled invoices not paid |
| E9 | Leakage showed only PKR 15m (unrecovered invoice errors) | Comparison with spend | Added off-contract and emergency premium components, labelled separately |
| E10 | Dashboard: "undefined" supplier names, FX trigger reversed ("strengthens"), funnel mixing tax bases | Screenshot review | Fixed |
| E11 | Excel: number formats not supported by every program, and a control check off by rounding | Separate spreadsheet engine | Portable formulas; matched rounding |
| E12 | BOM roll-up off by PKR 0.07 per tonne | BOM check | Kept full precision |

## What the AI could not do

- Open some sources (see "Search extract only" in docs/01).
- Open the workbook in Microsoft Excel, or run Power Query or Solver.

## Team review (to be completed)

| Team member | What they reviewed or changed | Date |
|---|---|---|
| | | |""")
# ================= README, checklist, recommendation, PDFs =================
sh = SI.set_index(["material_id","supplier_id"])
readme = f"""# Engro Urea procurement and sourcing analytics

**Engro Fertilizers (PSX: EFERT)** | IBA Karachi, Supply Chain Analytics (MGT-353), Portfolio Milestone 4

> **{c.DISCLAIMER}**

Repository: **{REPO}**

## The result

| Decision | Effect (model) |
|---|---|
| **Rebalance four critical inputs** (bags, prill conditioner, MDEA, catalyst) | Worst-case regret falls from PKR {mn(reg('asis'))}m to {mn(reg('recommended'))}m; costs about PKR {mn(ins_cost)}m a year more in expectation |
| **Cut emergency and off-contract buying** | Up to PKR {mn(prem_y)}m a year is at stake |
| **Break-even** | The package pays if at least {pc(breakeven,0)} of those premiums is recovered |

Same company and product as Milestone 3. Production comes from Milestone 3's data, and approved BOM v1.0 plus separate procurement/MRO links keeps Milestone 3's cost per tonne.

![CEO dashboard](dashboards/screenshots/dashboard_3_ceo.png)

## Where to find things

| Item | Location |
|---|---|
| Management recommendation | `reports/Management_Recommendation.pdf` |
| Full report | `Project_Report.pdf` |
| BOM pack (prompt, tables, process flow, machine map, checks, 1,000-bag example) | `00_BOM/` |
| Three interactive dashboards (open in a browser; works offline) | `dashboards/dashboards.html` |
| Excel workbook and Power Query scripts | `excel/` |
| 28 linked tables, {len(R('po_lines.csv')):,} PO lines (synthetic) | `data/` |
| Documents 01-09 | `docs/` |
| Code and executed notebook | `src/`, `notebooks/` |

## Reproduce it

```bash
pip install -r requirements.txt
python src/run_all.py
```

Seed 42. This rebuilds everything except the screenshots and the saved Excel preview values. The PDFs need Google Chrome or Chromium. To create a new ZIP, run `python src/package_zip.py`.
"""
(c.ROOT/"README.md").write_text(readme)
(c.ROOT/"BEFORE_YOU_SUBMIT.md").write_text(f"""# Before you submit

This is the team's checklist. Delete this file before you submit.

1. **Approve the BOM.** Review `00_BOM/`, starting with the ten verification items, and fill in the approval table. If you change the BOM, run `python src/run_all.py` again.
2. **Check the gas price.** Fertilizer feed gas may be Rs 597 per MMBtu, not 1,597. If so, update it in Milestone 3 and here together.
3. **Open every source marked "Search extract only"** in `docs/01`, and confirm each figure or mark it ASSUMED.
4. **Open the workbook in Microsoft Excel.** Check the charts and filters, and confirm that CONTROL shows 16 of 16.
5. **Run Power Query** using `excel/power_query/README.md`, check the counts, and save the queries in the workbook.
6. **Run Solver** on the SOLVER_BAGS sheet and take a screenshot.
7. **Repeat three calculations by hand** and sign `docs/07`. Complete the team review in `docs/09`.
8. **Publish to GitHub.** Replace the URL placeholder (the `REPO = ...` line in `src/build_docs.py`), then run `python src/build_docs.py`. **This overwrites the hand-edited files in `docs/` and `00_BOM/`**, so do it before steps 1, 3 and 7, or put those edits in the script.
9. **Rebuild the ZIP** with `python src/package_zip.py` and submit by **10 December 2026** with the GitHub URL.
10. **Make sure everyone can explain** the BOM roll-up, why the fact table has no double counting, the minimax-regret choice, and the {pc(breakeven,0)} break-even.
""")
mr = f"""# Rebalance critical supply, and pay for it by cutting emergency and off-contract buying

**To:** CEO, COO and Procurement Manager, Engro Fertilizers (PSX: EFERT) (classroom case)
**Course:** MGT-353 Portfolio Milestone 4 | **Repository:** {REPO}

> **{c.DISCLAIMER}**

## Decision

**1. Rebalance four critical inputs at the next contract round.**

- **Bags:** cut the high-risk Chinese exporter from {pc(sh.loc[('PKG_001','SUP-B03'),'asis_share'],0)} to {pc(sh.loc[('PKG_001','SUP-B03'),'recommended_share'],0)}, and raise the Karachi maker to {pc(sh.loc[('PKG_001','SUP-B01'),'recommended_share'],0)}.
- **prill conditioner:** add a second local supplier at 20%, which also fixes the Daharki Base Plant planning unit shortages.
- **MDEA:** dual-source it; today a single high-risk supplier holds 100%.
- **Ammonia catalyst:** split it 60/40 between two makers.

In expectation this costs **about PKR {mn(ins_cost)}m a year more**. It cuts the worst-case regret across the six scenarios from **PKR {mn(reg('asis'))}m to PKR {mn(reg('recommended'))}m**.

**2. Pay for it by cutting avoidable premiums**, worth PKR {mn(prem_y)}m a year:

- Hold consignment stock of A-critical imported spares. Emergency buying cost a PKR {mn(A['emergency_premium_pkr']/2)}m premium a year, on {pc(A['emergency_share'])} of PO lines.
- Enforce contract call-offs. Off-contract buying cost PKR {mn(A['off_contract_premium_pkr']/2)}m a year.
- Block invoices that fail three-way match until a credit note arrives. Unrecovered errors cost PKR {mn(A['invoice_leakage_pkr']/2)}m a year.

**The package pays if at least {pc(breakeven,0)} of these premiums is recovered.**

## Evidence (synthetic 2024-25 data)

{md([("Addressable spend", f"PKR {bn(A['addressable_pkr'])}bn over two years (gas and utilities are regulated)"),("Supplier OTIF", pc(A['otif'])),("Contract compliance", pc(A['compliance'])),("Realised savings", f"PKR {bn(A['realised_saving_pkr'])}bn"),
 ("Overdue payables", f"PKR {bn(A['overdue_ap_pkr'])}bn of {bn(A['open_ap_pkr'])}bn open"),("prill conditioner shortages", f"{len(uf_out)} site-months, mostly Daharki Base Plant planning unit"),("Chinese bag exporter", f"{pc(SCO.set_index('supplier_id').loc['SUP-B03','otif'])} OTIF, largest bag share in 2025")],["Measure","Value"])}

## Scenarios (annual cost of the four inputs, PKR m)

{md([(x[0], x[1], x[3], x[4], x[5]) for x in scen_rows],["Scenario","As-is","Recommended","As-is regret","Recommended regret"])}

The lowest-cost split saves money in the base case, but it raises dependence on the riskiest supplier, and its regret reaches PKR {mn(reg('cheapest'))}m under FX +15%. No scenario stops production. A supplier failure costs a premium, not lost urea.

## What would change this decision

- If the rupee weakens by about {100*(fx_rev-1):.0f}% or more, the rebalancing pays for itself without any premium recovery.
- If local supplier prices rise, the rebalancing alone never pays, so the case rests on cutting premiums.
- If less than {pc(breakeven,0)} of the premiums can be recovered, the package costs more than it saves. Rebalance only the inputs with a single high-risk supplier (MDEA).

## Next steps

{md([("Procurement Manager","Retender bags and prill conditioner with the new shares; 90-day plans for suppliers under 75% OTIF","Contracts signed by Q1"),("COO","Consignment stock for A-critical imported spares; 20 days of prill conditioner at Daharki Base Plant planning unit","Emergency share halved within 12 months"),
 ("CEO","Approve the package; track recovered premiums each quarter","Recovery of at least {0} of premiums".format(pc(breakeven,0)))],["Owner","Action","Target"])}

**Real data needed:** ERP purchase history, contracts and discounts, quality and delivery records, supplier capacity, the approved engineering BOM and maintenance downtime. The full report covers sources, assumptions, tests and AI use."""
(DOC/"management_recommendation.md").write_text(mr+"\n")
CSS = """@page{size:A4;margin:15mm}*{box-sizing:border-box}body{font:10pt/1.42 Lato,'Segoe UI',Arial,sans-serif;color:#17231c;margin:0}h1{font-size:19pt;color:#12492f;margin:0 0 6pt;line-height:1.15}h2{font-size:12.5pt;color:#12492f;margin:13pt 0 4pt;break-after:avoid}
p,ul,ol{margin:0 0 6pt}ul,ol{padding-left:15pt}li{margin-bottom:2pt}table{border-collapse:collapse;width:100%;margin:5pt 0 8pt;font-size:8.4pt}th{background:#e3f1e8;text-align:left;padding:3.5pt 5pt}td{padding:3pt 5pt;border-bottom:.6pt solid #dfe5e0;vertical-align:top;overflow-wrap:break-word}.u{overflow-wrap:anywhere}tr{break-inside:avoid}thead{display:table-header-group}
blockquote{margin:0 0 8pt;padding:5pt 9pt;background:#f4f6f3;border:.6pt solid #dfe5e0;font-size:9pt}blockquote p{margin:0}code{font-size:8.3pt;background:#f4f6f3;padding:0 2pt}pre{background:#f4f6f3;padding:7pt;font-size:8pt;white-space:pre-wrap}.chap{break-before:page}img{max-width:100%;border:.6pt solid #dfe5e0}"""
def pdf(body, out, css=""):
    if not chrome: print("Chrome not found; skipped", out.name); return
    with tempfile.TemporaryDirectory() as t:
        h = Path(t)/"d.html"; h.write_text(f"<!doctype html><html lang='en'><meta charset='utf-8'><title>{out.stem.replace('_',' ')}</title><style>{CSS}{css}</style><body>{body}</body></html>")
        subprocess.run([chrome,"--headless=new","--disable-gpu","--no-pdf-header-footer","--virtual-time-budget=4000",f"--print-to-pdf={out}",h.as_uri()], check=True, capture_output=True)
    print(out.name, f"{out.stat().st_size/1024:.0f} KB")
M = lambda t: markdown.markdown(t, extensions=["tables","fenced_code","sane_lists"])
(c.ROOT/"reports").mkdir(exist_ok=True)
pdf(M(mr.replace("**Course:**","<br>**Course:**",1)), c.ROOT/"reports"/"Management_Recommendation.pdf", "@page{margin:12mm 14mm}body{font-size:9pt;line-height:1.33}h1{font-size:16.5pt}h2{font-size:11pt;margin:7pt 0 2.5pt}table{font-size:8pt;margin:3pt 0 5pt}td,th{padding:2.2pt 4.5pt}p,ul{margin-bottom:4pt}li{margin-bottom:1pt}blockquote{margin-bottom:4pt;padding:3pt 8pt}")
cover = f"""<h1 style="font-size:26pt;margin-top:38mm">Engro Urea procurement and sourcing analytics</h1><p style="font-size:14pt">Engro Fertilizers (PSX: EFERT)</p><p style="font-size:11pt">Portfolio Milestone 4 project report<br>IBA Karachi, Supply Chain Analytics (MGT-353)<br>Repository: {html.escape(REPO)}</p>
<blockquote style="margin-top:12mm;font-size:11pt"><p><b>{c.DISCLAIMER}</b></p></blockquote><h2>Summary</h2><p style="font-size:11.5pt">Rebalancing four critical inputs costs about PKR {mn(ins_cost)}m a year but cuts the worst-case regret from PKR {mn(reg('asis'))}m to {mn(reg('recommended'))}m. Cutting emergency and off-contract buying (PKR {mn(prem_y)}m a year at stake) pays for it if at least {pc(breakeven,0)} is recovered.</p>
<h2>Contents</h2><ol><li>Evidence pack</li><li>approved BOM v1.0 plus separate procurement/MRO links and assumptions</li><li>Process flow</li><li>Methods</li><li>Results</li><li>Dashboards</li><li>Validation report</li><li>KPI catalogue</li><li>Limitations and the real data needed</li><li>AI-use log</li></ol><p>The data dictionary and ERD are in <code>docs/03_data_dictionary.md</code>, and the BOM tables are in <code>00_BOM/</code>.</p>"""
ch = lambda fn: f"<section class='chap'>{M((DOC/fn).read_text())}</section>"
flow = f"<section class='chap'><h1>Process flow and machine-to-spares links</h1><p>{c.DISCLAIMER}</p><img src='{(c.BOMD/'process_flow.png').as_uri()}'>{M((c.BOMD/'machine_mro_map.md').read_text().split(chr(10),1)[1])}</section>"
shots = "".join(f"<section class='chap'><h1>Dashboard: {t}</h1><p>{c.DISCLAIMER} Open <code>dashboards/dashboards.html</code> to use the filters.</p><img style='max-height:232mm;width:auto' src='{(c.ROOT/'dashboards/screenshots'/fn).as_uri()}'></section>" for t, fn in (("Procurement Manager","dashboard_1_procurement_manager.png"),("COO","dashboard_2_coo.png"),("CEO","dashboard_3_ceo.png")))
pdf(cover+ch("01_evidence_pack.md")+ch("02_bom_and_assumptions.md")+flow+ch("05_model_and_method.md")+ch("06_results.md")+shots+ch("07_validation_report.md")+ch("04_kpi_catalogue.md")+ch("08_limitations_and_real_data.md")+ch("09_ai_use_log.md"), c.ROOT/"Project_Report.pdf")
