"""Excel workbook: three dashboards with dropdown filters, a CONTROL sheet (Excel vs Python), a Solver sheet and the data tables.
If outputs/excel_cached_values.json exists, its values are stored beside the formulas so file previews show numbers."""
import json
import numpy as np, pandas as pd, xlsxwriter
from xlsxwriter.utility import xl_rowcol_to_cell as rc, xl_col_to_name as cn
import config as c
OUTF = c.ROOT/"excel"/"EFERT_SonaUrea_Procurement_Model.xlsx"; CF = c.OUT/"excel_cached_values.json"; cache = json.loads(CF.read_text()) if CF.exists() else {}
wb = xlsxwriter.Workbook(str(OUTF)); G, INK, MUTE = "#12492F", "#17231C", "#5D6B62"
def F(**k): return wb.add_format({"font_name":"Calibri","font_size":11,"font_color":INK,"valign":"vcenter",**k})
f = dict(title=F(bold=1,font_size=18,font_color="#FFFFFF",bg_color=G), band=F(bg_color=G,font_color="#CFE0D6",italic=1), h=F(bold=1,font_size=13,font_color=G), th=F(bold=1,bg_color="#E3F1E8",bottom=1,text_wrap=1,align="center"),
    t=F(), wrap=F(text_wrap=1,valign="top"), lab=F(bold=1,font_color=MUTE,font_size=10), inp=F(bold=1,bg_color="#FFF4CC",border=1,align="center"), kl=F(font_color=MUTE,font_size=10,bg_color="#F4F6F3",align="center",text_wrap=1),
    i=F(num_format="#,##0"), d1=F(num_format="#,##0.0"), d2=F(num_format="#,##0.00"), p=F(num_format="0.0%"), rec=F(text_wrap=1,bg_color="#E3F1E8",valign="top",border=1,border_color="#A9CFB8"), ins=F(text_wrap=1,valign="top",border=1,border_color="#DFE5E0"),
    bad=F(bold=1,font_color="#B3261E"), good=F(bold=1,font_color="#12703F"))
KF = {k: F(bold=1,font_size=16,align="center",bg_color="#F4F6F3",num_format=v) for k, v in dict(p="0.0%",i="#,##0",d1="#,##0.0",bn='#,##0.00" bn"',m='#,##0" m"').items()}
def fx(ws, cell, formula, fmt=None):
    if isinstance(cell, tuple): cell = rc(*cell)
    ws.write_formula(cell, formula, fmt or f["t"], cache.get(f"{ws.name}!{cell}", 1 if ws.name == "FACT" else 0))
def sheet(name, title, tab=G, cols=14):
    ws = wb.add_worksheet(name); ws.hide_gridlines(2); ws.set_tab_color(tab); ws.set_column(0, cols-1, 14)
    ws.merge_range(0,0,0,cols-1,"  "+title,f["title"]); ws.merge_range(1,0,1,cols-1,"   "+c.DISCLAIMER,f["band"]); ws.set_row(0,32); ws.set_landscape(); ws.fit_to_pages(1,0); ws.set_paper(9); return ws
NAMES = {"START_HERE":"Engro Urea procurement analytics: start here","PROC_MANAGER":"Procurement Manager: where are we losing money and time?","COO":"COO: which purchasing delays put production at risk?","CEO":"CEO: what do we spend, save, and risk?",
         "CONTROL":"Control: Excel formulas against Python","SOLVER_BAGS":"Bag sourcing LP, ready for Excel Solver"}
W = {k: sheet(k, v, tab="#257DE0" if k in ("PROC_MANAGER","COO","CEO") else G) for k, v in NAMES.items()}; calc = wb.add_worksheet("CALC"); calc.set_column(0, 40, 13)
def data(name, df, prefix, formulas=None):
    ws = wb.add_worksheet(name); ws.set_tab_color("#9AA59E"); df = df.astype(object).where(df.notna(), None); k = len(df); cols = [{"header": x} for x in df.columns]+[{"header": x} for x in (formulas or {})]
    ws.add_table(0,0,k,len(cols)-1,{"name":"tbl"+prefix.upper(),"columns":cols,"style":"Table Style Light 11"}); ws.freeze_panes(1,1)
    for j, col in enumerate(df.columns): ws.write_column(1, j, df[col].tolist(), f["t"]); wb.define_name(f"{prefix}_{col}", f"={name}!${cn(j)}$2:${cn(j)}${k+1}")
    for q, (h, fn) in enumerate((formulas or {}).items()):
        j = len(df.columns)+q
        for r in range(k): fx(ws, (r+1, j), fn(r+2))
        wb.define_name(f"{prefix}_{h}", f"={name}!${cn(j)}$2:${cn(j)}${k+1}")
    ws.set_column(0, len(cols)-1, 15); return ws
R = lambda x: pd.read_csv(c.DATA/x); O = lambda x: pd.read_csv(c.OUT/x)
fa = R("p2p_po_line_fact.csv"); fa = fa[fa.line_status != "CANCELLED"].copy()
fa["otif_num"] = fa.otif.fillna(0); fa["otif_due_flag"] = fa.otif.notna().astype(int); fa["compl_num"] = fa.contract_compliant.fillna(0); fa["compl_flag"] = fa.contract_compliant.notna().astype(int)
fa["emergency_flag"] = (fa.sourcing_method == "EMERGENCY").astype(int); fa["crit_late_flag"] = (fa.critical_late_days > 0).astype(int); fa["breakdown_flag"] = (fa.priority == "BREAKDOWN").astype(int)
keep = ["po_line_id","issue_month","year","site_id","category","supplier_id","supplier_name","local_flag","sourcing_method","criticality","priority","addressable","committed_pkr","invoiced_net_pkr","invoiced_gross_pkr","paid_pkr","open_ap_pkr","overdue_ap_pkr",
        "open_order_value_pkr","ppv_pkr","committed_saving_pkr","realised_saving_pkr","leakage_pkr","off_contract_premium_pkr","emergency_premium_pkr","pr_to_po_days","po_approval_days","otif_num","otif_due_flag","compl_num","compl_flag","ncr_count","match_exceptions",
        "late_open","critical_late_days","crit_late_flag","emergency_flag","breakdown_flag"]
fa = fa[keep]; fa["origin"] = np.where(fa.local_flag == 1, "Local", "Import")
data("FACT", fa, "fa", {"visible": lambda r: f"=SUBTOTAL(103,A{r})"})
ss = O("sourcing_scenarios.csv"); ss["key"] = ss.scenario_id+"|"+ss.plan+"|"+ss.material_id; data("SOURCING_SCEN", ss, "ss")
si = O("sourcing_inputs.csv"); data("SOURCING_INPUTS", si, "si"); data("SCORECARD", O("supplier_scorecard.csv"), "sc"); data("KRALJIC", O("kraljic.csv"), "kr")
ma = O("material_availability.csv"); data("AVAILABILITY", ma, "ma"); data("SENSITIVITY", O("sourcing_sensitivity.csv"), "se")
data("BOM_LINES", pd.read_csv(c.BOMD/"bom_lines.csv"), "bl"); data("REQ_1000_BAGS", pd.read_csv(c.BOMD/"requirements_1000_bags.csv"), "rq"); data("VALIDATION", O("validation_results.csv"), "va"); data("HAND_CHECKS", O("hand_checks.csv"), "hc")
months = sorted(fa.issue_month.unique()); cats = sorted(fa.category.unique()); sites = sorted(fa.site_id.unique())
# lists for dropdowns (ranges, never comma lists)
LISTS = {"years":["All","CY2024","CY2025"],"sites":["All"]+sites,"cats":["All"]+cats,"origin":["All","Local","Import"],"crit":["All","A","B","C"],"scen":ss[["scenario_id"]].drop_duplicates().scenario_id.tolist(),"plans":["Recommended shares","Lowest-cost shares","Re-optimised for scenario"]}
for j, (k, v) in enumerate(LISTS.items()): calc.write(5, 30+j, k, f["th"]); calc.write_column(6, 30+j, v); LISTS[k] = f"=CALC!${cn(30+j)}$7:${cn(30+j)}${6+len(v)}"
def select(ws, cell, label, lst, default):
    r, k = cell; ws.write(r, k, label, f["lab"]); ws.write(r+1, k, default, f["inp"]); ws.data_validation(r+1, k, r+1, k, {"validate":"list","source":LISTS[lst]})
def kpis(ws, row, items):
    for j, (lab, formula, fmt) in enumerate(items):
        k = j*2; ws.merge_range(row,k,row,k+1,lab,f["kl"]); ws.merge_range(row+1,k,row+1,k+1,"",KF[fmt]); fx(ws,(row+1,k),formula,KF[fmt])
    ws.set_row(row, 28); ws.set_row(row+1, 30)
def chart(ws, cell, kind, title, series, fmt="General", size=(690,270), legend=False):
    ch = wb.add_chart({"type":kind})
    for nm, cat, val, col in series:
        o = {"name":nm,"categories":cat,"values":val}; o.update({"line":{"color":col,"width":2}} if kind == "line" else {"fill":{"color":col},"border":{"none":True},"gap":50,"data_labels":{"value":True,"num_format":fmt,"font":{"size":9}}}); ch.add_series(o)
    ch.set_title({"name":title,"name_font":{"size":12,"bold":True,"color":INK},"overlay":False}); ch.set_legend({"position":"bottom"} if legend else {"none":True})
    ax = {"num_format":fmt,"major_gridlines":{"visible":True,"line":{"color":"#E6EBE7"}},"line":{"none":True},"num_font":{"size":9}}; cat = {"num_font":{"size":9},"line":{"color":"#BCC8C0"}}
    if kind == "bar": ch.set_y_axis({**cat,"reverse":True}); ch.set_x_axis({**ax,"visible":False,"major_gridlines":{"visible":False}})
    else: ch.set_y_axis(ax); ch.set_x_axis(cat)
    ch.set_size({"width":size[0],"height":size[1]}); ch.set_chartarea({"border":{"color":"#DFE5E0"}}); ws.insert_chart(*cell, ch, {"x_offset":4,"y_offset":4,"description":title})
B, OR = "#257DE0", "#F47230"
# CALC: filter criteria
for r, (lab, ref) in enumerate((("PM year","PROC_MANAGER!A5"),("PM site","PROC_MANAGER!C5"),("PM category","PROC_MANAGER!E5"),("PM origin","PROC_MANAGER!G5"),("COO year","COO!A5"),("COO site","COO!C5"),("COO crit","COO!E5"))):
    calc.write(r, 0, lab); fx(calc, (r, 1), f'=IF({ref}="All","*",{ref}&"")')
PMF = "fa_visible,1,fa_year,CALC!$B$1,fa_site_id,CALC!$B$2,fa_category,CALC!$B$3,fa_origin,CALC!$B$4"; COF = "fa_visible,1,fa_year,CALC!$B$5,fa_site_id,CALC!$B$6,fa_criticality,CALC!$B$7"
calc.write_row(9, 0, ["Month","Addressable spend (PKR m)","OTIF","Emergency share"], f["th"])
for i, m in enumerate(months):
    r = 10+i; calc.write(r, 0, m); q = f"fa_issue_month,$A{r+1}"
    fx(calc,(r,1),f"=SUMIFS(fa_committed_pkr,{PMF},{q},fa_addressable,1)/1000000",f["d1"]); fx(calc,(r,2),f"=IFERROR(SUMIFS(fa_otif_num,{PMF},{q})/SUMIFS(fa_otif_due_flag,{PMF},{q}),NA())",f["p"])
    fx(calc,(r,3),f"=IFERROR(SUMIFS(fa_emergency_flag,{COF},{q})/COUNTIFS({COF},{q}),NA())",f["p"])
calc.write_row(9, 5, ["Category","Addressable spend (PKR m)","Late lines share (COO)"], f["th"])
for i, k in enumerate(cats):
    r = 10+i; calc.write(r, 5, k); fx(calc,(r,6),f'=SUMIFS(fa_committed_pkr,{PMF},fa_category,$F{r+1},fa_addressable,1)/1000000',f["d1"]); fx(calc,(r,7),f'=IFERROR(1-SUMIFS(fa_otif_num,{COF},fa_category,$F{r+1})/SUMIFS(fa_otif_due_flag,{COF},fa_category,$F{r+1}),0)',f["p"])
sups = fa[fa.addressable == 1].groupby("supplier_id").committed_pkr.sum().sort_values(ascending=False).index.tolist()
calc.write_row(9, 9, ["Supplier","Name","Spend (PKR m)","OTIF","NCRs","Invoice exceptions","Rank score"], f["th"])
for i, s in enumerate(sups):
    r = 10+i; calc.write(r, 9, s); calc.write(r, 10, fa[fa.supplier_id == s].supplier_name.iloc[0].replace(" (synthetic)","")); q = f"fa_supplier_id,$J{r+1}"
    fx(calc,(r,11),f"=SUMIFS(fa_committed_pkr,{PMF},{q})/1000000",f["d1"]); fx(calc,(r,12),f"=IFERROR(SUMIFS(fa_otif_num,{PMF},{q})/SUMIFS(fa_otif_due_flag,{PMF},{q}),0)",f["p"])
    fx(calc,(r,13),f"=SUMIFS(fa_ncr_count,{PMF},{q})",f["i"]); fx(calc,(r,14),f"=SUMIFS(fa_match_exceptions,{PMF},{q})",f["i"]); fx(calc,(r,15),f"=L{r+1}-ROW()/1000000000")
s0, s1 = 11, 10+len(sups)
# ---- PROCUREMENT MANAGER ----
ws = W["PROC_MANAGER"]; select(ws,(3,0),"Year","years","All"); select(ws,(3,2),"Site","sites","All"); select(ws,(3,4),"Category","cats","All"); select(ws,(3,6),"Supplier origin","origin","All")
ws.merge_range("I4:N5","Yellow cells are filters. You can also add slicers on the FACT table (Table Design > Insert Slicer). The formulas count only visible rows.",f["wrap"])
ADR = f"{PMF},fa_addressable,1"
kpis(ws,6,[("Addressable spend (PKR)",f"=SUMIFS(fa_committed_pkr,{ADR})/1000000000","bn"),("PR to PO, mean days",f"=IFERROR(SUMIFS(fa_pr_to_po_days,{PMF})/COUNTIFS({PMF}),0)","d1"),("Realised savings (PKR)",f"=SUMIFS(fa_realised_saving_pkr,{ADR})/1000000","m"),
    ("Leakage (PKR)",f"=(SUMIFS(fa_leakage_pkr,{ADR})+SUMIFS(fa_off_contract_premium_pkr,{ADR}))/1000000","m"),("Supplier OTIF",f"=IFERROR(SUMIFS(fa_otif_num,{PMF})/SUMIFS(fa_otif_due_flag,{PMF}),0)","p"),
    ("Contract compliance",f"=IFERROR(SUMIFS(fa_compl_num,{PMF})/SUMIFS(fa_compl_flag,{PMF}),0)","p"),("Invoice exceptions",f"=SUMIFS(fa_match_exceptions,{PMF})","i")])
chart(ws,(9,0),"line","Addressable spend committed by month (PKR m)",[("PKR m",f"=CALC!$A$11:$A${10+len(months)}",f"=CALC!$B$11:$B${10+len(months)}",B)],"#,##0")
chart(ws,(9,7),"bar","Addressable spend by category (PKR m)",[("PKR m",f"=CALC!$F$11:$F${10+len(cats)}",f"=CALC!$G$11:$G${10+len(cats)}",B)],"#,##0")
ws.write("A25","Largest addressable suppliers: delivery and quality (action if OTIF is below 75%)",f["h"])
for a, b, x in (("A","D","Supplier"),("E","F","Spend (PKR m)"),("G","H","OTIF"),("I","J","NCRs"),("K","L","Invoice exceptions")): ws.merge_range(f"{a}26:{b}26",x,f["th"])
ws.merge_range("M26:N26","Action",f["th"])
for i in range(10):
    r = 27+i; mt = f"MATCH(LARGE(CALC!$P${s0}:$P${s1},{i+1}),CALC!$P${s0}:$P${s1},0)"
    for a, b, col, ff in (("A","D","K","t"),("E","F","L","d1"),("G","H","M","p"),("I","J","N","i"),("K","L","O","i")): ws.merge_range(f"{a}{r}:{b}{r}","",f[ff]); fx(ws,f"{a}{r}",f"=INDEX(CALC!${col}${s0}:${col}${s1},{mt})",f[ff])
    ws.merge_range(f"M{r}:N{r}","",f["t"]); fx(ws,f"M{r}",f'=IF(G{r}<0.6,"REVIEW SHARE",IF(G{r}<0.75,"PERFORMANCE PLAN","OK"))')
ws.conditional_format("M27:M36",{"type":"text","criteria":"begins with","value":"REVIEW","format":f["bad"]}); ws.conditional_format("M27:M36",{"type":"text","criteria":"begins with","value":"PERF","format":f["bad"]})
ws.merge_range("A38:F38","Insight",f["h"]); ws.merge_range("H38:N38","Recommendation",f["h"]); ws.merge_range("A39:F41","",f["ins"]); ws.merge_range("H39:N41","",f["rec"])
fx(ws,"A39",'="Leakage in this selection is PKR "&TEXT(ROUND(G8,0),"0")&"m, mostly off-contract buying. Supplier OTIF is "&TEXT(100*I8,"0.0")&"%. Synthetic data."',f["ins"])
fx(ws,"H39",'="Put suppliers marked for action on a 90-day performance plan, and block invoices that fail three-way match until a credit note arrives."',f["rec"])
# ---- COO ----
ws = W["COO"]; select(ws,(3,0),"Year","years","All"); select(ws,(3,2),"Site","sites","All"); select(ws,(3,4),"Criticality","crit","All")
kpis(ws,6,[("Open order value (PKR)",f"=SUMIFS(fa_open_order_value_pkr,{COF})/1000000000","bn"),("Late open lines",f"=SUMIFS(fa_late_open,{COF})","i"),("Breakdown buys",f"=SUMIFS(fa_breakdown_flag,{COF})","i"),
    ("Critical spares late",f"=SUMIFS(fa_crit_late_flag,{COF})","i"),("Emergency share",f"=IFERROR(SUMIFS(fa_emergency_flag,{COF})/COUNTIFS({COF}),0)","p"),("Material stock-out months",'=COUNTIFS(ma_closing,"<0")',"i"),("NCRs",f"=SUMIFS(fa_ncr_count,{COF})","i")])
chart(ws,(9,0),"line","Emergency purchasing share by month",[("Share",f"=CALC!$A$11:$A${10+len(months)}",f"=CALC!$D$11:$D${10+len(months)}",OR)],"0%")
chart(ws,(9,7),"bar","Late deliveries by category (share of lines due)",[("Share",f"=CALC!$F$11:$F${10+len(cats)}",f"=CALC!$H$11:$H${10+len(cats)}",OR)],"0%")
ws.write("A25","If the largest current supplier fails for 3 months (extra cost, PKR m)",f["h"]); heads = ["Input","As-is shares","Recommended shares","Urea at risk, recommended (t)"]
for j, x in enumerate(heads): ws.write(25,j*2 if j else 0,x,f["th"])
for i, mid in enumerate(["PKG_001","CH-prill conditioner","CH-MDEA","CT-SYN"]):
    r = 26+i; ws.write(r,0,mid,f["t"])
    for j, pl in enumerate(["As-is shares","Recommended shares"]): fx(ws,(r,2+2*j),f'=INDEX(ss_extra_failure_cost_pkr,MATCH("S1|{pl}|"&$A{r+1},ss_key,0))/1000000',f["d1"])
    fx(ws,(r,6),f'=INDEX(ss_urea_t_at_risk,MATCH("S1|Recommended shares|"&$A{r+1},ss_key,0))',f["d1"])
ws.merge_range("A32:F32","Insight",f["h"]); ws.merge_range("H32:N32","Recommendation",f["h"]); ws.merge_range("A33:F35","",f["ins"]); ws.merge_range("H33:N35","",f["rec"])
fx(ws,"A33",'=TEXT(G8,"0")&" A-critical breakdown spares arrived after the required date, and prill conditioner or bag stock fell below zero in "&TEXT(K8,"0")&" site-months (synthetic)."',f["ins"])
fx(ws,"H33",'="Hold consignment stock of A-critical imported spares at each plant, and keep 20 days of prill conditioner at Daharki Base Plant planning unit with a second local supplier."',f["rec"])
# ---- CEO ----
ws = W["CEO"]; select(ws,(3,0),"Sourcing scenario","scen","S0"); select(ws,(3,2),"Compare as-is shares with","plans","Recommended shares"); ws.set_column(2,2,24)
T = lambda plan: "+".join(f'INDEX(ss_total_cost_pkr,MATCH($A$5&"|{plan}|{m}",ss_key,0))' for m in ("PKG_001","CH-prill conditioner","CH-MDEA","CT-SYN"))
TS = "+".join(f'INDEX(ss_total_cost_pkr,MATCH($A$5&"|"&$C$5&"|{m}",ss_key,0))' for m in ("PKG_001","CH-prill conditioner","CH-MDEA","CT-SYN"))
kpis(ws,6,[("Committed spend (PKR)","=SUM(fa_committed_pkr)/1000000000","bn"),("Invoiced incl. tax (PKR)","=SUM(fa_invoiced_gross_pkr)/1000000000","bn"),("Paid (PKR)","=SUM(fa_paid_pkr)/1000000000","bn"),("Open payables (PKR)","=SUM(fa_open_ap_pkr)/1000000000","bn"),
    ("Overdue (PKR)","=SUM(fa_overdue_ap_pkr)/1000000000","bn"),("Avoidable premiums (PKR)","=(SUMIFS(fa_off_contract_premium_pkr,fa_addressable,1)+SUMIFS(fa_emergency_premium_pkr,fa_addressable,1))/1000000","m"),("Plan cost vs as-is (PKR)",f"=(({TS})-({T('As-is shares')}))/1000000","m")])
ws.write("A11","Sourcing plans under each scenario (annual cost, PKR m)",f["h"])
for j, x in enumerate(["Scenario","As-is shares","Lowest-cost shares","Recommended shares","Best possible","Recommended regret"]): ws.write(11,j,x,f["th"])
sc_ids = ss[["scenario_id","scenario"]].drop_duplicates().values.tolist()
for i, (sid_, nm) in enumerate(sc_ids):
    r = 12+i; ws.write(r,0,f"{sid_}: {nm}",f["t"])
    for j, pl in enumerate(["As-is shares","Lowest-cost shares","Recommended shares","Re-optimised for scenario"]): fx(ws,(r,1+j),"=("+"+".join(f'INDEX(ss_total_cost_pkr,MATCH("{sid_}|{pl}|{m}",ss_key,0))' for m in ("PKG_001","CH-prill conditioner","CH-MDEA","CT-SYN"))+")/1000000",f["i"])
    fx(ws,(r,5),f"=D{r+1}-E{r+1}",f["i"])
ws.write("A20","Recommended supplier shares",f["h"])
for j, x in enumerate(["Input","Supplier","Origin (1 = local)","Risk","As-is share","Recommended share"]): ws.write(20,j,x,f["th"])
for i, r_ in enumerate(si.itertuples()):
    r = 21+i; ws.write(r,0,r_.material,f["t"]); ws.write(r,1,r_.supplier_name.replace(" (synthetic)",""),f["t"]); ws.write(r,2,r_.local,f["i"]); ws.write(r,3,r_.risk,f["t"])
    fx(ws,(r,4),f'=INDEX(si_asis_share,MATCH("{r_.material_id}"&"{r_.supplier_id}",INDEX(si_material_id&si_supplier_id,0),0))',f["p"]) if False else ws.write(r,4,r_.asis_share,f["p"]); ws.write(r,5,r_.recommended_share,f["p"])
ws.set_column(1,1,40); e = 22+len(si)
ws.merge_range(e,0,e,5,"Insight",f["h"]); ws.merge_range(e,7,e,13,"Recommendation",f["h"]); ws.merge_range(e+1,0,e+3,5,"",f["ins"]); ws.merge_range(e+1,7,e+3,13,"",f["rec"])
fx(ws,(e+1,0),'="Avoidable premiums (emergency and off-contract buying) were PKR "&TEXT(ROUND(K8,0),"0")&"m over two years. In the selected scenario, the chosen plan differs from the as-is shares by PKR "&TEXT(ROUND(M8,0),"0")&"m a year."',f["ins"])
fx(ws,(e+1,7),'="Approve the rebalanced shares at the next contract round and fund them by cutting emergency and off-contract buying. On its own, the rebalancing pays for itself if the rupee weakens by about 6% or more."',f["rec"])
# ---- SOLVER (bags LP) ----
ws = W["SOLVER_BAGS"]; ws.set_column(0,0,40); bags = si[si.material_id == "PKG_001"].reset_index(drop=True); import sourcing as SR
ws.write_row(3,0,["Supplier","Unit TCO (PKR per bag)","Capacity (bags)","Max share (60%)","Bags allocated (decision)","Cost (PKR)"],f["th"])
for i, r_ in enumerate(bags.itertuples()):
    r = 4+i; tco = sum(SR.unit_tco(r_, SR.BASE).values()); ws.write(r,0,r_.supplier_name.replace(" (synthetic)",""),f["t"]); ws.write(r,1,round(tco,4),f["d2"]); ws.write(r,2,r_.capacity,f["i"])
    fx(ws,(r,3),f"=0.6*$B$12",f["i"]); ws.write(r,4,round(r_.cost_optimal_share*r_.annual_demand),F(num_format="#,##0",bg_color="#FFF4CC",border=1)); fx(ws,(r,5),f"=B{r+1}*E{r+1}",f["i"])
n_ = len(bags); ws.write("A12","Annual bag demand (BOM x 2025 production)",f["lab"]); ws.write("B12",round(bags.annual_demand.iloc[0]),f["i"]); ws.write("A13","Bags allocated",f["lab"]); fx(ws,"B13",f"=SUM(E5:E{4+n_})",f["i"])
ws.write("A14","Total cost, PKR (minimise)",f["h"]); fx(ws,"B14",f"=SUM(F5:F{4+n_})",f["i"])
ws.merge_range("A16:F22","To re-solve: Data > Solver. Set objective B14 to Min by changing E5:E9. Constraints: B13 = B12; E5:E9 <= C5:C9; E5:E9 <= D5:D9. Tick 'Make Unconstrained Variables Non-Negative' and choose Simplex LP. "
  "This continuous LP drops the 15% minimum-share rule, so it can return the same split as Python's lowest-cost case or a slightly cheaper one. The recommended split comes from the scenario regret test in src/sourcing.py, not from this LP.",f["wrap"])
# ---- CONTROL ----
ws = W["CONTROL"]; ws.set_column(0,0,58); ws.set_column(1,3,22); ws.set_column(4,4,12)
for j, x in enumerate(["Check","Excel formula","Python value","Difference","Result"]): ws.write(3,j,x,f["th"])
A = json.load(open(c.OUT/"analysis_summary.json")); full = R("p2p_po_line_fact.csv"); live = full[full.line_status != "CANCELLED"]; pol = R("po_lines.csv"); pa = R("payment_allocations.csv"); ivl = R("invoice_lines.csv").merge(R("invoice_headers.csv")[["invoice_id","fx_rate_at_invoice"]], on="invoice_id")
ck = [("PO lines (live)","=COUNTA(fa_po_line_id)",len(live),.5),("Committed spend, PKR","=SUM(fa_committed_pkr)",A["committed_pkr"],100),("Committed spend = PO lines table (excl. cancelled)","=SUM(fa_committed_pkr)",float(pol[pol.line_status != "CANCELLED"].line_value_pkr.sum()),100),
  ("Invoiced net = invoice lines x FX","=SUM(fa_invoiced_net_pkr)",float((ivl.line_net_fc*ivl.fx_rate_at_invoice).sum()),100),("Paid = payment allocations","=SUM(fa_paid_pkr)",float(pa.amount_pkr.sum()),100),("Open payables","=SUM(fa_open_ap_pkr)",A["open_ap_pkr"],100),
  ("Addressable spend","=SUMIFS(fa_committed_pkr,fa_addressable,1)",A["addressable_pkr"],100),("Realised savings (addressable)","=SUMIFS(fa_realised_saving_pkr,fa_addressable,1)",A["realised_saving_pkr"],100),("OTIF","=SUM(fa_otif_num)/SUM(fa_otif_due_flag)",A["otif"],1e-9),
  ("Contract compliance","=SUM(fa_compl_num)/SUM(fa_compl_flag)",A["compliance"],1e-9),("NCRs","=SUM(fa_ncr_count)",A["ncr"],.5),("Off-contract premium","=SUMIFS(fa_off_contract_premium_pkr,fa_addressable,1)",A["off_contract_premium_pkr"],100),
  ("Emergency premium","=SUMIFS(fa_emergency_premium_pkr,fa_addressable,1)",A["emergency_premium_pkr"],100),("Bag LP cost = Python lowest-cost bag split","=SOLVER_BAGS!B14",float(sum(round(sum(SR.unit_tco(r_, SR.BASE).values()),4)*round(r_.cost_optimal_share*r_.annual_demand) for r_ in bags.itertuples())),5),
  ("Recommended shares sum to 4 inputs","=SUM(si_recommended_share)",4.0,1e-6),("Validation tests failed",'=COUNTIF(va_result,"FAIL")',0,.5)]
for i, (a, e, v, tol) in enumerate(ck):
    r = 4+i; ff = f["d2"] if abs(v) > 1 or v == 0 else F(num_format="0.0000%"); ws.write(r,0,a,f["t"]); fx(ws,(r,1),e,ff); ws.write(r,2,v,ff); fx(ws,(r,3),f"=B{r+1}-C{r+1}",F(num_format="#,##0.000000")); fx(ws,(r,4),f'=IF(ABS(D{r+1})<={tol},"OK","CHECK")')
e = 4+len(ck); ws.conditional_format(f"E5:E{e}",{"type":"cell","criteria":"==","value":'"OK"',"format":f["good"]}); ws.conditional_format(f"E5:E{e}",{"type":"cell","criteria":"==","value":'"CHECK"',"format":f["bad"]})
ws.write(e+1,0,"Checks that agree",f["h"]); fx(ws,(e+1,1),f'=COUNTIF(E5:E{e},"OK")&" of "&ROWS(E5:E{e})',f["h"])
# ---- START ----
ws = W["START_HERE"]; ws.set_column(0,0,24); ws.set_column(1,1,100); ws.write("A4","Where to look",f["h"])
for i, (a, b) in enumerate([("PROC_MANAGER","Dashboard 1: cycle time, spend, savings, leakage, compliance, OTIF, NCRs and invoice exceptions"),("COO","Dashboard 2: open orders, late lines, critical spares, emergency buying, stock-outs and supplier failure"),
    ("CEO","Dashboard 3: spend funnel, payables, avoidable premiums, sourcing scenarios and recommended shares"),("CONTROL","Excel results compared with Python, line by line"),("SOLVER_BAGS","Bag sourcing LP laid out for Excel Solver"),
    ("FACT","One row per live PO line (cancelled lines excluded), SYNTHETIC. Totals are built from child tables without double counting."),("BOM_LINES","approved BOM v1.0 plus separate procurement/MRO links, multilevel, one variant per plant"),("REQ_1000_BAGS","Material requirements for 1,000 finished bags"),
    ("SOURCING_SCEN","Sourcing model results for every scenario, plan and input"),("SCORECARD","Supplier scorecard and segment"),("KRALJIC","Category segmentation"),("AVAILABILITY","Bag and prill conditioner stock and days of cover"),("VALIDATION","Python validation results")]):
    ws.write_url(4+i,0,f"internal:'{a}'!A1",F(font_color="#1A5FB4",underline=1),a); ws.write(4+i,1,b,f["t"])
ws.write("A19","How to use it",f["h"])
for i, x in enumerate(["Yellow cells on the dashboards are filters. Click one and choose from the list.","Spend is in PKR. Committed excludes tax; invoiced and paid figures are labelled with or without tax.","Gas and utilities are regulated and are shown separately from addressable spend.",
    "To load the CSV files with Power Query, follow excel/power_query/README.md. This workbook does not contain those queries yet."]): ws.write(19+i,0,f"{i+1}.",f["t"]); ws.write(19+i,1,x,f["t"])
W["START_HERE"].activate(); wb.close(); print(OUTF.name, f"{OUTF.stat().st_size/1e6:.1f} MB", "with cached values" if cache else "first pass")
