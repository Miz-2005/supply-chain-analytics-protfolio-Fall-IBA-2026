# Repository Reorganization Context Log

**Repository:** `supply-chain-analytics-protfolio-Fall-IBA-2026`  
**Date:** 2026-12-13  
**Purpose:** Complete audit trail of all subfolder reorganizations, new-content placements, file renames, and script/README path updates so any or all changes can be cleanly reverted if needed.

---

## Quick Revert Instructions (Git)

### 1. Revert Everything Back to Original `HEAD` (Before All Changes)
If changes have **not** been committed yet:
```powershell
git reset --hard HEAD
git clean -fd
```
> **Note:** On Windows, `HEAD` contains two folders with trailing spaces (`05 - Procurement Sourcing Analytics /` and `Capstone Project /`) that prevent a standard full checkout. If `git reset --hard HEAD` fails on those two paths, restore individual folders with `git checkout HEAD -- "<folder>"`.

If changes **have** been committed (replace `<commit-hash>` with the reorganization commit):
```powershell
git revert <commit-hash>
```

### 2. Revert a Single Main Folder Only
To revert a specific folder back to `HEAD` (before committing):
```powershell
git reset HEAD -- "<Main Folder>"
git checkout HEAD -- "<Main Folder>"
git clean -fd -- "<Main Folder>"
```
Example:
```powershell
git reset HEAD -- "02 - Inventory"
git checkout HEAD -- "02 - Inventory"
git clean -fd -- "02 - Inventory"
```

---

## Phase 1: Internal Subfolder Reorganization (No Cross-Folder File Moves)

### `00 - Initial Work/`
| Original Path | New Path | Action |
|---|---|---|
| `00 - Initial Work/SCA Lab 0.ipynb` | `00 - Initial Work/notebooks/SCA Lab 0.ipynb` | Moved |
| `00 - Initial Work/Supply Chain Mapping/*` | *(unchanged)* | Preserved |
| `00 - Initial Work/00 - README.md` | *(unchanged)* | Preserved |

---

### `01 - Forecasting/`
| Original Path | New Path | Action |
|---|---|---|
| `01 - Forecasting/MGT353_Forecasting_M1_Mustafa_Mirza_EFERT_Data.xlsx` | `01 - Forecasting/data/MGT353_Forecasting_M1_Mustafa_Mirza_EFERT_Data.xlsx` | Moved |
| `01 - Forecasting/MGT353_Forecasting_M1_Mustafa_Mirza_EFERT_Analysis.ipynb` | `01 - Forecasting/notebooks/MGT353_Forecasting_M1_Mustafa_Mirza_EFERT_Analysis.ipynb` | Moved |
| `01 - Forecasting/MGT353_Forecasting_M1_Mustafa_Mirza_EFERT_Dashboard.html` | `01 - Forecasting/dashboards/MGT353_Forecasting_M1_Mustafa_Mirza_EFERT_Dashboard.html` | Moved |
| `01 - Forecasting/MGT353_Forecasting_M1_Mustafa_Mirza_EFERT_Dashboard.png` | `01 - Forecasting/dashboards/MGT353_Forecasting_M1_Mustafa_Mirza_EFERT_Dashboard.png` | Moved |
| `01 - Forecasting/MGT353_Forecasting_M1_Mustafa_Mirza_EFERT_Executive_Memo.docx` | `01 - Forecasting/reports/MGT353_Forecasting_M1_Mustafa_Mirza_EFERT_Executive_Memo.docx` | Moved |
| `01 - Forecasting/MGT353_Forecasting_M1_Mustafa_Mirza_EFERT_Storyboard.pptx` | `01 - Forecasting/reports/MGT353_Forecasting_M1_Mustafa_Mirza_EFERT_Storyboard.pptx` | Moved |
| `01 - Forecasting/MGT353_Forecasting_M1_Mustafa_Mirza_EFERT_Validation_Note.docx` | `01 - Forecasting/validation/MGT353_Forecasting_M1_Mustafa_Mirza_EFERT_Validation_Note.docx` | Moved |
| `01 - Forecasting/MGT353_Forecasting_M1_Mustafa_Mirza_EFERT_AI_Use_Log.xlsx` | `01 - Forecasting/validation/MGT353_Forecasting_M1_Mustafa_Mirza_EFERT_AI_Use_Log.xlsx` | Moved |
| `01 - Forecasting/00 - README.md` | `01 - Forecasting/00 - README.md` | Edited (updated file path references to match subfolders) |

---

### `02 - Inventory/`
| Original Path | New Path | Action |
|---|---|---|
| `02 - Inventory/BOM_PROMPT_AND_APPROVAL.md` | `02 - Inventory/00_BOM/BOM_PROMPT_AND_APPROVAL.md` | Moved |
| `02 - Inventory/BOM_v1.0.zip` | `02 - Inventory/00_BOM/BOM_v1.0.zip` | Moved |
| `02 - Inventory/inventory_generator.py` | `02 - Inventory/src/inventory_generator.py` | Moved |
| `02 - Inventory/reproduce.py` | `02 - Inventory/src/reproduce.py` | Moved & Edited (`ROOT = Path(__file__).resolve().parent.parent`, updated docstring usage to `python src/reproduce.py`) |
| `02 - Inventory/package_submission.py` | `02 - Inventory/src/package_submission.py` | Moved & Edited (`ROOT = Path(__file__).resolve().parent.parent`) |
| `02 - Inventory/DATA_DICTIONARY.csv` | `02 - Inventory/data/DATA_DICTIONARY.csv` | Moved |
| `02 - Inventory/KPI_CATALOGUE.csv` | `02 - Inventory/data/KPI_CATALOGUE.csv` | Moved |
| `02 - Inventory/SAMPLE_SYNTHETIC_DATA.csv` | `02 - Inventory/data/SAMPLE_SYNTHETIC_DATA.csv` | Moved |
| `02 - Inventory/dashboard_fact_2026.csv` | `02 - Inventory/data/dashboard_fact_2026.csv` | Moved |
| `02 - Inventory/EFERT_Project_Data.zip` | `02 - Inventory/data/EFERT_Project_Data.zip` | Moved |
| `02 - Inventory/EFERT_Inventory_Analytics_Workbook_FINAL.xlsx` | `02 - Inventory/excel/EFERT_Inventory_Analytics_Workbook_FINAL.xlsx` | Moved |
| `02 - Inventory/Dashboard_CEO.png` | `02 - Inventory/dashboards/Dashboard_CEO.png` | Moved |
| `02 - Inventory/Dashboard_COO.png` | `02 - Inventory/dashboards/Dashboard_COO.png` | Moved |
| `02 - Inventory/Dashboard_Inventory_Manager.png` | `02 - Inventory/dashboards/Dashboard_Inventory_Manager.png` | Moved |
| `02 - Inventory/EFERT_Inventory_Management_Recommendation.docx` | `02 - Inventory/docs/EFERT_Inventory_Management_Recommendation.docx` | Moved |
| `02 - Inventory/POWER_QUERY_WORKFLOW.md` | `02 - Inventory/docs/POWER_QUERY_WORKFLOW.md` | Moved |
| `02 - Inventory/EFERT_Validation_and_Audit.zip` | `02 - Inventory/validation/EFERT_Validation_and_Audit.zip` | Moved |
| `02 - Inventory/README.md` | `02 - Inventory/README.md` | Edited (updated repository tree, file paths, and `python src/reproduce.py`) |

---

### `03 - Network Sourcing/`
Restored the 7-subfolder structure already documented in `03 - Network Sourcing/README.md`:

| Original Path | New Path | Action |
|---|---|---|
| `03 - Network Sourcing/download` | `03 - Network Sourcing/.gitignore` | Renamed (file contained `.gitignore` rules) |
| `03 - Network Sourcing/EFERT_Network_Optimisation_Original_Template.xlsx` | `03 - Network Sourcing/data/EFERT_Network_Optimisation_Original_Template.xlsx` | Moved |
| `03 - Network Sourcing/EFERT_Phase3_Data_Pack_Provisional.xlsx` | `03 - Network Sourcing/data/EFERT_Phase3_Data_Pack_Provisional.xlsx` | Moved |
| `03 - Network Sourcing/dc_costs.csv` | `03 - Network Sourcing/data/dc_costs.csv` | Moved |
| `03 - Network Sourcing/demand_monthly.csv` | `03 - Network Sourcing/data/demand_monthly.csv` | Moved |
| `03 - Network Sourcing/distances.csv` | `03 - Network Sourcing/data/distances.csv` | Moved |
| `03 - Network Sourcing/freight_rates.csv` | `03 - Network Sourcing/data/freight_rates.csv` | Moved |
| `03 - Network Sourcing/inventory_params.csv` | `03 - Network Sourcing/data/inventory_params.csv` | Moved |
| `03 - Network Sourcing/nodes.csv` | `03 - Network Sourcing/data/nodes.csv` | Moved |
| `03 - Network Sourcing/rules.csv` | `03 - Network Sourcing/data/rules.csv` | Moved |
| `03 - Network Sourcing/scenarios.csv` | `03 - Network Sourcing/data/scenarios.csv` | Moved |
| `03 - Network Sourcing/service.csv` | `03 - Network Sourcing/data/service.csv` | Moved |
| `03 - Network Sourcing/supply.csv` | `03 - Network Sourcing/data/supply.csv` | Moved |
| `03 - Network Sourcing/build_phase3.py` | `03 - Network Sourcing/src/build_phase3.py` | Moved |
| `03 - Network Sourcing/requirements.txt` | `03 - Network Sourcing/src/requirements.txt` | Moved |
| `03 - Network Sourcing/run_phase4.py` | `03 - Network Sourcing/src/run_phase4.py` | Moved & Edited (default `--input` and `--output` updated to `parent.parent / 'data'` and `'results'`) |
| `03 - Network Sourcing/switching_thresholds.py` | `03 - Network Sourcing/src/switching_thresholds.py` | Moved & Edited (`root = Path(__file__).resolve().parent.parent`) |
| `03 - Network Sourcing/test_phase4.py` | `03 - Network Sourcing/src/test_phase4.py` | Moved & Edited (`R = Path(__file__).resolve().parent.parent`) |
| `03 - Network Sourcing/annual_optimal_leg_flows.csv` | `03 - Network Sourcing/results/annual_optimal_leg_flows.csv` | Moved |
| `03 - Network Sourcing/annual_optimal_path_flows.csv` | `03 - Network Sourcing/results/annual_optimal_path_flows.csv` | Moved |
| `03 - Network Sourcing/annual_scenarios.csv` | `03 - Network Sourcing/results/annual_scenarios.csv` | Moved |
| `03 - Network Sourcing/five_assumption_sensitivity.csv` | `03 - Network Sourcing/results/five_assumption_sensitivity.csv` | Moved |
| `03 - Network Sourcing/independent_subset_validation.csv` | `03 - Network Sourcing/results/independent_subset_validation.csv` | Moved |
| `03 - Network Sourcing/monthly_cost_breakdown.csv` | `03 - Network Sourcing/results/monthly_cost_breakdown.csv` | Moved |
| `03 - Network Sourcing/numerical_audit.csv` | `03 - Network Sourcing/results/numerical_audit.csv` | Moved |
| `03 - Network Sourcing/summary.json` | `03 - Network Sourcing/results/summary.json` | Moved |
| `03 - Network Sourcing/switching_thresholds.csv` | `03 - Network Sourcing/results/switching_thresholds.csv` | Moved |
| `03 - Network Sourcing/EFERT_Network_Optimisation_Colab_V3.ipynb` | `03 - Network Sourcing/notebooks/EFERT_Network_Optimisation_Colab_V3.ipynb` | Moved |
| `03 - Network Sourcing/EFERT_Network_Intelligence_Dashboard.html` | `03 - Network Sourcing/dashboard/EFERT_Network_Intelligence_Dashboard.html` | Moved |
| `03 - Network Sourcing/data_snapshot.json` | `03 - Network Sourcing/dashboard/data_snapshot.json` | Moved |
| `03 - Network Sourcing/EFERT_Network_Map_V3.png` | `03 - Network Sourcing/assets/EFERT_Network_Map_V3.png` | Moved |
| `03 - Network Sourcing/executive_preview.png` | `03 - Network Sourcing/assets/executive_preview.png` | Moved |
| `03 - Network Sourcing/network_preview.png` | `03 - Network Sourcing/assets/network_preview.png` | Moved |
| `03 - Network Sourcing/Colab_V3_README.md` | `03 - Network Sourcing/docs/Colab_V3_README.md` | Moved |
| `03 - Network Sourcing/Master_Prompt_Network_Optimisation_Dashboard.md` | `03 - Network Sourcing/docs/Master_Prompt_Network_Optimisation_Dashboard.md` | Moved |
| `03 - Network Sourcing/QA_REPORT.txt` | `03 - Network Sourcing/docs/QA_REPORT.txt` | Moved |
| `03 - Network Sourcing/phase4_README.md` | `03 - Network Sourcing/docs/phase4_README.md` | Moved |
| `03 - Network Sourcing/phase4_run_log.txt` | `03 - Network Sourcing/docs/phase4_run_log.txt` | Moved |
| `03 - Network Sourcing/phase4_threshold_log.txt` | `03 - Network Sourcing/docs/phase4_threshold_log.txt` | Moved |

---

### `Data/`
| Original Path | New Path | Action |
|---|---|---|
| `Data/Synthtic/00 - README.md` | `Data/Synthetic/00 - README.md` | Moved (fixed `Synthtic` typo) |
| `Data/Synthtic/EFERT_Urea_Synthetic_Weekly_Demand.csv` | `Data/Synthetic/efert/EFERT_Urea_Synthetic_Weekly_Demand.csv` | Moved |
| `Data/Synthtic/Chenab_Motors_Procurement_Practice_Dataset.xlsx` | `Data/Synthetic/practice/Chenab_Motors_Procurement_Practice_Dataset.xlsx` | Moved |
| `Data/Real/00 - README.md` | *(unchanged)* | Preserved |

---

### Windows Trailing-Space Folder Fix
| Original Path (in remote `HEAD`) | New Path | Action |
|---|---|---|
| `05 - Procurement Sourcing Analytics /README.md` | `05 - Procurement Sourcing Analytics/` (populated in Phase 2) | Trimmed trailing space that prevented Windows NTFS checkout |
| `Capstone Project /README.md` | `Capstone Project/README.md` | Trimmed trailing space that prevented Windows NTFS checkout |

---

## Phase 2: Organizing Newly Added Milestone 3 & Milestone 4 Packages

Two full project folders were added at the repository root (`MGT353_Milestone3_EFERT_EngroUrea/` and `MGT353_Milestone4_EFERT_EngroUrea_Procurement/`) while the prior partial files in `04 - Distribution Network Optimisation/` and `05 - Procurement Sourcing Analytics/` were cleared.

### `MGT353_Milestone3_EFERT_EngroUrea/` → `04 - Distribution Network Optimisation/`
| Source Path | Destination Path | Action |
|---|---|---|
| `MGT353_Milestone3_EFERT_EngroUrea/.gitignore` | `04 - Distribution Network Optimisation/.gitignore` | Moved |
| `MGT353_Milestone3_EFERT_EngroUrea/README.md` | `04 - Distribution Network Optimisation/README.md` | Moved & Edited (updated `reports/` and `submission/` paths) |
| `MGT353_Milestone3_EFERT_EngroUrea/requirements.txt` | `04 - Distribution Network Optimisation/requirements.txt` | Moved |
| `MGT353_Milestone3_EFERT_EngroUrea/Management_Recommendation.docx` | `04 - Distribution Network Optimisation/reports/Management_Recommendation.docx` | Moved |
| `MGT353_Milestone3_EFERT_EngroUrea/Management_Recommendation.pdf` | `04 - Distribution Network Optimisation/reports/Management_Recommendation.pdf` | Moved |
| `MGT353_Milestone3_EFERT_EngroUrea/FINAL_FILE_MANIFEST.csv` | `04 - Distribution Network Optimisation/submission/FINAL_FILE_MANIFEST.csv` | Moved |
| `MGT353_Milestone3_EFERT_EngroUrea/SUBMISSION_CHECKLIST.md` | `04 - Distribution Network Optimisation/submission/SUBMISSION_CHECKLIST.md` | Moved |
| `MGT353_Milestone3_EFERT_EngroUrea/00_BOM/` | `04 - Distribution Network Optimisation/00_BOM/` | Moved (internal structure preserved) |
| `MGT353_Milestone3_EFERT_EngroUrea/dashboards/` | `04 - Distribution Network Optimisation/dashboards/` | Moved (internal structure preserved) |
| `MGT353_Milestone3_EFERT_EngroUrea/data/` | `04 - Distribution Network Optimisation/data/` | Moved (internal structure preserved) |
| `MGT353_Milestone3_EFERT_EngroUrea/docs/` | `04 - Distribution Network Optimisation/docs/` | Moved (internal structure preserved) |
| `MGT353_Milestone3_EFERT_EngroUrea/excel/` | `04 - Distribution Network Optimisation/excel/` | Moved (internal structure preserved) |
| `MGT353_Milestone3_EFERT_EngroUrea/notebooks/` | `04 - Distribution Network Optimisation/notebooks/` | Moved (internal structure preserved) |
| `MGT353_Milestone3_EFERT_EngroUrea/outputs/` | `04 - Distribution Network Optimisation/outputs/` | Moved (internal structure preserved) |
| `MGT353_Milestone3_EFERT_EngroUrea/src/` | `04 - Distribution Network Optimisation/src/` | Moved (internal structure preserved) |
| `MGT353_Milestone3_EFERT_EngroUrea/` | *(removed)* | Removed empty source directory |

---

### `MGT353_Milestone4_EFERT_EngroUrea_Procurement/` → `05 - Procurement Sourcing Analytics/`
| Source Path | Destination Path | Action |
|---|---|---|
| `MGT353_Milestone4_EFERT_EngroUrea_Procurement/.gitignore` | `05 - Procurement Sourcing Analytics/.gitignore` | Moved |
| `MGT353_Milestone4_EFERT_EngroUrea_Procurement/README.md` | `05 - Procurement Sourcing Analytics/README.md` | Moved & Edited (updated `reports/` and `submission/` paths) |
| `MGT353_Milestone4_EFERT_EngroUrea_Procurement/requirements.txt` | `05 - Procurement Sourcing Analytics/requirements.txt` | Moved |
| `MGT353_Milestone4_EFERT_EngroUrea_Procurement/Management_Recommendation.docx` | `05 - Procurement Sourcing Analytics/reports/Management_Recommendation.docx` | Moved |
| `MGT353_Milestone4_EFERT_EngroUrea_Procurement/Management_Recommendation.pdf` | `05 - Procurement Sourcing Analytics/reports/Management_Recommendation.pdf` | Moved |
| `MGT353_Milestone4_EFERT_EngroUrea_Procurement/FINAL_FILE_MANIFEST.csv` | `05 - Procurement Sourcing Analytics/submission/FINAL_FILE_MANIFEST.csv` | Moved |
| `MGT353_Milestone4_EFERT_EngroUrea_Procurement/FINAL_SUBMISSION_AUDIT.md` | `05 - Procurement Sourcing Analytics/submission/FINAL_SUBMISSION_AUDIT.md` | Moved |
| `MGT353_Milestone4_EFERT_EngroUrea_Procurement/SUBMISSION_CHECKLIST.md` | `05 - Procurement Sourcing Analytics/submission/SUBMISSION_CHECKLIST.md` | Moved |
| `MGT353_Milestone4_EFERT_EngroUrea_Procurement/00_BOM/` | `05 - Procurement Sourcing Analytics/00_BOM/` | Moved (internal structure preserved) |
| `MGT353_Milestone4_EFERT_EngroUrea_Procurement/dashboards/` | `05 - Procurement Sourcing Analytics/dashboards/` | Moved (internal structure preserved) |
| `MGT353_Milestone4_EFERT_EngroUrea_Procurement/data/` | `05 - Procurement Sourcing Analytics/data/` | Moved (internal structure preserved) |
| `MGT353_Milestone4_EFERT_EngroUrea_Procurement/docs/` | `05 - Procurement Sourcing Analytics/docs/` | Moved (internal structure preserved) |
| `MGT353_Milestone4_EFERT_EngroUrea_Procurement/excel/` | `05 - Procurement Sourcing Analytics/excel/` | Moved (internal structure preserved) |
| `MGT353_Milestone4_EFERT_EngroUrea_Procurement/inputs/` | `05 - Procurement Sourcing Analytics/inputs/` | Moved (internal structure preserved) |
| `MGT353_Milestone4_EFERT_EngroUrea_Procurement/notebooks/` | `05 - Procurement Sourcing Analytics/notebooks/` | Moved (internal structure preserved) |
| `MGT353_Milestone4_EFERT_EngroUrea_Procurement/outputs/` | `05 - Procurement Sourcing Analytics/outputs/` | Moved (internal structure preserved) |
| `MGT353_Milestone4_EFERT_EngroUrea_Procurement/src/` | `05 - Procurement Sourcing Analytics/src/` | Moved (`src/build_docs.py` updated to output `reports/Management_Recommendation.pdf`) |
| `MGT353_Milestone4_EFERT_EngroUrea_Procurement/` | *(removed)* | Removed empty source directory |

---

## Summary of Code & Documentation Edits

1. `01 - Forecasting/00 - README.md`: Updated file list paths to `data/`, `notebooks/`, `dashboards/`, `reports/`, and `validation/`.
2. `02 - Inventory/README.md`: Updated folder tree, file references, and run command (`python src/reproduce.py`).
3. `02 - Inventory/src/reproduce.py`: Updated `ROOT = Path(__file__).resolve().parent.parent` and docstring usage.
4. `02 - Inventory/src/package_submission.py`: Updated `ROOT = Path(__file__).resolve().parent.parent`.
5. `03 - Network Sourcing/src/run_phase4.py`: Updated default `--input` / `--output` from `parent` to `parent.parent`.
6. `03 - Network Sourcing/src/switching_thresholds.py`: Updated `root = Path(__file__).resolve().parent.parent`.
7. `03 - Network Sourcing/src/test_phase4.py`: Updated `R = Path(__file__).resolve().parent.parent`.
8. `04 - Distribution Network Optimisation/README.md`: Updated references for `reports/` and `submission/`.
9. `05 - Procurement Sourcing Analytics/README.md`: Updated references for `reports/` and `submission/`.
10. `05 - Procurement Sourcing Analytics/src/build_docs.py`: Updated `Management_Recommendation.pdf` output path and README table to `reports/Management_Recommendation.pdf`.
