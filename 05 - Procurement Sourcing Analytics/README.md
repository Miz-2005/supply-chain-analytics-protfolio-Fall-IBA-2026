# Engro Urea procurement and sourcing analytics

**Engro Fertilizers Limited (PSX: EFERT)** | **Engro Urea 50 kg** | IBA Karachi MGT-353 | Portfolio Milestone 4

> Illustrative model built from public information and synthetic data. Not company internal data.

Repository: **https://github.com/Miz-2005/supply-chain-analytics-protfolio-Fall-IBA-2026**

## What this submission contains
Exactly **10,000 synthetic PO-line records** with linked PR, RFQ/bid/award, PO approval, shipment/ASN, GRN, quality/NCR, invoice, three-way-match, credit/debit-note and payment events. The physical product structure reuses the approved Milestone 2 `BOM_UREA50_V1` v1.0; process consumables and machine/MRO spares are linked separately rather than misclassified as finished-product ingredients.

## Decision story
The model compares current-style sourcing with lower-cost and robust supplier-share choices under supplier failure, FX +15%, material cost +12%, doubled defects and promised lead time +25%. The recommendation is a **controlled rebalancing of critical packaging/process/MRO sourcing**, combined with reduction of emergency and off-contract buying. Because every transaction is synthetic, the model is a decision prototype rather than a claim about EFERT's actual suppliers, prices or savings.

## Reproduce / verify
- Seed: **42**
- `src/` contains generation, analysis, sourcing, validation and deterministic EFERT conversion logic.
- `outputs/validation_results.csv` contains the final submitted checks.
- `outputs/hand_checks.csv` contains three independent recalculations.

## Main files
- `excel/EFERT_EngroUrea_Procurement_Model.xlsx`
- `dashboards/` three management dashboard PNGs
- `reports/Management_Recommendation.docx` and `reports/Management_Recommendation.pdf`
- `submission/SUBMISSION_CHECKLIST.md`, `submission/FINAL_SUBMISSION_AUDIT.md`, and `submission/FINAL_FILE_MANIFEST.csv`
- `00_BOM/` approved BOM and mandatory BOM evidence
- `data/` 28 linked normalized tables
- `docs/` evidence, assumptions, KPI catalogue, method, results, validation, limitations and AI log

## Important limitation
Supplier identities, PO/GRN/invoice/payment events, prices, lead times and performance are synthetic. Daharki planning-unit splits are explicitly ASSUMED; the public capacity anchor is the aggregate Daharki complex used elsewhere in the portfolio.
