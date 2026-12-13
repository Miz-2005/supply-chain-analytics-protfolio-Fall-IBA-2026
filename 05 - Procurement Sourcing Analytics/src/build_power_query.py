"""Write excel/power_query/*.pq and the README with expected counts taken from the current data."""
import csv
import pandas as pd
import config as c
PQ = c.ROOT/"excel"/"power_query"; PQ.mkdir(parents=True, exist_ok=True)
TABLES = ["supplier_master","materials_machines","contracts_price_agreements","pr_lines","po_headers","po_lines","grn_lines","invoice_headers","invoice_lines","credit_debit_notes","payment_allocations","ncr_cases","p2p_po_line_fact"]
def types(f):
    rows = list(csv.reader(open(c.DATA/f"{f}.csv"))); h = rows[0]; out = []
    for j, col in enumerate(h):
        v = [r[j] for r in rows[1:] if r[j] != ""]
        if col.endswith(("_on","_date","_by","receipt")) and v and len(v[0]) == 10 and v[0][4] == "-": t = "type date"
        elif col in ("issue_month","year","bom_version"): t = "type text"
        else:
            try: [float(x) for x in v]; t = "type number" if v else "type text"
            except ValueError: t = "type text"
        out.append('{"%s", %s}' % (col, t))
    return len(h), ", ".join(out)
for t in TABLES:
    n, ty = types(t); q = "".join(w.capitalize() for w in t.split("_"))
    (PQ/f"{q}.pq").write_text(f'''// Query name: {q}   (needs the text parameter DataFolder, ending with a slash)
let
    Source = Csv.Document(File.Contents(DataFolder & "{t}.csv"), [Delimiter=",", Columns={n}, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{{ty}}}, "en-US")
in
    Typed
''')
(PQ/"PoLineCheck.pq").write_text('''// Query name: PoLineCheck   Grain: one PO line. Receipts and invoices are totalled per PO line BEFORE the join (one-to-many).
let
    Rcv = Table.Group(GrnLines, {"po_line_id"}, {{"received_qty", each List.Sum([received_qty]), type number}, {"accepted_qty", each List.Sum([accepted_qty]), type number}}),
    Inv = Table.Group(InvoiceLines, {"po_line_id"}, {{"billed_qty", each List.Sum([billed_qty]), type number}, {"invoice_net_fc", each List.Sum([line_net_fc]), type number}}),
    J1 = Table.NestedJoin(PoLines, {"po_line_id"}, Rcv, {"po_line_id"}, "r", JoinKind.LeftOuter),
    X1 = Table.ExpandTableColumn(J1, "r", {"received_qty", "accepted_qty"}),
    J2 = Table.NestedJoin(X1, {"po_line_id"}, Inv, {"po_line_id"}, "i", JoinKind.LeftOuter),
    X2 = Table.ExpandTableColumn(J2, "i", {"billed_qty", "invoice_net_fc"}),
    S = Table.NestedJoin(X2, {"supplier_id"}, SupplierMaster, {"supplier_id"}, "s", JoinKind.LeftOuter),
    X3 = Table.ExpandTableColumn(S, "s", {"supplier_name", "local_flag"}),
    M = Table.NestedJoin(X3, {"material_id"}, MaterialsMachines, {"material_id"}, "m", JoinKind.LeftOuter),
    X4 = Table.ExpandTableColumn(M, "m", {"category", "criticality"})
in
    X4
''')
d = {t: pd.read_csv(c.DATA/f"{t}.csv") for t in ("po_lines","grn_lines","invoice_lines","p2p_po_line_fact")}
naive = d["po_lines"].merge(d["grn_lines"], on="po_line_id").merge(d["invoice_lines"], on="po_line_id")
(PQ/"README.md").write_text(f"""# Power Query: load and join the data

**Status:** these scripts have not been run in Excel. The same joins were tested in Python (the "Fact table" tests in docs/07_validation_report.md). Run the steps below in Excel and compare the results with the table.

1. In Excel, choose **Data > Get Data > Launch Power Query Editor**.
2. Choose **Manage Parameters > New**. Name it `DataFolder`, set the type to Text, and enter the full path of the `data` folder. End it with a slash.
3. For each `.pq` file, choose **New Source > Blank Query > Advanced Editor**, paste the file's text, and give the query the same name as the file. Do every table query first, then `PoLineCheck`.
4. Choose **Close & Load To > Only Create Connection** and tick **Add this data to the Data Model**.
5. In the Data Model, create these relationships: PoLines[po_id] to PoHeaders[po_id], PoLines[supplier_id] to SupplierMaster[supplier_id], PoLines[material_id] to MaterialsMachines[material_id], GrnLines[po_line_id] to PoLines[po_line_id] and InvoiceLines[po_line_id] to PoLines[po_line_id]. All of them are many-to-one.
6. Insert a PivotTable from the Data Model, then add slicers for site, category and supplier.

## Stop and check

| Check | Expected |
|---|---|
| Rows in `PoLines` | {len(d['po_lines']):,} |
| Rows in `PoLineCheck` after every join | {len(d['po_lines']):,} |
| Sum of `line_value_pkr` in `PoLines` | {d['po_lines'].line_value_pkr.sum():,.2f} |
| Rows if PoLines, GrnLines and InvoiceLines are joined row by row (wrong) | {len(naive):,} |
| Sum of `received_qty` in `PoLineCheck` | {d['grn_lines'].received_qty.sum():,.2f} |
| Rows in `P2pPoLineFact` | {len(d['p2p_po_line_fact']):,} |

Do not sum PO line values after a row-level join to receipts or invoices: one PO line can have several receipts and invoices, so its value would be counted more than once.
""")
print("power query files:", len(list(PQ.glob("*.pq"))))
