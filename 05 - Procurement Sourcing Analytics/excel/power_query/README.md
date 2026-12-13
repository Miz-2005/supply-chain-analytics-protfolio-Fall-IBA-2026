# Power Query: load and join the data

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
| Rows in `PoLines` | 10,000 |
| Rows in `PoLineCheck` after every join | 10,000 |
| Sum of `line_value_pkr` in `PoLines` | 293,806,283,632.17 |
| Rows if PoLines, GrnLines and InvoiceLines are joined row by row (wrong) | 16,494 |
| Sum of `received_qty` in `PoLineCheck` | 13,144,510,740.00 |
| Rows in `P2pPoLineFact` | 10,000 |

Do not sum PO line values after a row-level join to receipts or invoices: one PO line can have several receipts and invoices, so its value would be counted more than once.
