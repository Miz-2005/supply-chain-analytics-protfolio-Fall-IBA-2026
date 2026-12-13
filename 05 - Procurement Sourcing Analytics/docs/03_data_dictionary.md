# Data dictionary and ERD

> Illustrative model built from public information and synthetic data. Not company internal data.


## How the tables connect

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

**Avoid double counting:** one PO line can have several receipts, invoice lines and payments. Total each child table per PO line before joining (as `p2p_po_line_fact.csv` does). Payments are made per invoice, so they are shared across the invoice's lines by gross amount.

## company_sites_departments.csv

One row is one site and department. 24 rows, 8 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `site_id` | text | - | 0 |
| `site_name` | text | - | 0 |
| `location` | text | - | 0 |
| `site_type` | text | - | 0 |
| `department_id` | text | - | 0 |
| `department_name` | text | - | 0 |
| `cost_centre` | text | - | 0 |
| `provenance` | text | - | 0 |

## product_bom.csv

One row is one BOM line (approved BOM v1.0 plus separate procurement/MRO links, three plant variants). 57 rows, 26 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `bom_id` | text | - | 0 |
| `version` | number | - | 0 |
| `effective_from` | text | - | 0 |
| `parent_sku` | text | - | 0 |
| `component_id` | text | - | 0 |
| `component_name` | text | - | 0 |
| `level` | integer | - | 0 |
| `component_type` | text | - | 0 |
| `quantity_per_parent` | number | - | 0 |
| `parent_output_uom` | text | - | 0 |
| `component_uom` | text | - | 0 |
| `conversion_factor` | number | - | 0 |
| `gross_usage` | number | - | 0 |
| `scrap_yield_percent` | number | - | 0 |
| `net_requirement` | number | - | 0 |
| `sourcing_type` | text | - | 0 |
| `lead_time_days` | integer | days | 0 |
| `unit_cost_PKR` | number | - | 0 |
| `MOQ` | integer | - | 0 |
| `criticality` | text | - | 0 |
| `provenance_tag` | text | - | 0 |
| `source_or_assumption` | text | - | 0 |
| `low_base_high_range` | text | - | 0 |
| `site_id` | text | - | 0 |
| `line_no` | integer | - | 0 |
| `provenance` | text | - | 0 |

## materials_machines.csv

One row is one material, spare or service. 81 rows, 17 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `material_id` | text | - | 0 |
| `material_name` | text | - | 0 |
| `category` | text | - | 0 |
| `material_type` | text | - | 0 |
| `uom` | text | - | 0 |
| `std_unit_price` | number | - | 0 |
| `currency` | text | - | 0 |
| `std_unit_price_pkr` | number | PKR | 0 |
| `import_flag` | integer | - | 0 |
| `std_lead_time_days` | integer | days | 0 |
| `moq` | integer | - | 0 |
| `criticality` | text | - | 0 |
| `sourcing_type` | text | - | 0 |
| `equipment_class` | text | - | 35 |
| `in_bom` | integer | - | 0 |
| `provenance` | text | - | 0 |
| `equipment_class_name` | text | - | 35 |

## supplier_master.csv

One row is one supplier (fictional). 49 rows, 15 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `supplier_id` | text | - | 0 |
| `supplier_name` | text | - | 0 |
| `supplier_group` | text | - | 0 |
| `country` | text | - | 0 |
| `local_flag` | integer | - | 0 |
| `currency` | text | - | 0 |
| `terms_days` | integer | days | 0 |
| `price_index` | number | - | 0 |
| `base_defect_rate` | number | share | 0 |
| `target_on_time_prob` | number | - | 0 |
| `typical_delay_days` | integer | days | 0 |
| `risk` | text | - | 0 |
| `annual_capacity` | number | - | 41 |
| `qualification_status` | text | - | 0 |
| `provenance` | text | - | 0 |

## contracts_price_agreements.csv

One row is one contract, supplier and material per year. 38 rows, 19 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `contract_id` | text | - | 0 |
| `supplier_id` | text | - | 0 |
| `material_id` | text | - | 0 |
| `contract_type` | text | - | 0 |
| `award_id` | text | - | 8 |
| `valid_from` | text | - | 0 |
| `valid_to` | text | - | 0 |
| `currency` | text | - | 0 |
| `agreed_unit_price_fc` | number | supplier currency | 0 |
| `agreed_share` | number | share | 0 |
| `committed_annual_qty` | number | - | 8 |
| `uom` | text | - | 0 |
| `volume_discount_threshold_qty` | number | - | 20 |
| `volume_discount_pct` | number | share | 0 |
| `payment_terms_days` | integer | days | 0 |
| `incoterm` | text | - | 0 |
| `lead_time_days` | integer | days | 0 |
| `status` | text | - | 0 |
| `sites` | text | - | 30 |

## pr_headers.csv

One row is one purchase requisition. 998 rows, 8 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `pr_id` | text | - | 0 |
| `site_id` | text | - | 0 |
| `department_id` | text | - | 0 |
| `requester_id` | text | - | 0 |
| `created_on` | text | date | 0 |
| `header_required_by` | text | - | 0 |
| `priority` | text | - | 0 |
| `lines` | integer | - | 0 |

## pr_lines.csv

One row is one requisition line. 10,183 rows, 17 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `pr_line_id` | text | - | 0 |
| `pr_id` | text | - | 0 |
| `line_no` | integer | - | 0 |
| `material_id` | text | - | 0 |
| `bom_id` | text | - | 9433 |
| `bom_version` | number | - | 9433 |
| `component_id` | text | - | 9433 |
| `requested_qty` | number | - | 0 |
| `uom` | text | - | 0 |
| `estimated_unit_price_pkr` | number | PKR | 0 |
| `required_by` | text | date | 0 |
| `demand_source` | text | - | 0 |
| `priority` | text | - | 0 |
| `equipment_id` | text | - | 5081 |
| `work_order_id` | text | - | 5255 |
| `line_status` | text | - | 0 |
| `created_on` | text | date | 0 |

## pr_approvals.csv

One row is one approval step on a requisition line. 15,354 rows, 9 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `pr_approval_id` | text | - | 0 |
| `pr_id` | text | - | 0 |
| `pr_line_id` | text | - | 0 |
| `approval_level` | integer | - | 0 |
| `approver_role` | text | - | 0 |
| `submitted_on` | text | date | 0 |
| `decided_on` | text | date | 0 |
| `decision` | text | - | 0 |
| `comment` | text | - | 15216 |

## rfq_events.csv

One row is one request for quotation. 2,709 rows, 13 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `rfq_id` | text | - | 0 |
| `rfq_type` | text | - | 0 |
| `material_id` | text | - | 0 |
| `site_id` | text | - | 0 |
| `pr_line_id` | text | - | 24 |
| `issue_date` | text | date | 0 |
| `close_date` | text | date | 0 |
| `evaluation_date` | text | date | 0 |
| `suppliers_invited` | integer | - | 0 |
| `bids_received` | integer | - | 0 |
| `estimated_qty` | number | - | 0 |
| `uom` | text | - | 0 |
| `status` | text | - | 0 |

## supplier_bids.csv

One row is one bid. 6,499 rows, 12 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `bid_id` | text | - | 0 |
| `rfq_id` | text | - | 0 |
| `supplier_id` | text | - | 0 |
| `bid_date` | text | date | 0 |
| `currency` | text | - | 0 |
| `unit_price_fc` | number | supplier currency | 0 |
| `fx_rate` | number | share | 0 |
| `landed_unit_price_pkr` | number | PKR | 0 |
| `quoted_lead_time_days` | integer | days | 0 |
| `validity_days` | integer | days | 0 |
| `technically_compliant` | integer | - | 0 |
| `rank` | integer | - | 0 |

## bid_evaluations.csv

One row is one bid evaluation. 6,499 rows, 8 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `evaluation_id` | text | - | 0 |
| `bid_id` | text | - | 0 |
| `rfq_id` | text | - | 0 |
| `evaluated_on` | text | date | 0 |
| `technical_score` | number | - | 0 |
| `commercial_score` | number | - | 0 |
| `total_score` | number | - | 0 |
| `evaluation_weights` | text | - | 0 |

## sourcing_awards.csv

One row is one award (contracts may split an award). 2,715 rows, 13 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `award_id` | text | - | 0 |
| `rfq_id` | text | - | 0 |
| `bid_id` | text | - | 0 |
| `supplier_id` | text | - | 0 |
| `award_date` | text | date | 0 |
| `material_id` | text | - | 0 |
| `awarded_share` | number | share | 0 |
| `awarded_unit_price_fc` | number | supplier currency | 0 |
| `currency` | text | - | 0 |
| `awarded_landed_unit_price_pkr` | number | PKR | 0 |
| `estimated_unit_price_pkr` | number | PKR | 0 |
| `override_of_top_bid` | integer | - | 0 |
| `override_reason` | text | - | 2564 |

## po_headers.csv

One row is one purchase order. 6,798 rows, 16 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `po_id` | text | - | 0 |
| `supplier_id` | text | - | 0 |
| `site_id` | text | - | 0 |
| `buyer_id` | text | - | 0 |
| `po_type` | text | - | 0 |
| `sourcing_method` | text | - | 0 |
| `created_on` | text | date | 0 |
| `approved_on` | text | date | 0 |
| `issued_on` | text | date | 0 |
| `currency` | text | - | 0 |
| `fx_rate_at_po` | number | - | 0 |
| `payment_terms_days` | integer | days | 0 |
| `incoterm` | text | - | 0 |
| `approval_levels` | integer | - | 0 |
| `header_value_fc` | number | supplier currency | 0 |
| `header_value_pkr` | number | PKR | 0 |

## po_lines.csv

One row is one PO line. 10,000 rows, 29 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `po_line_id` | text | - | 0 |
| `po_id` | text | - | 0 |
| `po_line_no` | integer | - | 0 |
| `pr_line_id` | text | - | 0 |
| `material_id` | text | - | 0 |
| `bom_id` | text | - | 9076 |
| `bom_version` | number | - | 9076 |
| `equipment_id` | text | - | 5072 |
| `site_id` | text | - | 0 |
| `supplier_id` | text | - | 0 |
| `sourcing_method` | text | - | 0 |
| `contract_id` | text | - | 8894 |
| `award_id` | text | - | 6353 |
| `ordered_qty` | number | - | 0 |
| `uom` | text | - | 0 |
| `currency` | text | - | 0 |
| `unit_price_fc` | number | supplier currency | 0 |
| `contract_price_fc` | number | supplier currency | 8894 |
| `fx_rate_at_po` | number | - | 0 |
| `unit_price_landed_pkr` | number | PKR | 0 |
| `standard_price_pkr` | number | PKR | 0 |
| `pr_estimated_price_pkr` | number | PKR | 0 |
| `line_value_fc` | number | supplier currency | 0 |
| `line_value_pkr` | number | PKR | 0 |
| `promised_lead_time_days` | integer | days | 0 |
| `required_by` | text | date | 0 |
| `promised_date` | text | date | 0 |
| `priority` | text | - | 0 |
| `line_status` | text | - | 0 |

## po_approval_history.csv

One row is one PO approval step. 11,362 rows, 8 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `po_approval_id` | text | - | 0 |
| `po_id` | text | - | 0 |
| `approval_level` | integer | - | 0 |
| `approver_role` | text | - | 0 |
| `submitted_on` | text | date | 0 |
| `decided_on` | text | date | 0 |
| `decision` | text | - | 0 |
| `comment` | text | - | 10475 |

## shipments_asn.csv

One row is one shipment notice. 10,038 rows, 10 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `asn_id` | text | - | 0 |
| `po_line_id` | text | - | 0 |
| `supplier_id` | text | - | 0 |
| `ship_date` | text | date | 0 |
| `shipped_qty` | number | - | 0 |
| `mode` | text | - | 0 |
| `carrier` | text | - | 0 |
| `port_arrival_date` | text | date | 6947 |
| `eta_site` | text | - | 0 |
| `bill_of_lading` | text | - | 6947 |

## grn_headers.csv

One row is one goods receipt. 11,258 rows, 7 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `grn_id` | text | - | 0 |
| `site_id` | text | - | 0 |
| `supplier_id` | text | - | 0 |
| `received_on` | text | date | 0 |
| `asn_id` | text | - | 1220 |
| `receipt_type` | text | - | 0 |
| `store_keeper` | text | - | 0 |

## grn_lines.csv

One row is one receipt line. 11,258 rows, 11 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `grn_line_id` | text | - | 0 |
| `grn_id` | text | - | 0 |
| `po_line_id` | text | - | 0 |
| `material_id` | text | - | 0 |
| `received_qty` | number | - | 0 |
| `accepted_qty` | number | - | 0 |
| `rejected_qty` | number | - | 0 |
| `pending_inspection_qty` | number | - | 0 |
| `uom` | text | - | 0 |
| `received_on` | text | date | 0 |
| `inspection_status` | text | - | 0 |

## quality_inspections.csv

One row is one inspection. 10,038 rows, 8 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `inspection_id` | text | - | 0 |
| `grn_line_id` | text | - | 0 |
| `inspected_on` | text | date | 53 |
| `sample_size` | number | - | 0 |
| `defects_found` | integer | - | 0 |
| `result` | text | - | 0 |
| `inspector_id` | text | - | 0 |
| `method` | text | - | 0 |

## ncr_cases.csv

One row is one non-conformance report. 264 rows, 18 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `ncr_id` | text | - | 0 |
| `inspection_id` | text | - | 0 |
| `grn_line_id` | text | - | 0 |
| `po_line_id` | text | - | 0 |
| `supplier_id` | text | - | 0 |
| `material_id` | text | - | 0 |
| `severity` | text | - | 0 |
| `defect_narrative` | text | - | 0 |
| `affected_qty` | number | - | 0 |
| `raised_on` | text | date | 0 |
| `supplier_informed_on` | text | date | 1 |
| `supplier_acknowledged_on` | text | date | 1 |
| `supplier_response_on` | text | date | 3 |
| `supplier_response` | text | - | 3 |
| `corrective_action` | text | - | 11 |
| `resolved_on` | text | date | 11 |
| `status` | text | - | 0 |
| `disposition` | text | - | 0 |

## supplier_communications.csv

One row is one message to or from a supplier. 1,836 rows, 9 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `communication_id` | text | - | 0 |
| `supplier_id` | text | - | 0 |
| `ncr_id` | text | - | 796 |
| `po_line_id` | text | - | 0 |
| `sent_on` | text | date | 0 |
| `direction` | text | - | 0 |
| `channel` | text | - | 0 |
| `topic` | text | - | 0 |
| `summary` | text | - | 0 |

## invoice_headers.csv

One row is one supplier invoice. 9,987 rows, 14 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `invoice_id` | text | - | 0 |
| `supplier_id` | text | - | 0 |
| `supplier_invoice_no` | text | - | 0 |
| `site_id` | text | - | 0 |
| `invoice_date` | text | date | 0 |
| `received_on` | text | date | 0 |
| `currency` | text | - | 0 |
| `fx_rate_at_invoice` | number | - | 0 |
| `net_fc` | number | supplier currency | 0 |
| `tax_fc` | number | supplier currency | 0 |
| `gross_fc` | number | supplier currency | 0 |
| `payment_terms_days` | integer | days | 0 |
| `due_date` | text | date | 0 |
| `payment_instrument` | text | - | 0 |

## invoice_lines.csv

One row is one invoice line. 11,198 rows, 14 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `invoice_line_id` | text | - | 0 |
| `invoice_id` | text | - | 0 |
| `po_line_id` | text | - | 0 |
| `grn_line_id` | text | - | 0 |
| `material_id` | text | - | 0 |
| `billed_qty` | number | - | 0 |
| `billed_unit_price_fc` | number | supplier currency | 0 |
| `po_unit_price_fc` | number | supplier currency | 0 |
| `agreed_discount_pct` | number | share | 0 |
| `realised_discount_pct` | number | share | 0 |
| `line_net_fc` | number | supplier currency | 0 |
| `tax_rate` | number | share | 0 |
| `tax_fc` | number | supplier currency | 0 |
| `line_gross_fc` | number | supplier currency | 0 |

## three_way_match_exceptions.csv

One row is one match exception. 514 rows, 11 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `exception_id` | text | - | 0 |
| `invoice_line_id` | text | - | 0 |
| `invoice_id` | text | - | 0 |
| `po_line_id` | text | - | 0 |
| `exception_type` | text | - | 0 |
| `variance_fc` | number | supplier currency | 0 |
| `currency` | text | - | 0 |
| `detected_on` | text | date | 0 |
| `resolution` | text | - | 0 |
| `resolved_on` | text | date | 34 |
| `payment_blocked` | integer | - | 0 |

## credit_debit_notes.csv

One row is one credit or debit note. 604 rows, 10 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `note_id` | text | - | 0 |
| `note_type` | text | - | 0 |
| `invoice_id` | text | - | 0 |
| `invoice_line_id` | text | - | 0 |
| `po_line_id` | text | - | 0 |
| `supplier_id` | text | - | 0 |
| `reason` | text | - | 0 |
| `amount_fc` | number | supplier currency | 0 |
| `currency` | text | - | 0 |
| `issued_on` | text | date | 0 |

## payment_headers.csv

One row is one payment. 2,537 rows, 9 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `payment_id` | text | - | 0 |
| `supplier_id` | text | - | 0 |
| `payment_date` | text | date | 0 |
| `method` | text | - | 0 |
| `currency` | text | - | 0 |
| `amount_fc` | number | supplier currency | 0 |
| `fx_rate` | number | share | 0 |
| `amount_pkr` | number | PKR | 0 |
| `payment_run` | text | - | 0 |

## payment_allocations.csv

One row is one allocation of a payment to an invoice. 9,978 rows, 7 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `allocation_id` | text | - | 0 |
| `payment_id` | text | - | 0 |
| `invoice_id` | text | - | 0 |
| `amount_fc` | number | supplier currency | 0 |
| `currency` | text | - | 0 |
| `fx_rate_at_payment` | number | - | 0 |
| `amount_pkr` | number | PKR | 0 |

## p2p_po_line_fact.csv

One row is one PO line with every event totalled (dashboard table). 10,000 rows, 87 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `po_line_id` | text | - | 0 |
| `po_id` | text | - | 0 |
| `pr_line_id` | text | - | 0 |
| `pr_id` | text | - | 0 |
| `site_id` | text | - | 0 |
| `department_id` | text | - | 0 |
| `material_id` | text | - | 0 |
| `material_name` | text | - | 0 |
| `category` | text | - | 0 |
| `material_type` | text | - | 0 |
| `criticality` | text | - | 0 |
| `import_flag` | integer | - | 0 |
| `bom_id` | text | - | 9076 |
| `bom_version` | number | - | 9076 |
| `equipment_id` | text | - | 5072 |
| `work_order_id` | text | - | 5072 |
| `supplier_id` | text | - | 0 |
| `supplier_name` | text | - | 0 |
| `supplier_group` | text | - | 0 |
| `local_flag` | integer | - | 0 |
| `country` | text | - | 0 |
| `sourcing_method` | text | - | 0 |
| `contract_id` | text | - | 8894 |
| `award_id` | text | - | 6353 |
| `bids_received` | number | - | 7315 |
| `buyer_id` | text | - | 0 |
| `priority` | text | - | 0 |
| `demand_source` | text | - | 0 |
| `year` | text | - | 0 |
| `issue_month` | text | - | 0 |
| `pr_created_on` | text | date | 0 |
| `pr_approved_on` | text | date | 0 |
| `created_on` | text | date | 0 |
| `approved_on` | text | date | 0 |
| `issued_on` | text | date | 0 |
| `required_by` | text | date | 0 |
| `promised_date` | text | date | 0 |
| `first_receipt` | text | date | 494 |
| `last_receipt` | text | date | 494 |
| `ordered_qty` | number | - | 0 |
| `uom` | text | - | 0 |
| `received_qty` | number | - | 0 |
| `accepted_qty` | number | - | 0 |
| `rejected_qty` | number | - | 0 |
| `pending_inspection_qty` | number | - | 0 |
| `open_order_qty` | number | - | 0 |
| `invoiced_qty` | number | - | 0 |
| `currency` | text | - | 0 |
| `unit_price_fc` | number | supplier currency | 0 |
| `fx_rate_at_po` | number | - | 0 |
| `unit_price_landed_pkr` | number | PKR | 0 |
| `standard_price_pkr` | number | PKR | 0 |
| `pr_estimated_price_pkr` | number | PKR | 0 |
| `committed_pkr` | number | PKR | 0 |
| `received_value_pkr` | number | PKR | 0 |
| `open_order_value_pkr` | number | PKR | 0 |
| `invoiced_net_pkr` | number | PKR | 0 |
| `invoiced_gross_pkr` | number | PKR | 0 |
| `credit_notes_pkr` | number | PKR | 0 |
| `debit_notes_pkr` | number | PKR | 0 |
| `paid_pkr` | number | PKR | 0 |
| `open_ap_pkr` | number | PKR | 0 |
| `overdue_ap_pkr` | number | PKR | 0 |
| `ppv_pkr` | number | PKR | 0 |
| `committed_saving_pkr` | number | PKR | 0 |
| `realised_saving_pkr` | number | PKR | 0 |
| `leakage_pkr` | number | PKR | 0 |
| `off_contract_premium_pkr` | number | PKR | 0 |
| `emergency_premium_pkr` | number | PKR | 0 |
| `contract_price_fc` | number | supplier currency | 8894 |
| `pr_approval_days` | integer | days | 0 |
| `pr_to_po_days` | integer | days | 0 |
| `po_approval_days` | integer | days | 0 |
| `promised_lead_time_days` | integer | days | 0 |
| `actual_lead_time_days` | number | days | 494 |
| `delay_days` | number | days | 494 |
| `otif` | number | - | 622 |
| `otif_due` | integer | - | 0 |
| `late_open` | integer | - | 0 |
| `critical_late_days` | integer | days | 0 |
| `receipts` | number | - | 0 |
| `invoice_lines` | number | - | 0 |
| `match_exceptions` | number | - | 0 |
| `ncr_count` | number | - | 0 |
| `contract_compliant` | number | - | 8872 |
| `addressable` | integer | - | 0 |
| `line_status` | text | - | 0 |

## fx_rates_monthly.csv

One row is one month. 24 rows, 5 columns.

| Column | Type | Unit | Blanks |
|---|---|---|---|
| `month` | text | - | 0 |
| `USD_PKR` | number | - | 0 |
| `EUR_PKR` | number | - | 0 |
| `CNY_PKR` | number | - | 0 |
| `provenance` | text | - | 0 |
