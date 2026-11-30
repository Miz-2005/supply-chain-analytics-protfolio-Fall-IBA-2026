# EFERT Inventory Management Analytics — MGT-353

**Company:** Engro Fertilizers Limited (EFERT)  
**Product:** Engro Urea 50 kg  
**Course:** Supply Chain Analytics (MGT-353), IBA Karachi

This is an academic inventory analytics project built from public context, explicit assumptions and reproducible synthetic operational data. It is **not EFERT internal company data**.

## Main files
- `EFERT_Inventory_Analytics_Workbook_FINAL.xlsx` — main Excel analysis and three management dashboards.
- `EFERT_Inventory_Management_Recommendation.docx` — final 1–2 page management recommendation.
- `Dashboard_Inventory_Manager.png` — Inventory Manager dashboard export.
- `Dashboard_COO.png` — COO dashboard export.
- `Dashboard_CEO.png` — CEO dashboard export.
- `EFERT_Project_Data.zip` — approved BOM, evidence, assumptions, data dictionary and synthetic operational data.
- `EFERT_Generator.zip` — reproducible seed-42 Python generator and reproduction files.
- `EFERT_Validation_and_Audit.zip` — validation, scenario/analytics outputs, independent checks, AI correction log and Power Query workflow.

## Core result
The preferred controlled regional policy candidate is a **98% service-level ROP with replenishment lots around 2× EOQ**, subject to validation with real EFERT operating data. The broader finding is that most residual service loss in the synthetic 2026 model is associated with central supply/buffer constraints, so regional inventory policy alone cannot eliminate the service gap.

## Reproducibility
Extract `EFERT_Generator.zip` and run:

```bash
python -m pip install -r requirements.txt
python reproduce.py
```

The corrected model was validated with seed 42 and passed the final integrity and realism checks documented in `EFERT_Validation_and_Audit.zip`.
