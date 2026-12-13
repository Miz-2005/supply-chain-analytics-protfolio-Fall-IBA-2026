"""BOM stage (Phase C/D of the brief's BOM discovery prompt): writes every 00_BOM table and runs the BOM checks.
approved BOM v1.0 plus separate procurement/MRO links expands Milestone 3's BOM v1.0 (6 cost lines) into a multilevel structure. The cost per tonne is unchanged."""
import json
import numpy as np, pandas as pd
import config as c
c.BOMD.mkdir(exist_ok=True); OUTB = c.BOMD
FX = {"PKR":1.0,"USD":c.USD_PKR0,"EUR":c.USD_PKR0*c.EUR_USD,"CNY":c.USD_PKR0*c.CNY_USD}

# material master: id, name, category, type, uom, std price, currency, import(1/0), lead time d, MOQ, criticality, sourcing
MAT = [
 ("RM_001","Natural gas (feed, fuel and utility)","GAS","DIRECT_UTILITY","MMBtu",c.GAS_PRICE,"PKR",0,1,0,"A","REGULATED_CONTRACT"),
 ("PKG_001","Woven PP bag with PE liner, 50 kg, printed","PACKAGING","PACKAGING","bag",c.BAG_PKR,"PKR",0,21,200_000,"A","RATE_CONTRACT"),
 ("PKG_003","Polyester stitching thread","PACKAGING","PACKAGING","kg",1_150,"PKR",0,14,500,"B","RATE_CONTRACT"),
 ("CH-prill conditioner","Urea-formaldehyde concentrate prill conditioner (anti-caking)","CHEMICALS","DIRECT_MATERIAL","kg",c.UF_PKR_KG,"PKR",0,21,20_000,"A","RATE_CONTRACT"),
 ("CH-MDEA","Activated MDEA solvent make-up (CO2 removal)","CHEMICALS","PROCESS_CONSUMABLE","kg",4.6,"USD",1,75,5_000,"A","RATE_CONTRACT"),
 ("CH-AFM","Silicone antifoam","CHEMICALS","PROCESS_CONSUMABLE","kg",1_450,"PKR",0,14,200,"C","RATE_CONTRACT"),
 ("CH-WT1","Boiler water oxygen scavenger","CHEMICALS","INDIRECT_CONSUMABLE","kg",920,"PKR",0,14,500,"B","RATE_CONTRACT"),
 ("CH-WT2","Cooling-water corrosion inhibitor","CHEMICALS","INDIRECT_CONSUMABLE","kg",780,"PKR",0,14,1_000,"B","RATE_CONTRACT"),
 ("CH-WT3","Non-oxidising biocide","CHEMICALS","INDIRECT_CONSUMABLE","kg",1_300,"PKR",0,14,500,"C","RATE_CONTRACT"),
 ("CH-WT4","Sulphuric acid 98% (pH control)","CHEMICALS","INDIRECT_CONSUMABLE","kg",62,"PKR",0,7,5_000,"C","RATE_CONTRACT"),
 ("CT-REF","Primary reformer nickel catalyst","CATALYST","PROCESS_CONSUMABLE","kg",42,"USD",1,150,1_000,"A","COMPETITIVE_RFQ"),
 ("CT-HTS","High-temperature shift catalyst","CATALYST","PROCESS_CONSUMABLE","kg",19,"USD",1,150,1_000,"A","COMPETITIVE_RFQ"),
 ("CT-LTS","Low-temperature shift catalyst","CATALYST","PROCESS_CONSUMABLE","kg",28,"USD",1,150,1_000,"A","COMPETITIVE_RFQ"),
 ("CT-SYN","Ammonia synthesis catalyst","CATALYST","PROCESS_CONSUMABLE","kg",24,"USD",1,180,1_000,"A","COMPETITIVE_RFQ"),
 ("LB-TUR","Turbine oil ISO VG 46","LUBRICANTS","MRO_CONSUMABLE","litre",1_050,"PKR",0,14,200,"B","RATE_CONTRACT"),
 ("LB-CMP","Synthetic compressor oil","LUBRICANTS","MRO_CONSUMABLE","litre",2_650,"PKR",0,21,200,"B","RATE_CONTRACT"),
 ("LB-GRS","Bearing grease EP2","LUBRICANTS","MRO_CONSUMABLE","kg",1_250,"PKR",0,14,50,"C","RATE_CONTRACT"),
 ("UT-OTH","Purchased power, raw water and effluent charges","UTILITIES","DIRECT_UTILITY","PKR",1.0,"PKR",0,1,0,"B","REGULATED_CONTRACT")]
# equipment classes: id, name, process step, spares (name, type, uom, price, currency, import, LT, criticality, annual qty per unit range)
EQ = [
 ("K101","Process air compressor (centrifugal)","S02",[("Dry gas seal cartridge","USD",48_000,1,120,"A"),("Journal bearing set","USD",6_800,1,90,"A"),("Inlet air filter elements","PKR",38_000,0,21,"B")]),
 ("K102","Synthesis gas compressor","S06",[("Dry gas seal cartridge","USD",52_000,1,120,"A"),("Thrust bearing assembly","USD",9_500,1,90,"A"),("Labyrinth seal set","EUR",7_200,1,100,"A"),("Vibration probe and transmitter","USD",2_300,1,60,"B")]),
 ("K103","CO2 compressor","S07",[("Dry gas seal cartridge","USD",44_000,1,120,"A"),("Interstage cooler tube bundle","PKR",4_200_000,0,75,"A"),("Coupling diaphragm pack","EUR",5_600,1,90,"B")]),
 ("K104","Ammonia refrigeration compressor","S06",[("Mechanical seal","USD",7_900,1,90,"A"),("Suction valve assembly","EUR",3_400,1,75,"B")]),
 ("H101","Primary reformer","S02",[("Reformer catalyst tube (HP alloy)","EUR",21_000,1,180,"A"),("Burner tip set","USD",1_900,1,75,"B"),("Refractory castable","PKR",410,0,30,"B")]),
 ("R103","Ammonia converter","S06",[("Converter internals gasket kit","USD",4_100,1,120,"A"),("Thermocouple assembly","USD",950,1,45,"B")]),
 ("C101","CO2 absorber and stripper (MDEA)","S04",[("Structured packing module","EUR",8_800,1,120,"B"),("Lean solution pump mechanical seal","USD",3_300,1,60,"A")]),
 ("R201","Urea reactor and HP stripper","S07",[("HP stripper ferrule set","EUR",6_400,1,150,"A"),("Liner leak detection kit","USD",1_200,1,60,"B"),("HP carbamate pump plunger","USD",5_700,1,90,"A")]),
 ("P201","HP ammonia pumps","S07",[("Plunger packing set","USD",1_650,1,60,"A"),("Check valve kit","USD",2_100,1,60,"A")]),
 ("T301","Prill tower or granulator","S09",[("Prilling bucket assembly","EUR",9_600,1,120,"A"),("Scrubber nozzle set","PKR",185_000,0,30,"B"),("Fluid-bed blower bearing","PKR",240_000,0,30,"B")]),
 ("B101","Boilers and waste-heat boilers","S12",[("Boiler tube (seamless, alloy)","PKR",68_000,0,45,"A"),("Safety valve","USD",3_800,1,75,"A"),("Feedwater pump mechanical seal","PKR",420_000,0,30,"B")]),
 ("G101","Gas turbine generator","S12",[("Combustion liner","USD",26_000,1,150,"A"),("Fuel nozzle set","USD",11_500,1,120,"A"),("Air intake filter set","PKR",95_000,0,21,"B")]),
 ("CT101","Cooling tower","S12",[("Fill pack module","PKR",145_000,0,30,"C"),("Fan gearbox bearing","PKR",160_000,0,30,"B"),("Drift eliminator section","PKR",52_000,0,21,"C")]),
 ("BG401","Bagging and stitching line","S10",[("Sewing head","EUR",4_900,1,75,"A"),("Sewing needles (box of 100)","PKR",9_500,0,7,"B"),("Weigh scale load cell","USD",1_450,1,60,"A"),("Pneumatic cylinder","PKR",72_000,0,14,"C")]),
 ("CV401","Product conveyors","S10",[("Conveyor belt (per metre)","PKR",21_000,0,21,"B"),("Idler roller","PKR",6_800,0,14,"C"),("Gearbox bearing set","PKR",118_000,0,21,"B")]),
 ("IN001","Plant instrumentation (DCS field devices)","S13",[("Pressure transmitter","USD",1_250,1,60,"B"),("Control valve positioner","USD",1_900,1,60,"B"),("I/O card","USD",2_700,1,75,"A")])]
GENERAL = [("Spiral-wound gasket (assorted)","PKR",4_800,0,14,"C"),("High-tensile bolts and nuts set","PKR",12_500,0,14,"C"),("Stainless steel pipe (per metre)","PKR",9_800,0,21,"C"),("Gate valve 4 inch","PKR",96_000,0,21,"B"),("Safety helmets and PPE kit","PKR",6_200,0,7,"C"),
           ("Welding electrodes (kg)","PKR",1_150,0,7,"C"),("Electric motor 75 kW","PKR",1_450_000,0,45,"B"),("Variable frequency drive 75 kW","USD",6_900,1,60,"B"),("Laboratory reagents kit","PKR",58_000,0,14,"C"),("Fire extinguisher refill","PKR",3_900,0,7,"C")]
SERVICES = [("SV-TAR","Turnaround mechanical services","man-day",38_000),("SV-INS","Third-party inspection (NDT)","job",420_000),("SV-CAL","Instrument calibration","job",95_000),("SV-SCF","Scaffolding services","man-day",9_500),
            ("SV-CLN","Industrial cleaning (hydro-jetting)","job",310_000),("SV-TRN","Equipment transport and rigging","job",680_000),("SV-IT","IT and DCS support","month",1_150_000)]
ROUTE = [("S01","Gas receiving and desulphurisation","Ammonia unit",""),("S02","Primary and secondary reforming","Ammonia unit","H101|K101"),("S03","CO shift conversion","Ammonia unit",""),("S04","CO2 removal (MDEA)","Ammonia unit","C101"),
 ("S05","Methanation","Ammonia unit",""),("S06","Ammonia synthesis and refrigeration","Ammonia unit","K102|K104|R103"),("S07","Urea synthesis and stripping","Urea unit","K103|R201|P201"),("S08","Evaporation and concentration","Urea unit",""),
 ("S09","Prilling (P1, P2) or granulation (P3), prill conditioner dosing","Urea unit","T301"),("S10","Cooling, conveying, bagging and stitching","Bagging","BG401|CV401"),("S11","Warehouse and dispatch","Bagging",""),("S12","Steam, power and cooling water","Utilities","B101|G101|CT101"),("S13","Control and instrumentation","Utilities","IN001")]

def build():
    mm = [dict(material_id=m[0], material_name=m[1], category=m[2], material_type=m[3], uom=m[4], std_unit_price=m[5], currency=m[6], std_unit_price_pkr=round(m[5]*FX[m[6]],2),
               import_flag=m[7], std_lead_time_days=m[8], moq=m[9], criticality=m[10], sourcing_type=m[11], equipment_class="", in_bom=1, provenance="ASSUMED") for m in MAT]
    links, eqm, k = [], [], 0
    for e in EQ:
        for i, (nm, cur, pr, imp, lt, cr) in enumerate(e[3]):
            k += 1; mid = f"SP-{e[0]}-{i+1:02d}"
            mm.append(dict(material_id=mid, material_name=f"{nm} ({e[1]})", category="MRO_SPARES", material_type="MRO_SPARE", uom="each" if "metre" not in nm and "castable" not in nm.lower() else ("metre" if "metre" in nm else "kg"),
                std_unit_price=pr, currency=cur, std_unit_price_pkr=round(pr*FX[cur],2), import_flag=imp, std_lead_time_days=lt, moq=1, criticality=cr, sourcing_type="SINGLE_SOURCE_OEM" if (imp and cr == "A") else "COMPETITIVE_RFQ",
                equipment_class=e[0], in_bom=0, provenance="ASSUMED"))
            for s in ("P1","P2","P3"): links.append(dict(equipment_id=f"EQ-{s}-{e[0]}", material_id=mid, link_type="SPARE_PART", qty_installed=1 if "per metre" not in nm else 250, recommended_min_stock=2 if cr == "A" else 1, criticality=cr, provenance="ASSUMED"))
    for i, (nm, cur, pr, imp, lt, cr) in enumerate(GENERAL):
        mm.append(dict(material_id=f"GN-{i+1:02d}", material_name=nm, category="GENERAL_MRO", material_type="MRO_CONSUMABLE", uom="each" if "(kg)" not in nm and "metre" not in nm else ("kg" if "(kg)" in nm else "metre"), std_unit_price=pr, currency=cur,
            std_unit_price_pkr=round(pr*FX[cur],2), import_flag=imp, std_lead_time_days=lt, moq=1, criticality=cr, sourcing_type="COMPETITIVE_RFQ", equipment_class="", in_bom=0, provenance="ASSUMED"))
    for s_ in SERVICES: mm.append(dict(material_id=s_[0], material_name=s_[1], category="SERVICES", material_type="OUTSOURCED_SERVICE", uom=s_[2], std_unit_price=s_[3], currency="PKR", std_unit_price_pkr=s_[3], import_flag=0, std_lead_time_days=10, moq=1, criticality="B", sourcing_type="COMPETITIVE_RFQ", equipment_class="", in_bom=0, provenance="ASSUMED"))
    for s in ("P1","P2","P3"):
        for lub, eqc in (("LB-TUR","G101"),("LB-CMP","K102"),("LB-CMP","K103"),("LB-GRS","CV401")): links.append(dict(equipment_id=f"EQ-{s}-{eqc}", material_id=lub, link_type="LUBRICANT", qty_installed="", recommended_min_stock="", criticality="B", provenance="ASSUMED"))
        for cat, eqc in (("CT-REF","H101"),("CT-SYN","R103"),("CT-HTS","H101"),("CT-LTS","H101"),("CH-MDEA","C101")): links.append(dict(equipment_id=f"EQ-{s}-{eqc}", material_id=cat, link_type="CATALYST_OR_SOLVENT_CHARGE", qty_installed="", recommended_min_stock="", criticality="A", provenance="ASSUMED"))
    for s in ("P1","P2","P3"):
        for e in EQ:
            eqm.append(dict(equipment_id=f"EQ-{s}-{e[0]}", site_id=s, equipment_class=e[0], equipment_name=e[1] if not (e[0] == "T301") else ("Granulator" if s == "P3" else "Prill tower"),
                            process_step=e[2], criticality="A" if any(x[5] == "A" for x in e[3]) else "B", provenance="ASSUMED (typical ammonia-urea plant; not EFERT's equipment list)"))
    MM = pd.DataFrame(mm); EQM = pd.DataFrame(eqm); LNK = pd.DataFrame(links)
    # ---- BOM lines: one variant per plant (gas use differs), same structure
    # 'other' pool of v1.0 (PKR 3,200/t) is split; UT-OTH balances so the total stays PKR 3,200
    P = MM.set_index("material_id").std_unit_price_pkr
    NH3_NET, NH3_SCRAP = 0.567, 1.41                     # stoichiometric NH3 per t urea; 1.41% process loss -> gross 0.575
    NG_NH3 = 28.0                                        # MMBtu per t NH3, feed + fuel (ASSUMED)
    per_t_nh3 = {"CT-REF":0.014,"CT-HTS":0.030,"CT-LTS":0.022,"CT-SYN":0.018,"CH-MDEA":0.090}   # kg per t NH3 (catalyst life amortised)
    per_t_urea = {"CH-AFM":0.06,"CH-WT1":0.11,"CH-WT2":0.24,"CH-WT3":0.07,"CH-WT4":1.30}
    thread = 0.004                                        # kg per bag
    rows = []
    for s in ("P1","P2","P3"):
        bid = f"BOM_UREA50_V1{s}"; nh3g = NH3_NET*(1+NH3_SCRAP/100); util_gas = round(c.GAS_PER_T[s]-nh3g*NG_NH3, 6)
        def L(parent, comp, name, lvl, ctype, qty, puom, cuom, conv, scrap, stype, lt, cost, moq, crit, tag, src, rng):
            net = qty*conv; gross = net*(1+scrap/100)
            rows.append(dict(bom_id=bid, version="1.1", effective_from="2024-01-01", parent_sku=parent, component_id=comp, component_name=name, level=lvl, component_type=ctype, quantity_per_parent=qty,
                parent_output_uom=puom, component_uom=cuom, conversion_factor=conv, gross_usage=round(gross,6), scrap_yield_percent=scrap, net_requirement=round(net,6), sourcing_type=stype, lead_time_days=lt,
                unit_cost_PKR=cost, MOQ=moq, criticality=crit, provenance_tag=tag, source_or_assumption=src, low_base_high_range=rng, site_id=s))
        L(c.PRODUCT,"SA-UREA","Bulk urea, 46% N (prilled or granular)",1,"SUBASSEMBLY",1.0,"t","t",1,0,"MAKE",0,0,0,"A","DERIVED","1 t bagged = 1 t bulk; plant losses are inside the gas rate","-")
        L(c.PRODUCT,"PKG_001","Woven PP bag with PE liner, 50 kg",1,"PACKAGING",20,"t","bag",1,c.BAG_LOSS*100,"BUY",21,P["PKG_001"],200_000,"A","DERIVED","20 x 50 kg = 1 t (REAL bag size, NFDC); loss ASSUMED","bags 20 fixed; loss 0.2/0.5/1.0%; price 40/85/110")
        L(c.PRODUCT,"PKG_003","Polyester stitching thread",1,"PACKAGING",20,"t","kg",thread,2.0,"BUY",14,P["PKG_003"],500,"B","ASSUMED","4 g per bag","3/4/6 g per bag")
        L("SA-UREA","SA-NH3","Ammonia (intermediate)",2,"SUBASSEMBLY",NH3_NET,"t","t",1,NH3_SCRAP,"MAKE",0,0,0,"A","DERIVED","2 NH3 + CO2 -> urea: 34.06/60.06 = 0.567 t; 1.41% loss ASSUMED","loss 1.0/1.41/2.5%")
        L("SA-UREA","SA-CO2","Carbon dioxide (co-product of the ammonia unit)",2,"CO_PRODUCT",0.733,"t","t",1,0,"MAKE",0,0,0,"B","DERIVED","44.01/60.06 = 0.733 t; recovered, no purchase","-")
        L("SA-UREA","CH-prill conditioner","Urea-formaldehyde prill conditioner",2,"DIRECT_MATERIAL",c.UF_KG_T,"t","kg",1,0,"BUY",21,P["CH-prill conditioner"],20_000,"A","ASSUMED","Milestone 2 BOM v1.0","3.5/4.5/6.0 kg")
        L("SA-UREA","RM_001-UT","Natural gas for steam, power and urea unit",2,"DIRECT_UTILITY",util_gas,"t","MMBtu",1,0,"BUY",1,c.GAS_PRICE,0,"A","DERIVED",f"Plant gas {c.GAS_PER_T[s]} MMBtu/t (v1.0) minus ammonia gas","plant total 23.5/24.5/27.0")
        for k_, v in per_t_urea.items(): L("SA-UREA",k_,MM.set_index("material_id").material_name[k_],2,"INDIRECT_CONSUMABLE",v,"t","kg",1,0,"BUY",14,P[k_],int(MM.set_index("material_id").moq[k_]),MM.set_index("material_id").criticality[k_],"ASSUMED","Water and process treatment dosing","±50%")
        L("SA-NH3","RM_001-NH3","Natural gas, ammonia feed and fuel",3,"DIRECT_MATERIAL",NG_NH3,"t","MMBtu",1,0,"BUY",1,c.GAS_PRICE,0,"A","ASSUMED","Typical 28 MMBtu per t NH3","26/28/31")
        for k_, v in per_t_nh3.items(): L("SA-NH3",k_,MM.set_index("material_id").material_name[k_],3,"PROCESS_CONSUMABLE",v,"t","kg",1,0,"BUY",int(MM.set_index("material_id").std_lead_time_days[k_]),P[k_],1000 if k_.startswith("CT") else 5000,"A","ASSUMED","Charge size divided by catalyst life, per t NH3","±40%")
        rows.append(None)
        rows.pop()
    B = pd.DataFrame(rows)
    # explode to one tonne of finished product, and set UT-OTH as the balancing cost pool
    def explode(bid):
        b = B[B.bom_id == bid]; out = {}
        def walk(parent, mult):
            for r in b[b.parent_sku == parent].itertuples():
                q = r.gross_usage*mult
                if r.sourcing_type == "MAKE": walk(r.component_id, q)
                else: out[r.component_id] = out.get(r.component_id, 0)+q
        walk(c.PRODUCT, 1.0); return out
    for s in ("P1","P2","P3"):
        bid = f"BOM_UREA50_V1{s}"; ex = explode(bid)
        other = sum(q*P[k_] for k_, q in ex.items() if k_ not in ("RM_001-UT","RM_001-NH3","PKG_001","CH-prill conditioner"))
        bal = round(c.OTHER_VAR_T-other, 2)
        B.loc[len(B)] = dict(bom_id=bid, version="1.1", effective_from="2024-01-01", parent_sku="SA-UREA", component_id="UT-OTH", component_name="Purchased power, raw water and effluent charges", level=2, component_type="DIRECT_UTILITY",
            quantity_per_parent=bal, parent_output_uom="t", component_uom="PKR", conversion_factor=1, gross_usage=bal, scrap_yield_percent=0, net_requirement=bal, sourcing_type="BUY", lead_time_days=1, unit_cost_PKR=1.0, MOQ=0, criticality="B",
            provenance_tag="DERIVED", source_or_assumption="Balancing item: v1.0 'other' pool PKR 3,200/t minus the itemised lines", low_base_high_range="±30%", site_id=s)
    B["extended_cost_PKR_per_parent"] = (B.gross_usage*B.unit_cost_PKR).round(4)
    B["line_no"] = B.groupby("bom_id").cumcount()+1
    # roll-up
    roll = []
    for s in ("P1","P2","P3"):
        ex = explode(f"BOM_UREA50_V1{s}"); gas = ex["RM_001-UT"]+ex["RM_001-NH3"]
        cost = sum(q*(c.GAS_PRICE if k_.startswith("RM_001") else (1.0 if k_ == "UT-OTH" else P[k_])) for k_, q in ex.items())
        roll.append(dict(site_id=s, bom_id=f"BOM_UREA50_V1{s}", gas_mmbtu_per_t=round(gas,4), bags_per_t=round(ex["PKG_001"],4), uf85_kg_per_t=ex["CH-prill conditioner"], rolled_cost_pkr_per_t=round(cost,2), v1_0_cost_pkr_per_t=round(c.v10_cost(s),2), difference=round(cost-c.v10_cost(s),6)))
    ROLL = pd.DataFrame(roll)
    # master tables
    pd.DataFrame([dict(sku=c.PRODUCT, product_name="Engro Urea 50 kg", company="Engro Fertilizers Limited (PSX: EFERT)", sector="Fertilizer", pack_size_kg=50, bags_per_tonne=20, output_basis="1 tonne (20 bags)", nitrogen_pct=46,
        variants="Prilled (P1, P2) and granular (P3)", provenance="REAL product and pack size (NFDC price tables; EFERT briefing); everything else ILLUSTRATIVE")]).to_csv(OUTB/"product_master.csv", index=False)
    pd.DataFrame([dict(bom_id=f"BOM_UREA50_V1{s}", parent_sku=c.PRODUCT, site_id=s, version="1.1", previous_version="1.0", effective_from="2024-01-01", status="DRAFT - awaiting student approval", output_basis="1 t",
        change_note="v1.0 cost lines kept; 'other' pool itemised; ammonia level added; cost per tonne unchanged") for s in ("P1","P2","P3")]).to_csv(OUTB/"bom_header.csv", index=False)
    B.drop(columns=["extended_cost_PKR_per_parent"]).to_csv(OUTB/"bom_lines.csv", index=False)
    MM.to_csv(OUTB/"material_master.csv", index=False); EQM.to_csv(OUTB/"equipment_master.csv", index=False); LNK.to_csv(OUTB/"equipment_material_links.csv", index=False)
    pd.DataFrame([dict(step_id=r[0], step_name=r[1], unit=r[2], equipment_classes=r[3], sequence=i+1) for i, r in enumerate(ROUTE)]).to_csv(OUTB/"routing_process.csv", index=False)
    ROLL.to_csv(OUTB/"bom_rollup.csv", index=False)
    # 1,000 bags (50 t) requirements example, Daharki Base Plant planning unit
    ex = explode("BOM_UREA50_V1"); req = []
    for k_, q in sorted(ex.items()):
        net = B[(B.bom_id == "BOM_UREA50_V1") & (B.component_id == k_)]
        price = c.GAS_PRICE if k_.startswith("RM_001") else (1.0 if k_ == "UT-OTH" else P[k_]); uom = net.component_uom.iloc[0]
        req.append(dict(component_id=k_, component_name=net.component_name.iloc[0], uom=uom, gross_per_tonne=round(q,6), gross_for_1000_bags=round(q*50,3), cost_pkr_for_1000_bags=round(q*50*price,0)))
    pd.DataFrame(req).to_csv(OUTB/"requirements_1000_bags.csv", index=False)
    return B, MM, EQM, LNK, ROLL, explode

def validate(B, MM, EQM, LNK, ROLL):
    T = []
    t = lambda n, ok, d: T.append(dict(test=n, result="PASS" if ok else "FAIL", detail=d))
    ids = set(MM.material_id)|{"SA-UREA","SA-NH3","SA-CO2","RM_001-UT","RM_001-NH3"}
    t("Every component exists in the material master or is an intermediate", B.component_id.isin(ids).all(), f"{B.component_id.nunique()} components")
    t("Every parent is the product or an intermediate in the same BOM", B.parent_sku.isin([c.PRODUCT,"SA-UREA","SA-NH3"]).all(), "3 parents")
    t("No circular references (parent level < component level)", all((B[B.component_id == p].level < B[(B.parent_sku == p)].level.min()).all() for p in ("SA-UREA","SA-NH3")), "intermediates sit one level above their components")
    t("No negative quantities or costs", (B.quantity_per_parent >= 0).all() and (B.unit_cost_PKR >= 0).all(), "all lines")
    t("Gross = net x (1 + scrap%)", (abs(B.gross_usage-B.net_requirement*(1+B.scrap_yield_percent/100)) < 1e-5).all(), "all lines")
    t("Net = quantity x conversion factor", (abs(B.net_requirement-B.quantity_per_parent*B.conversion_factor) < 1e-5).all(), "all lines")
    t("Bags per tonne = 20 x (1 + loss)", (abs(ROLL.bags_per_t-20.1) < 1e-6).all(), "20.1 bags per tonne")
    t("Gas per tonne equals BOM v1.0 for each plant", (abs(ROLL.gas_mmbtu_per_t-ROLL.site_id.map(c.GAS_PER_T)) < 1e-3).all(), ", ".join(f"{r.site_id} {r.gas_mmbtu_per_t}" for r in ROLL.itertuples()))
    t("Rolled-up cost equals BOM v1.0 cost for each plant (within PKR 0.01)", (ROLL.difference.abs() < 0.01).all(), ", ".join(f"{r.site_id} PKR {r.rolled_cost_pkr_per_t:,.2f}" for r in ROLL.itertuples()))
    t("Balancing cost pool is positive", (B[B.component_id == "UT-OTH"].quantity_per_parent > 0).all(), f"PKR {B[B.component_id == 'UT-OTH'].quantity_per_parent.iloc[0]:,.2f} per t")
    t("Effective dates valid", (pd.to_datetime(B.effective_from) <= pd.Timestamp(c.START)).all(), "2024-01-01")
    t("Every equipment link points to real equipment and material", LNK.equipment_id.isin(EQM.equipment_id).all() and LNK.material_id.isin(MM.material_id).all(), f"{len(LNK)} links")
    t("Machines and services are not BOM ingredients", not B.component_id.str.startswith(("SP-","SV-","GN-","EQ-")).any(), "linked through equipment_material_links instead")
    V = pd.DataFrame(T); V.to_csv(c.BOMD/"bom_validation.csv", index=False); return V

if __name__ == "__main__":
    B, MM, EQM, LNK, ROLL, ex = build(); V = validate(B, MM, EQM, LNK, ROLL)
    print(B[B.site_id == "P1"][["level","parent_sku","component_id","quantity_per_parent","component_uom","gross_usage","unit_cost_PKR","extended_cost_PKR_per_parent"]].to_string()); print(ROLL.to_string()); print(V.to_string())
    print(len(MM), "materials;", len(EQM), "equipment;", len(LNK), "links")
