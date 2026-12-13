"""p2p_po_line_fact.csv: one row per PO line. Child events are totalled to the PO line BEFORE joining, so no spend is counted twice."""
import numpy as np, pandas as pd
import config as c
R = lambda f: pd.read_csv(c.DATA/f)
def main():
    pol, poh, prl, prh, grl, inl, inh, exc, nts, pa, ncr, mm, sup, rfq, awd = (R(f) for f in ("po_lines.csv","po_headers.csv","pr_lines.csv","pr_headers.csv","grn_lines.csv","invoice_lines.csv","invoice_headers.csv","three_way_match_exceptions.csv",
        "credit_debit_notes.csv","payment_allocations.csv","ncr_cases.csv","materials_machines.csv","supplier_master.csv","rfq_events.csv","sourcing_awards.csv"))
    snap = pd.Timestamp(c.SNAPSHOT); f = pol.merge(poh[["po_id","created_on","approved_on","issued_on","buyer_id","approval_levels"]], on="po_id", validate="m:1")
    f = f.merge(prl[["pr_line_id","pr_id","demand_source","work_order_id"]], on="pr_line_id", validate="m:1").merge(prh[["pr_id","created_on","department_id"]].rename(columns={"created_on":"pr_created_on"}), on="pr_id", validate="m:1")
    pr_appr = R("pr_approvals.csv").groupby("pr_line_id").decided_on.max().rename("pr_approved_on"); f = f.join(pr_appr, on="pr_line_id")
    f = f.merge(mm[["material_id","material_name","category","material_type","criticality","import_flag"]], on="material_id", validate="m:1").merge(sup[["supplier_id","supplier_name","supplier_group","local_flag","country"]], on="supplier_id", validate="m:1")
    g = grl.groupby("po_line_id").agg(received_qty=("received_qty","sum"), accepted_qty=("accepted_qty","sum"), rejected_qty=("rejected_qty","sum"), pending_inspection_qty=("pending_inspection_qty","sum"), first_receipt=("received_on","min"), last_receipt=("received_on","max"), receipts=("grn_line_id","count"))
    f = f.join(g, on="po_line_id")
    il = inl.merge(inh[["invoice_id","fx_rate_at_invoice","invoice_date","due_date"]], on="invoice_id", validate="m:1")
    il["net_pkr"] = il.line_net_fc*il.fx_rate_at_invoice; il["gross_pkr"] = il.line_gross_fc*il.fx_rate_at_invoice
    il["entitled_net_pkr"] = il.billed_qty*il.po_unit_price_fc*(1-il.agreed_discount_pct)*il.fx_rate_at_invoice
    i = il.groupby("po_line_id").agg(invoiced_qty=("billed_qty","sum"), invoiced_net_pkr=("net_pkr","sum"), invoiced_gross_pkr=("gross_pkr","sum"), invoice_lines=("invoice_line_id","count"))
    f = f.join(i, on="po_line_id")
    n = nts.merge(inh[["invoice_id","fx_rate_at_invoice"]], on="invoice_id"); n["pkr"] = n.amount_fc*n.fx_rate_at_invoice*np.where(n.note_type == "CREDIT", -1, 1)
    f = f.join(n[n.note_type == "CREDIT"].groupby("po_line_id").pkr.sum().rename("credit_notes_pkr"), on="po_line_id").join(n[n.note_type == "DEBIT"].groupby("po_line_id").pkr.sum().rename("debit_notes_pkr"), on="po_line_id")
    # payments are made per invoice: share each allocation across the invoice's lines by gross amount
    share = il[["invoice_id","po_line_id","line_gross_fc"]].copy(); share["w"] = share.line_gross_fc/share.groupby("invoice_id").line_gross_fc.transform("sum")
    paid = pa.groupby("invoice_id").agg(paid_pkr=("amount_pkr","sum"), paid_fc=("amount_fc","sum"), last_payment=("allocation_id","count")).reset_index()
    pdates = R("payment_headers.csv")[["payment_id","payment_date"]]; lastpay = pa.merge(pdates, on="payment_id").groupby("invoice_id").payment_date.max()
    sp = share.merge(paid, on="invoice_id", how="left").fillna({"paid_pkr":0,"paid_fc":0}); sp["paid_pkr"] *= sp.w; sp["paid_fc"] *= sp.w
    f = f.join(sp.groupby("po_line_id").paid_pkr.sum(), on="po_line_id")
    # amount still payable per line = gross + notes - paid (in FC at invoice rate); overdue if due date passed
    inv_pay = inh.set_index("invoice_id"); nfc = nts.assign(s=np.where(nts.note_type == "CREDIT", -1, 1)*nts.amount_fc).groupby("invoice_id").s.sum()
    bal = inh[["invoice_id","gross_fc","fx_rate_at_invoice","due_date"]].copy(); bal["payable_fc"] = bal.gross_fc+bal.invoice_id.map(nfc).fillna(0); bal["paid_fc"] = bal.invoice_id.map(pa.groupby("invoice_id").amount_fc.sum()).fillna(0)
    bal["open_fc"] = (bal.payable_fc-bal.paid_fc).clip(lower=0); bal["open_pkr"] = bal.open_fc*bal.fx_rate_at_invoice; bal["overdue_pkr"] = np.where(pd.to_datetime(bal.due_date) < snap, bal.open_pkr, 0)
    bal["paid_late_days"] = (pd.to_datetime(bal.invoice_id.map(lastpay))-pd.to_datetime(bal.due_date)).dt.days
    bal.to_csv(c.OUT/"invoice_balances.csv", index=False)
    sb = share.merge(bal[["invoice_id","open_pkr","overdue_pkr"]], on="invoice_id"); sb["open_pkr"] *= sb.w; sb["overdue_pkr"] *= sb.w
    f = f.join(sb.groupby("po_line_id")[["open_pkr","overdue_pkr"]].sum().rename(columns={"open_pkr":"open_ap_pkr","overdue_pkr":"overdue_ap_pkr"}), on="po_line_id")
    f = f.join(il.groupby("po_line_id").entitled_net_pkr.sum(), on="po_line_id")
    f = f.join(exc.groupby("po_line_id").exception_id.count().rename("match_exceptions"), on="po_line_id").join(ncr.groupby("po_line_id").ncr_id.count().rename("ncr_count"), on="po_line_id")
    f = f.join(rfq.groupby("pr_line_id").bids_received.max().rename("bids_received"), on="pr_line_id")
    num = ["received_qty","accepted_qty","rejected_qty","pending_inspection_qty","receipts","invoiced_qty","invoiced_net_pkr","invoiced_gross_pkr","invoice_lines","credit_notes_pkr","debit_notes_pkr","paid_pkr","open_ap_pkr","overdue_ap_pkr","entitled_net_pkr","match_exceptions","ncr_count"]
    f[num] = f[num].fillna(0)
    d = lambda col: pd.to_datetime(f[col])
    f["year"] = "CY"+d("issued_on").dt.year.astype(str); f["issue_month"] = d("issued_on").dt.to_period("M").astype(str)
    live = f.line_status != "CANCELLED"
    f["committed_pkr"] = np.where(live, f.line_value_pkr, 0.0)
    f["received_value_pkr"] = f.accepted_qty*f.unit_price_landed_pkr
    f["open_order_qty"] = np.where(live, (f.ordered_qty-f.accepted_qty-f.pending_inspection_qty).clip(lower=0), 0)
    f["open_order_value_pkr"] = f.open_order_qty*f.unit_price_landed_pkr
    f["pr_approval_days"] = (d("pr_approved_on")-d("pr_created_on")).dt.days; f["pr_to_po_days"] = (d("issued_on")-d("pr_created_on")).dt.days; f["po_approval_days"] = (d("approved_on")-d("created_on")).dt.days
    f["actual_lead_time_days"] = (d("last_receipt")-d("issued_on")).dt.days; f["delay_days"] = (d("last_receipt")-d("promised_date")).dt.days
    full = (f.accepted_qty+f.pending_inspection_qty) >= f.ordered_qty*0.995
    f["otif"] = np.where(live & f.last_receipt.notna() & full, (f.delay_days <= 0).astype(float), np.where(live & (d("promised_date") <= snap), 0.0, np.nan))
    reg = f.sourcing_method == "REGULATED_CALL_OFF"; f.loc[reg, "otif"] = np.nan          # metered supply: no delivery promise
    f["otif_due"] = (live & ~reg & (d("promised_date") <= snap)).astype(int)
    f["late_open"] = (live & ~reg & (f.open_order_qty > 0) & (d("promised_date") < snap)).astype(int)
    f["ppv_pkr"] = np.where(live, (f.unit_price_landed_pkr-f.standard_price_pkr)*f.ordered_qty, 0.0)
    f["committed_saving_pkr"] = np.where(live, (f.pr_estimated_price_pkr-f.unit_price_landed_pkr)*f.ordered_qty, 0.0)
    landed_factor = np.where(f.local_flag == 0, 1.08, 1.0)
    f["invoiced_net_landed_pkr"] = f.invoiced_net_pkr*landed_factor
    f["realised_saving_pkr"] = f.pr_estimated_price_pkr*f.invoiced_qty-(f.invoiced_net_landed_pkr+f.credit_notes_pkr*landed_factor)
    f["leakage_pkr"] = (f.invoiced_net_pkr-f.entitled_net_pkr-(-f.credit_notes_pkr)/(1+np.where(f.local_flag == 0, 0, np.where(f.material_id.str.startswith("SV-"), c.PST_SERVICES, c.GST_GOODS)))).clip(lower=0)
    f["contract_compliant"] = np.where(f.material_id.isin(R("contracts_price_agreements.csv").material_id), ((f.sourcing_method.isin(["CONTRACT_CALL_OFF","REGULATED_CALL_OFF"])) & (f.unit_price_fc <= f.contract_price_fc.fillna(np.inf)*1.0001)).astype(int), np.nan)
    con = R("contracts_price_agreements.csv"); fxm = R("fx_rates_monthly.csv").set_index("month")
    con["year"] = "CY"+con.valid_from.str[:4]; con["landed_pkr"] = [p*(1.0 if cu == "PKR" else fxm[fxm.index.str[:4] == y[2:]][f"{cu}_PKR"].mean()*1.08) for p, cu, y in zip(con.agreed_unit_price_fc, con.currency, con.year)]
    ref = con.groupby(["material_id","year"]).landed_pkr.min()
    f["contract_reference_price_pkr"] = [ref.get((m, y), np.nan) for m, y in zip(f.material_id, f.year)]
    f["off_contract_premium_pkr"] = np.where(live & f.contract_reference_price_pkr.notna() & ((f.sourcing_method == "SPOT_PURCHASE") | (f.unit_price_fc > f.contract_price_fc*1.0001)),
                                             ((f.unit_price_landed_pkr-np.where(f.contract_price_fc.notna(), f.contract_price_fc*f.fx_rate_at_po*np.where(f.local_flag == 0, 1.08, 1), f.contract_reference_price_pkr))*f.ordered_qty).clip(lower=0), 0.0)
    f["emergency_premium_pkr"] = np.where(live & (f.sourcing_method == "EMERGENCY"), ((f.unit_price_landed_pkr-f.standard_price_pkr)*f.ordered_qty).clip(lower=0), 0.0)
    f["addressable"] = (~f.material_id.isin(["RM_001","UT-OTH"])).astype(int)
    f["critical_late_days"] = np.where((f.criticality == "A") & (f.priority == "BREAKDOWN"), (d("last_receipt").fillna(snap)-d("required_by")).dt.days.clip(lower=0), 0)
    cols = ["po_line_id","po_id","pr_line_id","pr_id","site_id","department_id","material_id","material_name","category","material_type","criticality","import_flag","bom_id","bom_version","equipment_id","work_order_id","supplier_id","supplier_name","supplier_group","local_flag","country",
            "sourcing_method","contract_id","award_id","bids_received","buyer_id","priority","demand_source","year","issue_month","pr_created_on","pr_approved_on","created_on","approved_on","issued_on","required_by","promised_date","first_receipt","last_receipt",
            "ordered_qty","uom","received_qty","accepted_qty","rejected_qty","pending_inspection_qty","open_order_qty","invoiced_qty","currency","unit_price_fc","fx_rate_at_po","unit_price_landed_pkr","standard_price_pkr","pr_estimated_price_pkr",
            "committed_pkr","received_value_pkr","open_order_value_pkr","invoiced_net_pkr","invoiced_gross_pkr","credit_notes_pkr","debit_notes_pkr","paid_pkr","open_ap_pkr","overdue_ap_pkr","ppv_pkr","committed_saving_pkr","realised_saving_pkr","leakage_pkr","off_contract_premium_pkr","emergency_premium_pkr","contract_price_fc",
            "pr_approval_days","pr_to_po_days","po_approval_days","promised_lead_time_days","actual_lead_time_days","delay_days","otif","otif_due","late_open","critical_late_days","receipts","invoice_lines","match_exceptions","ncr_count","contract_compliant","addressable","line_status"]
    F = f[cols].copy()
    for x in F.columns:
        if F[x].dtype.kind == "f": F[x] = F[x].round(2)
    F.to_csv(c.DATA/"p2p_po_line_fact.csv", index=False); print(f"{'p2p_po_line_fact.csv':34s}{len(F):>8,} rows, {len(F.columns)} columns")
if __name__ == "__main__": main()
