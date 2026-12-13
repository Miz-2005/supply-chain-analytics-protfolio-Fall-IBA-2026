# Power Query: load and join the data

**Status:** these scripts have not been run in Excel. The same joins were tested in Python (tests the Python validation suite). Run the steps below in Excel and compare the results with the table.

1. In Excel, choose **Data > Get Data > Launch Power Query Editor**.
2. Choose **Manage Parameters > New**. Name it `DataFolder`, set the type to Text, and enter the full path of the `data` folder. End it with a slash, for example `C:\\Project\\data\\`.
3. For each `.pq` file, choose **New Source > Blank Query > Advanced Editor**, paste the file's text, and give the query the same name as the file. Do `Shipments`, `Lanes`, `FreightRates`, `Demand`, `Supply`, `DCCosts`, `Nodes` and `Constraints` first, then `FactShipments` and `ZoneMonth`.
4. Choose **Close & Load To > Only Create Connection** and tick **Add this data to the Data Model**.
5. Insert a PivotTable from the Data Model, then add slicers for `month`, `destination_province` and `leg_type`.

## Stop and check

| Check | Expected |
|---|---|
| Rows in `Shipments` | 18,665 |
| Rows in `FactShipments` after every join | 18,665 |
| Total `quantity_t`, all legs (double-counts) | 7,851,972.30 |
| Total `quantity_t` where `final_delivery_flag` = 1 | 4,347,000 |
| Rows in `ZoneMonth` | 312 |
| Largest `difference_t` in `ZoneMonth`, ignoring the sign | 0 |
| Blank `delivered_date` (open consignments) | 89 |

Keep the blank dates. Those consignments are still in transit, so do not use Remove Errors or Remove Empty on them.
