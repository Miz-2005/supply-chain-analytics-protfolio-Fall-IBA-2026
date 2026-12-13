# Approved BOM v1.0 — Prompt, AI Review and Student Approval Record

**Company:** Engro Fertilizers Limited (EFERT)  
**Product:** Engro Urea 50 kg bag  
**BOM ID:** `BOM_UREA50_V1`  
**Version:** 1.0  

This file records the BOM discovery prompt, the AI review cycle, the corrections imposed before approval, and the final approved decisions. It is an academic teaching BOM and is not presented as EFERT's confidential engineering BOM.

## 1. BOM discovery prompt used

The AI was instructed to act as a product engineer, fertilizer-manufacturing process specialist, supply-chain planner and BOM data architect for EFERT / Engro Urea 50 kg at Daharki. The key requirements were:

- use public evidence where available and never invent citations;
- mark unsupported detail `[ASSUMED]`, not `[REAL]`;
- distinguish physical finished-good materials from process inputs, utilities, equipment, MRO and services;
- build product, BOM, material, routing, equipment, equipment-material and supplier-category tables;
- include stable IDs, UOM conversions, gross/net usage, scrap/yield, sourcing, lead time, cost, MOQ, criticality and provenance;
- mathematically check parent-child links, unit conversions, yield/scrap, cost roll-up, effective dates and circularity;
- show a 1,000-finished-unit requirements explosion and a demand-driven material-requirement example;
- present the BOM, process map, assumptions register and ten verification priorities, then **STOP for student approval** before transaction-data generation;
- use fixed seed 42 for any later synthetic generation.

The working project context supplied to the AI was:

- Company/ticker: Engro Fertilizers Limited / EFERT
- Sector: Fertilizer / Chemicals
- Product: Engro Urea, 50 kg bag
- Finished SKU: `FG_UREA_50KG`
- Primary production context: Daharki, Sindh
- Conversion: 1 bag = 50 kg = 0.05 t; 20 bags = 1 t
- Currency: PKR

## 2. First AI checkpoint — issues identified

The first AI checkpoint proposed a two-layer structure and a physical BOM containing bulk urea, PP bag, liner and thread, plus a production-input layer. The review also introduced process/equipment/MRO categories and a 1,000-bag requirements explosion.

Before approval, the student review rejected several points as too ambiguous or potentially misleading:

1. The physical bag must contain **exactly 50.000 kg** of product; 50.505 kg cannot appear as the physical BOM quantity.
2. Any excess above 50 kg must be a separately labelled gross production / handling-loss requirement.
3. Natural gas, ammonia memo, CO2 memo, utilities, catalysts, MRO and services must remain outside the physical finished-good BOM.
4. PE liner use was not verified and therefore could not be mandatory in the base BOM.
5. Company-wide CY25 urea sales could be used only as a demand **scale anchor**, not as a flat monthly demand pattern or verified SKU history.
6. Bulk manufactured cost must remain `[ASSUMED]`, not be presented as EFERT standard cost.
7. Base and EnVen should be preserved as source IDs while the inventory model may use an aggregated Daharki node.
8. Packaging rejects and process/handling loss must remain separate assumptions.

## 3. Correction prompt sent to AI

The AI was instructed to revise the checkpoint with the following decisions:

- aggregate Base and EnVen into one primary inventory production node while retaining source IDs for capacity/disruption work;
- approve `SFG_`, `UTIL_`, `SERV_`, `PNODE_` and `PSRC_` ID families;
- keep annual sales only as a scale anchor and generate seasonal/daily demand later;
- treat the PE liner as an optional alternate configuration;
- remove gas/ammonia/CO2/utilities/MRO/services from the physical BOM;
- define finished content as exactly 50.000 kg and separate gross production loss;
- keep PKR 50/kg only as a high-impact `[ASSUMED]` manufactured-cost placeholder with a range;
- separate packaging reject assumptions from process-loss assumptions;
- update the 1,000-bag explosion, assumptions register, cost roll-up and verification priorities accordingly;
- stop again for approval rather than generating transaction data.

## 4. Revised AI checkpoint — approved structure

The revised checkpoint resolved the major issues:

### Physical BOM

**Level 0**
- `FG_UREA_50KG` — Engro Urea 50 kg bag

**Level 1 base configuration**
- `SFG_001` — Bulk prilled urea: **50.000 kg exactly**
- `PKG_001` — laminated printed PP woven bag: 1 pc
- `PKG_003` — stitching thread: base 4 g

**Alternate**
- `PKG_002` — PE liner: optional, alternate group `PKG_CFG`

### Production structure

- `PNODE_001` — Daharki Complex (aggregated inventory node)
- `PSRC_001` — Base Plant, 975 kt/year
- `PSRC_002` — EnVen, 1,300 kt/year
- Combined published capacity basis: 2,275 kt/year

### Process-input structure outside the physical BOM

- `RM_001` natural gas
- `SFG_002` ammonia memo/internal stream
- `SFG_003` CO2 memo/co-product stream
- `CONS_001` prill conditioner
- utilities, MRO and services linked separately to processes/equipment

### Loss / gross requirement logic

The finished product remains 50.000 kg. At a base 99% process/handling yield, the illustrative gross release requirement is:

`50 / 0.99 = 50.50505 kg`

For 1,000 finished bags:

- embedded urea = 50,000 kg
- gross production requirement ≈ 50,505.05 kg
- PP bags = 1,000 required plus reject allowance
- thread = 4.000 kg required plus scrap allowance
- optional liner excluded from the base total

## 5. Student approval decision

The student approved BOM v1.0 with these final decisions:

1. Config A is the base packaging configuration: laminated PP bag, no liner.
2. Config B remains the alternate configuration with PE liner.
3. `process_input_links.csv` is approved.
4. `bom_lines` may include `line_status` and `alternate_group`.
5. `production_source_id` is approved on the equipment table.
6. `PNODE_` and `PSRC_` prefixes are approved.
7. 2,314 kt is used only as the base annual sales/offtake scale anchor, with 2,300 kt low and 2,500 kt high, while retaining the source inconsistency/limitation.
8. `net_requirement` means embedded physical quantity; `gross_usage` means production/release quantity including separately labelled loss/scrap allowance.
9. Downstream inventory generation must reconcile beginning inventory + production - shipments/sales = ending inventory rather than force annual production to equal annual sales.
10. The structure is frozen as `BOM_UREA50_V1`, version 1.0; downstream generation must preserve IDs and provenance tags.

## 6. Approval outcome

After approval, the BOM generator produced the BOM package and executed its validation. The BOM package reported **32/32 BOM validations passed**. The later full inventory generator preserved the frozen BOM while generating and validating the synthetic operational dataset.

The approved files themselves are stored in `BOM_v1.0.zip` in this same `00_BOM/` folder.
