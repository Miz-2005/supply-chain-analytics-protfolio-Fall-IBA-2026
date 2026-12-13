"""Descriptive analytics: supplier scorecards, Kraljic segmentation, monthly series and leakage. Inputs: data/*.csv. Outputs: outputs/*.csv"""
import json
import numpy as np, pandas as pd
import config as c
R = lambda f: pd.read_csv(c.DATA/f)
def main():
    c.OUT.mkdir(exist_ok=True); f = R("p2p_po_line_fact.csv"); live = f[f.line_status != "CANCELLED"]; a = live[live.addressable == 1]
    # supplier scorecard (addressable spend only)
    q = live.groupby("supplier_id").agg(supplier_name=("supplier_name","first"), group=("supplier_group","first"), local=("local_flag","first"), lines=("po_line_id","count"), committed_pkr=("committed_pkr","sum"),
        received=("received_qty","sum"), rejected=("rejected_qty","sum"), otif=("otif","mean"), otif_n=("otif","count"), avg_delay=("delay_days","mean"), ncr=("ncr_count","sum"), leakage_pkr=("leakage_pkr","sum"), ppv_pkr=("ppv_pkr","sum"),
        price_vs_std=("unit_price_landed_pkr", "count"))
    pv = live.assign(r=live.unit_price_landed_pkr/live.standard_price_pkr).groupby("supplier_id").r.median(); q["price_index_vs_standard"] = pv
    q["acceptance_rate"] = 1-q.rejected/q.received.replace(0, np.nan); q = q.drop(columns=["price_vs_std"])
    tot = a.committed_pkr.sum(); q["addressable_share"] = live[live.addressable == 1].groupby("supplier_id").committed_pkr.sum()/tot
    q["score"] = (40*q.otif.fillna(q.otif.mean())+40*q.acceptance_rate.fillna(1)+20*np.clip(2-q.price_index_vs_standard.fillna(1), 0, 1.2)/1.2).round(1)
    med = q[q.committed_pkr > 0].committed_pkr.median()
    q["segment"] = np.where(q.committed_pkr >= med, np.where(q.score >= 85, "Strategic partner", "Fix or replace"), np.where(q.score >= 85, "Maintain", "Review"))
    q.loc[q.group.isin(["GAS","UTIL"]), "segment"] = "Regulated (not addressable)"
    q.reset_index().to_csv(c.OUT/"supplier_scorecard.csv", index=False)
    # Kraljic matrix by material category
    k = a.groupby("category").agg(spend_pkr=("committed_pkr","sum"), import_share=("local_flag", lambda s: 1-s.mean()), suppliers=("supplier_id","nunique"), crit_a=("criticality", lambda s: (s == "A").mean()), lead=("actual_lead_time_days","mean"))
    top = a.groupby(["category","supplier_id"]).committed_pkr.sum().groupby(level=0).apply(lambda s: s.max()/s.sum()); k["top_supplier_share"] = top
    k["supply_risk"] = (30*k.import_share+25*k.crit_a+25*k.top_supplier_share+20*np.clip(k.lead/120, 0, 1)).round(1)
    sm, rm = k.spend_pkr.median(), 50
    k["quadrant"] = np.where(k.spend_pkr >= sm, np.where(k.supply_risk >= rm, "Strategic", "Leverage"), np.where(k.supply_risk >= rm, "Bottleneck", "Non-critical"))
    k["approach"] = k.quadrant.map({"Strategic":"Long-term partnership, dual source where possible, joint risk plans","Leverage":"Competitive tendering and volume consolidation","Bottleneck":"Secure supply: safety stock, consignment, qualify alternates","Non-critical":"Simplify: catalogues, framework orders, fewer transactions"})
    k.reset_index().to_csv(c.OUT/"kraljic.csv", index=False)
    # monthly series
    m = live.groupby("issue_month").agg(committed_pkr=("committed_pkr","sum"), addressable_pkr=("committed_pkr", lambda s: s[live.loc[s.index, "addressable"] == 1].sum()), lines=("po_line_id","count"),
        pr_to_po_days=("pr_to_po_days","mean"), otif=("otif","mean"), emergency=("sourcing_method", lambda s: (s == "EMERGENCY").mean()))
    m.reset_index().to_csv(c.OUT/"monthly_kpis.csv", index=False)
    # leakage sources (from the exception and note tables, in PKR)
    exc, inh, nts = R("three_way_match_exceptions.csv"), R("invoice_headers.csv"), R("credit_debit_notes.csv")
    e = exc.merge(inh[["invoice_id","fx_rate_at_invoice"]], on="invoice_id"); e["variance_pkr"] = e.variance_fc*e.fx_rate_at_invoice
    lk = e.groupby(["exception_type","resolution"]).agg(cases=("exception_id","count"), variance_pkr=("variance_pkr","sum")).reset_index(); lk.to_csv(c.OUT/"leakage_by_exception.csv", index=False)
    # material availability: accepted receipts minus BOM consumption (opening stock = 20 days, ASSUMED)
    gl = R("grn_lines.csv"); prod = pd.read_csv(c.ROOT/"inputs"/"m3_plant_production_monthly.csv"); po = R("po_lines.csv")[["po_line_id","site_id"]]
    gl = gl.merge(po, on="po_line_id"); gl["month"] = gl.received_on.str[:7]; rows = []
    for mid, per in (("PKG_001", 20.1), ("CH-prill conditioner", 4.5)):
        for s in ("P1","P2","P3"):
            pr = prod[prod.plant_id == s].set_index("month").production_t; stock = pr.iloc[0]*per*20/30
            for mth, p in pr.items():
                rec = gl[(gl.material_id == mid) & (gl.site_id == s) & (gl.month == mth)].accepted_qty.sum(); use = p*per; opening = stock; stock = stock+rec-use
                rows.append(dict(month=mth, site_id=s, material_id=mid, opening=opening, accepted_receipts=rec, consumption=use, closing=stock, days_cover=stock/(use/30) if use else np.nan, shortfall=max(0, -stock)))
    MA = pd.DataFrame(rows); MA.to_csv(c.OUT/"material_availability.csv", index=False)
    # headline numbers
    S = dict(po_lines=int(len(f)), live_lines=int(len(live)), committed_pkr=float(live.committed_pkr.sum()), addressable_pkr=float(a.committed_pkr.sum()), invoiced_net_pkr=float(live.invoiced_net_pkr.sum()), paid_pkr=float(live.paid_pkr.sum()),
        open_ap_pkr=float(live.open_ap_pkr.sum()), overdue_ap_pkr=float(live.overdue_ap_pkr.sum()), leakage_pkr=float(live.leakage_pkr.sum()), committed_saving_pkr=float(a.committed_saving_pkr.sum()), realised_saving_pkr=float(a.realised_saving_pkr.sum()),
        ppv_pkr=float(a.ppv_pkr.sum()), otif=float(live.otif.mean()), emergency_share=float((live.sourcing_method == "EMERGENCY").mean()), compliance=float(live.contract_compliant.mean()), ncr=int(live.ncr_count.sum()),
        invoice_leakage_pkr=float(a.leakage_pkr.sum()),
        off_contract_premium_pkr=float(a.off_contract_premium_pkr.sum()), emergency_premium_pkr=float(a.emergency_premium_pkr.sum()), invoiced_gross_pkr=float(live.invoiced_gross_pkr.sum()),
        stockout_site_months=int((MA.closing < 0).sum()), min_days_cover=float(MA.days_cover.min()),
        top_bag_supplier_share_2025=float(a[(a.material_id == "PKG_001") & (a.year == "CY2025")].groupby("supplier_id").committed_pkr.sum().pipe(lambda s: s.max()/s.sum())))
    json.dump(S, open(c.OUT/"analysis_summary.json","w"), indent=2); print(json.dumps(S, indent=1)); print(k.round(2).to_string()); print(q.sort_values("committed_pkr", ascending=False).head(12)[["supplier_name","committed_pkr","otif","acceptance_rate","price_index_vs_standard","score","segment"]].round(3).to_string())
if __name__ == "__main__": main()
