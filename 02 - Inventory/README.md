# EFERT Inventory Management Analytics — MGT-353 Portfolio Milestone 2

**Company:** Engro Fertilizers Limited (EFERT)  
**Selected product:** Engro Urea 50 kg bag  
**Course:** Supply Chain Analytics (MGT-353), IBA Karachi  
**GitHub location:** https://github.com/Miz-2005/supply-chain-analytics-protfolio-Fall-IBA-2026/tree/main/02%20-%20Inventory  

> Illustrative model built from public information and synthetic data. Not company internal data.

## What this project does

This project builds a product-specific inventory analytics system for Engro Urea 50 kg. It uses an approved illustrative BOM v1.0, a reproducible 36-month synthetic relational dataset (seed 42), inventory-policy calculations, seven required scenarios, three management dashboards, and an independently checked management recommendation.

The preferred **controlled regional policy candidate** is a **98% service-level reorder point with replenishment lots around 2× EOQ**, subject to validation with real EFERT operating data. The broader diagnostic result is that most 2026 lost sales in the synthetic model are linked to central finished-goods / structural supply-buffer shortage, so regional ROP changes alone cannot eliminate the service gap.

## Files to open first

1. `excel/EFERT_Inventory_Analytics_Workbook_FINAL.xlsx` — main Excel analysis and three dashboards.
2. `docs/EFERT_Inventory_Management_Recommendation.docx` — 1–2 page management recommendation.
3. `dashboards/Dashboard_Inventory_Manager.png`, `dashboards/Dashboard_COO.png`, `dashboards/Dashboard_CEO.png` — dashboard exports.
4. `00_BOM/BOM_PROMPT_AND_APPROVAL.md` — BOM prompt, review, correction and approval record.
5. `validation/EFERT_Validation_and_Audit.zip` — detailed validation, independent checks, analytics and AI-correction evidence.

## Compact repository structure

```text
02 - Inventory/
├── 00_BOM/
│   ├── BOM_v1.0.zip
│   └── BOM_PROMPT_AND_APPROVAL.md
├── src/
│   ├── inventory_generator.py
│   ├── reproduce.py
│   └── package_submission.py
├── data/
│   ├── DATA_DICTIONARY.csv
│   ├── KPI_CATALOGUE.csv
│   ├── SAMPLE_SYNTHETIC_DATA.csv
│   ├── dashboard_fact_2026.csv
│   └── EFERT_Project_Data.zip
├── excel/
│   └── EFERT_Inventory_Analytics_Workbook_FINAL.xlsx
├── dashboards/
│   ├── Dashboard_Inventory_Manager.png
│   ├── Dashboard_COO.png
│   └── Dashboard_CEO.png
├── docs/
│   ├── EFERT_Inventory_Management_Recommendation.docx
│   └── POWER_QUERY_WORKFLOW.md
├── validation/
│   └── EFERT_Validation_and_Audit.zip
├── README.md
└── requirements.txt
```

This keeps the repository readable while leaving the detailed relational CSVs and validation outputs available inside the two support archives.

## Approved BOM v1.0

The selected product is `FG_UREA_50KG`. The approved physical finished-good BOM keeps **50.000 kg of urea** as the embedded finished content, with a laminated PP bag and stitching thread in the base configuration. The PE liner is an alternate assumption, not a mandatory base component. Process inputs, utilities, equipment and MRO are kept outside the physical finished-good BOM. The approved BOM archive also contains the material/equipment masters, process map, cost roll-up, evidence/assumption registers, BOM validation and the 1,000-bag requirements explosion.

## Core synthetic dataset

- Simulation period: **1 Jan 2024–31 Dec 2026**.
- Random seed: **42**.
- Daily finished-product demand observations: **16,440**.
- Daily inventory records: **30,688**.
- Replenishment orders: approximately **2,610** in the corrected final generator.
- All simulated operational rows are labelled `[SYNTHETIC]`.
- Company-wide urea sales are used only as a scale proxy for the selected teaching SKU; this is not a claim about actual SKU-level EFERT demand.

`SAMPLE_SYNTHETIC_DATA.csv` exposes a small sample for GitHub inspection. The full generated operational tables are inside `EFERT_Project_Data.zip`.

## Reproduce the data

From this folder:

```bash
python -m pip install -r requirements.txt
python src/reproduce.py
```

`reproduce.py` extracts the approved BOM into a temporary workspace, runs the seed-42 generator twice, verifies deterministic generated CSV bytes, checks the 73 generator integrity tests plus determinism and BOM preservation (75 total checks), checks 16 realism tests, and confirms that the approved BOM remains unchanged.

## Main analytical methods

The project calculates or supports:

- average daily demand and sample standard deviation;
- actual replenishment lead-time mean and variability;
- variable-demand / variable-lead-time safety stock;
- reorder point (ROP);
- EOQ and lot-size implications;
- fill rate, lost sales and stockout diagnostics;
- inventory turns and days of supply;
- ABC/XYZ classification;
- supplier reliability;
- slow-mover / excess proxies;
- baseline-vs-improved controlled policy comparison;
- required sensitivity/scenario analysis.

The safety-stock model uses:

`σDLT = sqrt(Lσd² + d̄²σL²)`

and:

`Safety Stock = Z × σDLT`

`ROP = d̄ × L + Safety Stock`

`EOQ = sqrt(2DS/H)`

## When classical safety-stock / EOQ assumptions can fail

- **Intermittent MRO demand:** the normal-demand assumption is weak for lumpy zero-heavy demand, so MRO is treated separately from steady packaging consumption.
- **Demand/lead-time correlation:** the variable-lead-time formula assumes independence. Positive correlation would make the calculated buffer too low.
- **Perishability / expiry:** classical EOQ/ROP does not track shelf life; true aging would require lot/batch receipt-vintage data.
- **EOQ limitations:** EOQ assumes stable demand/costs and does not optimize service, transfer capacity or central supply reliability. In the controlled test, pure EOQ fragmented transfers too aggressively, which is why the preferred candidate uses a moderate lot around 2×EOQ.

## Required scenario set

1. Lead time +30%
2. Demand volatility +25%
3. Service target 90%
4. Service target 95%
5. Service target 98%
6. Holding cost +20%
7. Supplier disruption

## Dashboard-ready fact table

`dashboard_fact_2026.csv` is a compact monthly network fact table with the documented grain:

**month × finished SKU × network**

It supports trend views for demand, fulfillment, lost sales, fill rate and regional inventory. Detailed location/material KPI outputs remain inside the validation/audit archive and the Excel workbook.

## Excel / Power Query / dashboard note

`POWER_QUERY_WORKFLOW.md` documents the required Data > Get Data workflow, data types, stable-key relationships, missing-value handling and reconciliation controls. The workbook includes Excel-table filters and dropdown-driven dashboard interactivity, plus explicit monthly **trend views** on all three audience dashboards.

The generated workbook does not contain native Power Query connection objects or native Pivot slicer objects; those UI objects are best created in desktop Excel. The documented workflow and the visible source files allow the same transformations and relationships to be recreated transparently.

## Key management findings

- 2026 synthetic network fill rate: approximately **96.19%**.
- 2026 synthetic lost sales: approximately **1.765 million bags**.
- About **78%** of lost sales are diagnostically linked to central FG / structural supply-buffer shortage and about **22%** to regional replenishment delay.
- Preferred controlled regional candidate: **98% ROP + ~2×EOQ**.
- In the controlled replay, the candidate reduces lost sales, average regional inventory and modeled relevant cost, but increases transfer-order frequency materially.
- Lead-time deterioration and supplier disruption create larger buffer pressure than ordinary increases in demand volatility in the tested scenarios.

## Aging limitation

The aggregate daily inventory ledger does not contain receipt-lot/batch vintage. Therefore the project does **not** fabricate true lot aging. It uses labelled slow-mover / excess proxies and states the limitation explicitly. Real aging would require batch/lot receipt dates and remaining quantities.

## AI integrity

AI was used for data design, coding support and documentation, but generated outputs were executed and challenged. Major corrections include the BOM review/approval cycle, the supplementary MRO master-data extension, and `REALISM_CORRECTION_003`, which fixed avoidable production under-utilisation that was confounding the inventory-policy analysis. Detailed AI-use and correction evidence is in `EFERT_Validation_and_Audit.zip`.

## Before implementation with real EFERT data

The most important replacements would be actual SKU/location dispatch history, plant production/downtime, warehouse and batch inventory, supplier PO/receipt history, contractual lead times/MOQs, standard costs, packaging specifications/losses and MRO failure/spare-use records.
