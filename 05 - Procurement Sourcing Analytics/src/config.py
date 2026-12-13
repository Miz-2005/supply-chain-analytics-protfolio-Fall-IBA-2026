"""Single source of truth for Milestone 4 inputs. Provenance tags: REAL / DERIVED / ASSUMED / SYNTHETIC (see docs/01)."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DATA, OUT, BOMD = ROOT/"data", ROOT/"outputs", ROOT/"00_BOM"
SEED = 42
DISCLAIMER = "Illustrative model built from public information and synthetic data. Not company internal data."
START, END, SNAPSHOT = "2024-01-01", "2025-12-31", "2025-12-31"
N_PO_LINES = 10_000
PRODUCT, BAG_T = "FG_UREA_50KG", 0.05
# Sites (REAL plants; HO address REAL (verify) from a tender aggregator)
SITES = {"P1":("Daharki Base Plant planning unit","Sadiqabad, Punjab","PLANT"),"P2":("Daharki EnVen planning unit A","Ghotki, Sindh","PLANT"),
         "P3":("Daharki EnVen planning unit B","Karachi, Sindh","PLANT"),"HO":("Head Office","Karachi, Sindh","OFFICE")}
DEPTS = {"PROD":"Production","MAINT":"Maintenance","BAG":"Bagging and dispatch","TECH":"Technical services and laboratory","HSE":"Health, safety and environment","PROC":"Procurement"}
# BOM v1.0 (Milestone 2), kept unchanged at the finished-product cost level
GAS_PRICE = 1_597                      # PKR/MMBtu; REAL (verify): fuel-gas rate in press reports; feed gas may be Rs 597
GAS_PER_T = {"P1":24.5,"P2":24.8,"P3":27.0}
BAG_PKR, BAG_LOSS = 85, 0.005
UF_KG_T, UF_PKR_KG = 4.5, 210
OTHER_VAR_T = 3_200
def v10_cost(p): return GAS_PER_T[p]*GAS_PRICE + 20*(1+BAG_LOSS)*BAG_PKR + UF_KG_T*UF_PKR_KG + OTHER_VAR_T
# FX: REAL anchor "around PKR/USD 280, stable during 2025" (EFERT briefing, slide 3); monthly path SYNTHETIC
USD_PKR0, EUR_USD, CNY_USD = 280.0, 1.08, 0.138
GST_GOODS, PST_SERVICES = 0.18, 0.16      # REAL (verify) 18% federal; services 16% ASSUMED (provincial 13-16%)
INFLATION_M = 0.005                      # ASSUMED local price drift per month
SOURCING_WEIGHTS = (0.4, 0.6)            # technical, commercial; ASSUMED
RFQ_THRESHOLD_PKR = 500_000              # ASSUMED: competitive RFQ above this estimated value
APPROVAL_LIMITS = [(1_000_000,1),(10_000_000,2),(float("inf"),3)]   # ASSUMED delegation of authority
HOLD_RATE = 0.18                         # same as Milestone 3
UREA_MARGIN_PKR_T = 25_000               # ASSUMED contribution lost per tonne of urea not bagged (shortage cost)
# sourcing model (all ASSUMED unless noted)
FAIL_PROB = {"LOW":0.02,"MEDIUM":0.05,"HIGH":0.10}      # chance a supplier is out for a quarter in a year
OUTAGE_MONTHS = 3
SURGE = 1.20                 # other suppliers can run at 120% of their capacity rate in a crisis
SURGE_PREMIUM, SPOT_PREMIUM, SPOT_SHARE = 0.10, 0.35, 0.25
DEFECT_COST_MULT = 1.5       # cost of a rejected unit = 1.5 x its price (scrap, handling, re-inspection)
LATE_COST_MULT = 0.15        # expediting and disruption cost per late unit, x price
Z_LT = 1.645
MAX_SHARE, MIN_SHARE = 0.60, 0.15
SHORTAGE_IMPACT = {"PKG_001":1.0,"CH-prill conditioner":0.3,"CH-MDEA":1.0,"CT-SYN":1.0}   # share of the urea margin lost per unit short
