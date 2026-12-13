# EFERT — Engro Urea 50 kg Distribution Network Optimisation

**IBA Karachi | Supply Chain Analytics (MGT-353) | Portfolio Milestone 3**

> Illustrative model built from public information and synthetic data. Not company internal data.

## Scope
Company: **Engro Fertilizers Limited (PSX: EFERT)**. Product: **Engro Urea 50 kg bag** (`FG_UREA_50KG`). The model carries forward the approved Milestone 2 BOM v1.0: 50 kg per bag, 20 bags per tonne, and the Daharki production anchor of 975 KT/year Base + 1,300 KT/year EnVen = **2.275 Mt/year**.

Public sales anchors are **2.033 Mt in 2024** and **2.314 Mt in 2025**. Synthetic zone demand, shipments, lanes, DC economics and service outcomes are clearly labelled synthetic/assumed.

## What the model does
- Generates **18,665 synthetic shipment/order-lane records** across 24 months and 13 demand zones.
- Builds 6 speculative DC options and a complete lane/distance/rate master.
- Compares an illustrative as-is allocation rule with re-routing and exact location-allocation optimisation.
- Solves the six-site binary location problem by exhaustive enumeration of all 64 footprints; each footprint is evaluated by a SciPy HiGHS LP.
- Runs the required fuel +15%, demand +20%, plant outage, DC unavailable and volume-discount scenarios plus top-assumption sensitivity.
- Reconciles the model with **30/30 validation checks** and three independent calculations.

## Base-case decision
The cheap illustrative baseline costs **PKR 129.25bn/year** but only **82.9%** of served volume is within the service window. Re-routing using the same illustrative DC footprint reaches **90.6%** but costs **PKR 130.38bn**. The robust candidate footprint (`D2 D3 D5 D6`) costs **PKR 130.29bn**, around **PKR 1.04bn more than the baseline**, while maintaining the 90.6% service floor.

**Recommendation:** first pilot re-routing and validate real lane/DC costs. Treat the site changes as a second-stage option because the incremental footprint benefit versus re-routing alone is only about **PKR 90m/year** in the synthetic base case and reverses under some sensitivities.

## Reproduce
```bash
pip install -r requirements.txt
python src/generate_data.py
python src/model.py
python src/validate.py
```

Seed: **42**.

## Main files
- `data/`: normalized synthetic/master CSVs
- `outputs/`: LP/location results, scenarios, sensitivity, validation and checks
- `excel/EFERT_EngroUrea_Network_Model.xlsx`: management workbook and dashboards
- `dashboards/`: dashboard PNG exports
- `docs/`: evidence, data dictionary, KPI catalogue, formulation, results, limitations and AI-use log
- `reports/Management_Recommendation.docx`, `reports/Management_Recommendation.pdf`: 1–2 page management recommendation
- `submission/SUBMISSION_CHECKLIST.md`, `submission/FINAL_FILE_MANIFEST.csv`: submission checklist and file manifest

## GitHub
https://github.com/Miz-2005/supply-chain-analytics-protfolio-Fall-IBA-2026
