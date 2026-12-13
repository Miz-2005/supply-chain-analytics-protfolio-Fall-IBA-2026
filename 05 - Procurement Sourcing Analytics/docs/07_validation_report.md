# Validation report

| id   | group              | test                                                        | result   | detail                                                  |
|:-----|:-------------------|:------------------------------------------------------------|:---------|:--------------------------------------------------------|
| V01  | Scope              | All 28 required linked tables exist                         | PASS     | 28 files                                                |
| V02  | Scope              | Exactly 10,000 PO-line records                              | PASS     | 10,000                                                  |
| V03  | Portfolio link     | Product is Engro Urea 50 kg / FG_UREA_50KG                  | PASS     | EFERT / Engro Urea 50 kg                                |
| V04  | Portfolio link     | Approved BOM_UREA50_V1 v1.0 included in 00_BOM              | PASS     | Milestone 2 BOM reused                                  |
| V05  | BOM                | Physical BOM only assigned to approved packaging components | PASS     | ['PKG_001', 'PKG_003']                                  |
| V06  | BOM                | All physical-BOM transaction lines use version 1.0          | PASS     | 288 lines                                               |
| V07  | Keys               | PO line IDs unique                                          | PASS     | 10,000 unique                                           |
| V08  | Keys               | PO IDs populated                                            | PASS     | 6798 POs                                                |
| V09  | Dates              | PR created <= PR approved <= PO issued                      | PASS     | all lines                                               |
| V10  | Quantities         | Received = accepted + rejected + pending inspection         | PASS     | all lines                                               |
| V11  | Quantities         | Open order quantity non-negative                            | PASS     | min 0.00                                                |
| V12  | Money              | Committed spend non-negative                                | PASS     | PKR 293,402,725,890                                     |
| V13  | Money              | No negative open AP                                         | PASS     | PKR 10,689,563,152                                      |
| V14  | Supplier           | Supplier references populated                               | PASS     | 46 suppliers                                            |
| V15  | Analytics          | Supplier scorecard covers all suppliers in fact             | PASS     | 46 suppliers                                            |
| V16  | Scenario           | Supplier failure scenario present                           | PASS     | S1                                                      |
| V17  | Scenario           | FX +15% scenario present                                    | PASS     | S2                                                      |
| V18  | Scenario           | Material cost +12% scenario present                         | PASS     | S3                                                      |
| V19  | Scenario           | Defect rate doubles scenario present                        | PASS     | S4                                                      |
| V20  | Scenario           | Promised lead time +25% scenario present                    | PASS     | S5                                                      |
| V21  | Independent checks | Three independent checks PASS                               | PASS     | 3/3                                                     |
| V22  | Provenance         | Synthetic fact rows visibly identifiable                    | PASS     | README/workbook disclaimer and synthetic supplier names |
| V23  | Reconciliation     | Monthly committed spend reconciles to fact                  | PASS     | exact                                                   |
| V24  | KPI                | OTIF is bounded 0-1                                         | PASS     | 0.833                                                   |
| V25  | KPI                | Contract compliance bounded 0-1                             | PASS     | 0.939                                                   |

## Independent calculations

| check                                                     | working                                        |   hand_result |   model_result | unit   |   difference | status   |
|:----------------------------------------------------------|:-----------------------------------------------|--------------:|---------------:|:-------|-------------:|:---------|
| 1. Approved BOM: laminated bags for 1,000 finished bags   | 1,000 x gross usage per bag from BOM_UREA50_V1 |   1010.1      |    1010.1      | pc     |            0 | PASS     |
| 2. Approved BOM: stitching thread for 1,000 finished bags | 1,000 x gross usage per bag from BOM_UREA50_V1 |      4.12371  |       4.12371  | kg     |            0 | PASS     |
| 3. Supplier OTIF recomputation (SUP-O01)                  | Mean OTIF across 519 eligible PO lines         |      0.780347 |       0.780347 | share  |            0 | PASS     |
