"""Single source of truth for every input. Provenance: REAL / DERIVED / ASSUMED / SYNTHETIC.
Source codes (S1..) are defined in docs/01_evidence_pack.md."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "outputs"
SEED = 42
DISCLAIMER = ("Illustrative model built from public information and synthetic data. "
              "Not company internal data.")
PRODUCT, BAG_T = "FG_UREA_50KG", 0.05          # 1 bag = 50 kg; 20 bags = 1 tonne
SNAPSHOT = "2025-12-31"
# REAL: Engro Fertilizers Corporate Briefing Q4 2025, slides 9 and 14 (tonnes)
ANNUAL_SALES = {2024: 2_033_000, 2025: 2_314_000}
UNFILLED = {2024: 0.010, 2025: 0.015}            # ASSUMED unfilled share of unconstrained demand

# REAL: NFDC Annual Fertilizer Review 2024-25, Annex-6 (PDF p.94): national urea offtake, tonnes,
# fiscal years 2020-21 .. 2024-25, in calendar-month order.
NFDC_MONTHLY = {
 7:[574885,621731,462808,629375,611564],
 8:[573290,648513,552349,650298,559230], 9:[392815,487149,507922,564160,365043],
 10:[413135,513890,429643,458826,358362], 11:[533084,574034,583066,610860,653745],
 12:[880624,598732,833205,627886,991221], 1:[648539,597794,631276,612897,446029],
 2:[406203,526843,502761,543389,346796], 3:[343046,508738,489231,670748,306715],
 4:[309245,458952,408297,327797,250632], 5:[501488,417521,459087,399970,418271],
 6:[690238,736970,610348,482632,582116]}
NFDC_FY_TOTALS = [6266590, 6690866, 6469992, 6578838, 5889724]

# REAL: NFDC 2024-25 Annex-13 (PDF pp.119-122): all-company urea offtake by district, tonnes.
PUNJAB = dict(Attock=9232,Bahawalpur=211506,Bhakkar=46539,Bahawalnagar=202617,Chakwal=3033,Chiniot=89617,
 DGKhan=121658,Faisalabad=150871,Gujranwala=156525,Gujrat=23403,Hafizabad=62873,Islamabad=7499,Jhang=150845,
 Jhelum=1766,Kasur=139633,Khanewal=129965,Khushab=15641,KotAddu=741,Lahore=56874,Layyah=89076,Lodhran=102424,
 MandiBahauddin=75744,Muzaffargarh=140419,Mianwali=48181,Multan=223705,Nankana=41790,Narowal=113844,Okara=252897,
 Pakpattan=135284,RahimYarKhan=324820,Rajanpur=115907,Rawalpindi=18758,Sahiwal=159406,Sargodha=94099,
 Sheikhupura=97594,Sialkot=46703,TobaTekSingh=99392,Vehari=180197)
SINDH = dict(Badin=70131,Dadu=76367,Ghotki=103957,Hyderabad=23784,Jacobabad=33653,Jamshoro=6798,Karachi=76255,
 Kashmore=56695,Khairpur=71716,Larkana=81165,Mirpurkhas=115062,Matiari=51029,NaushahroFeroze=152166,
 ShaheedBenazirabad=74272,Sanghar=142062,QambarShahdadkot=53317,Shikarpur=43900,Sujawal=7252,Sukkur=32491,
 TandoAllahyar=36127,Tharparkar=6406,Thatta=32255,TandoMKhan=39570,Umerkot=9945)
KP_TOTAL, BAL_TOTAL = 289365, 215217
PROV_TOTALS = {"Punjab":3941077,"Sindh":1396375,"KP":289365,"Balochistan":215217}
DISTRICTS = {**PUNJAB, **SINDH, "KP (all districts)":KP_TOTAL, "Balochistan (all districts)":BAL_TOTAL}

# zone: name, province, representative city (centroid), lat, lon, member districts
ZONES = {
 "Z01":("Upper Sindh","Sindh","Sukkur",27.705,68.857,["Ghotki","Khairpur","Sukkur","Shikarpur","Jacobabad","Kashmore","Larkana","QambarShahdadkot"]),
 "Z02":("Central Sindh","Sindh","Nawabshah",26.244,68.410,["NaushahroFeroze","ShaheedBenazirabad","Dadu","Sanghar","Matiari","Jamshoro"]),
 "Z03":("Lower Sindh","Sindh","Hyderabad",25.396,68.358,["Badin","Hyderabad","Karachi","Mirpurkhas","Sujawal","TandoAllahyar","Tharparkar","Thatta","TandoMKhan","Umerkot"]),
 "Z04":("Rahim Yar Khan-Bahawalpur","Punjab","Bahawalpur",29.395,71.683,["RahimYarKhan","Bahawalpur"]),
 "Z05":("Vehari-Bahawalnagar","Punjab","Vehari",30.045,72.349,["Bahawalnagar","Vehari","Lodhran"]),
 "Z06":("Multan","Punjab","Multan",30.157,71.524,["Multan","Khanewal","Muzaffargarh","KotAddu"]),
 "Z07":("DG Khan","Punjab","Dera Ghazi Khan",30.056,70.635,["DGKhan","Rajanpur","Layyah"]),
 "Z08":("Sahiwal","Punjab","Sahiwal",30.668,73.107,["Okara","Pakpattan","Sahiwal"]),
 "Z09":("Faisalabad","Punjab","Faisalabad",31.418,73.079,["Faisalabad","Jhang","TobaTekSingh","Chiniot"]),
 "Z10":("Lahore-Gujranwala","Punjab","Gujranwala",32.162,74.188,["Lahore","Kasur","Sheikhupura","Nankana","Gujranwala","Hafizabad","Narowal","Sialkot","Gujrat","MandiBahauddin"]),
 "Z11":("Sargodha-North Punjab","Punjab","Sargodha",32.083,72.671,["Sargodha","Khushab","Mianwali","Bhakkar","Attock","Chakwal","Jhelum","Rawalpindi","Islamabad"]),
 "Z12":("Khyber Pakhtunkhwa","KP","Peshawar",34.015,71.580,["KP (all districts)"]),
 "Z13":("Balochistan","Balochistan","Quetta",30.183,66.998,["Balochistan (all districts)"])}

# plants: name, lat, lon, nameplate t/yr (REAL, PACRA), demonstrated t/yr (REAL NFDC Annex-1: best of FY24/FY25),
# gas MMBtu/t (ASSUMED), minimum commitment share of capacity (ASSUMED)
PLANTS = {
 "P1":("Daharki Complex (Base + EnVen)",28.04,69.68,2_275_000,2_275_000,25.0,0.70)}
IMPORT = ("IMP","Karachi Port import point (contingent)",24.84,66.98,300_000)   # cap ASSUMED
IMPORT_COST_T = 153_000   # DERIVED: mid of NFDC Jan-2026 import-price range Rs 7,213-8,082/bag x 20 (rounded)
PENALTY_T = 200_000       # ASSUMED model penalty, above import cost; never reported as a cash cost

# DCs (every DC location is SPECULATIVE): name, lat, lon, as-is flag, fixed PKR/month, handling PKR/t,
# storage t, annual throughput cap t, annualised opening cost PKR/yr (candidates only)
DCS = {
 "D1":("Sukkur",27.72,68.82,1,9_000_000,330,30_000,420_000,0),
 "D2":("Multan",30.20,71.47,1,13_000_000,350,55_000,750_000,0),
 "D3":("Faisalabad",31.45,73.13,1,13_500_000,360,50_000,650_000,0),
 "D4":("Sheikhupura",31.71,73.98,1,14_500_000,380,50_000,650_000,0),
 "D5":("Sahiwal",30.66,73.10,0,11_500_000,340,50_000,650_000,42_000_000),
 "D6":("Nowshera",34.01,71.97,0,9_500_000,370,28_000,380_000,36_000_000)}
CIRCUITY = 1.30
# mode/leg: fixed PKR/t, PKR/t-km, payload t, minimum charge PKR/t, km per day
FREIGHT = {"PRIMARY_ROAD":(900,7.2,40.0,1500,400),"DIRECT_ROAD":(900,7.6,40.0,1500,400),
           "SECONDARY_ROAD":(550,9.5,17.5,900,300),"PRIMARY_RAIL":(2100,5.0,1000.0,3500,220)}
RAIL_CAP = 80_000; RAIL_MIN_KM = 500; RAIL_DCS = ["D2","D3","D4","D5","D6"]; RAIL_LOAD_DAYS = 2
FUEL_SHARE = 0.45         # ASSUMED share of the per-km rate that moves with diesel
MAX_OOW_SHARE = 0.35      # ASSUMED max share of a zone served from an origin outside its window
WINDOW_DAYS = {"Z12":2.0,"Z13":2.5}; DEFAULT_WINDOW = 1.5
DISC_THRESHOLD, DISC_RATE = 250_000, 0.08       # ASSUMED; used only in the discount scenario
FLEET_CAP_TRIPS = {"LINEHAUL_40T":110_000,"SHUTTLE_17_5T":150_000}              # ASSUMED annual trips
# BOM v1.0 variable cost inputs (PKR); all ASSUMED
GAS_PRICE = 1_597; BAG_PKR = 90; UF_KG_T, UF_PKR_KG = 0.3, 350; OTHER_VAR_T = 3_200
BAG_LOSS = 0.005
# Inventory v1.0 carried forward from the approved Milestone 2 EFERT model
HOLD_RATE, Z_SL, SL, REVIEW_DAYS, CYCLE_DAYS = 0.18, 1.645, 0.95, 7, 10
DAMAGE = {"PRIMARY":0.0006,"SECONDARY":0.0012,"DIRECT":0.0009}
BASE_DIRECT_SHARE = 0.20

def prod_cost(p, gas=GAS_PRICE, gas_mult=1.0):
    return PLANTS[p][5]*gas*gas_mult + 20*(1+BAG_LOSS)*BAG_PKR + UF_KG_T*UF_PKR_KG + OTHER_VAR_T

CLOSE_COST = 15_000_000   # ASSUMED annualised cost of closing an as-is DC (PKR/yr)
MIN_NETWORK_INWIN = 0.906 # ASSUMED policy: optimised plans may not serve a smaller in-window share than the as-is rule (90.56%)
ROBUST_TOLERANCE = 0.001  # footprint rule: among sites within 0.1% of the optimum, take the lowest maximum regret
