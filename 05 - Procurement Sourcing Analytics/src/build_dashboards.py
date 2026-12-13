"""Build dashboards/dashboards.html (self-contained, offline). Every number is computed in the browser from the embedded data."""
import json
import numpy as np, pandas as pd
import config as c
f = pd.read_csv(c.DATA/"p2p_po_line_fact.csv"); O = lambda x: pd.read_csv(c.OUT/x)
f = f[f.line_status != "CANCELLED"].copy()
dims = {k: sorted(f[k].dropna().unique().tolist()) for k in ("issue_month","site_id","category","supplier_id","sourcing_method","criticality","priority")}
idx = {k: {v: i for i, v in enumerate(vals)} for k, vals in dims.items()}
num = ["committed_pkr","invoiced_net_pkr","invoiced_gross_pkr","paid_pkr","open_ap_pkr","overdue_ap_pkr","ppv_pkr","committed_saving_pkr","realised_saving_pkr","leakage_pkr","off_contract_premium_pkr","emergency_premium_pkr","open_order_value_pkr"]
rows = []
for r in f.itertuples():
    rows.append([idx["issue_month"][r.issue_month], idx["site_id"][r.site_id], idx["category"][r.category], idx["supplier_id"][r.supplier_id], idx["sourcing_method"][r.sourcing_method], idx["criticality"][r.criticality], idx["priority"][r.priority],
                 int(r.local_flag), int(r.addressable)]+[round(getattr(r, k)) for k in num]+[-1 if pd.isna(r.otif) else int(r.otif), int(r.pr_to_po_days), int(r.po_approval_days), -999 if pd.isna(r.delay_days) else int(r.delay_days),
                 int(r.ncr_count), int(r.match_exceptions), int(r.late_open), int(r.critical_late_days), -1 if pd.isna(r.contract_compliant) else int(r.contract_compliant), 0 if pd.isna(r.bids_received) else int(r.bids_received)])
sup = pd.read_csv(c.DATA/"supplier_master.csv").set_index("supplier_id")
ncr = pd.read_csv(c.DATA/"ncr_cases.csv"); ncr["days"] = (pd.to_datetime(ncr.resolved_on)-pd.to_datetime(ncr.raised_on)).dt.days
data = dict(cols=["m","site","cat","sup","meth","crit","prio","local","addr"]+num+["otif","pr2po","poappr","delay","ncr","exc","lateopen","critlate","compl","bids"], rows=rows, dims=dims,
    supname={s: sup.loc[s,"supplier_name"].replace(" (synthetic)","") for s in sup.index}, suplocal={s: int(sup.loc[s,"local_flag"]) for s in sup.index},
    sites={k: v[0] for k, v in c.SITES.items()}, scorecard=json.loads(O("supplier_scorecard.csv").to_json(orient="records")), kraljic=json.loads(O("kraljic.csv").to_json(orient="records")),
    avail=json.loads(O("material_availability.csv").to_json(orient="records")), ss=json.loads(O("sourcing_scenarios.csv").to_json(orient="records")), sin=json.loads(O("sourcing_inputs.csv").to_json(orient="records")),
    sens=json.loads(O("sourcing_sensitivity.csv").head(5).to_json(orient="records")), rev=json.loads(O("sourcing_reversals.csv").to_json(orient="records")), A=json.load(open(c.OUT/"analysis_summary.json")), S=json.load(open(c.OUT/"sourcing_summary.json")),
    ncr=json.loads(ncr[["ncr_id","supplier_id","material_id","severity","defect_narrative","raised_on","days","status"]].to_json(orient="records")), disclaimer=c.DISCLAIMER, snapshot=c.SNAPSHOT)
html = (c.ROOT/"src"/"dashboard_template.html").read_text().replace("/*DATA*/null", json.dumps(data, separators=(",",":")))
out = c.ROOT/"dashboards"/"dashboards.html"; out.write_text(html); print(out.name, f"{out.stat().st_size/1024:.0f} KB, {len(rows)} PO lines")
