"""Approved teaching BOM v1.0; standard library only. Run with --output DIR."""
import csv, argparse, math, random
from pathlib import Path
from datetime import date
from decimal import Decimal as D
A,R,V,S='[ASSUMED]','[REAL]','[DERIVED]','[SYNTHETIC]'
SEED=42
FG='FG_UREA_50KG'; BOM='BOM_UREA50_V1'; NODE='PNODE_001'; EFFECTIVE='2026-11-24'
def generate(root):
    random.seed(SEED) # reserved for later operational generation; no random records here
    root=Path(root); tables={}; assumptions=[]; checks=[]
    def write(folder,name,rows):
        p=root/folder/name; p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
        tables[name]=rows
    def assumption(key,lo,base,hi,uom,why):
        assumptions.append(dict(assumption_id=key,low_value=lo,base_value=base,high_value=hi,uom=uom,provenance_tag=A,rationale=why))
    def row(**kw): return dict(**kw,provenance_tag=A)
    evidence=[dict(evidence_id='E01',source_title='Engro Fert LCY, Environmental & Social Review Summary, project 51082',publisher='IFC',source_date='2025-12-23',section='Project Description',url='https://disclosures.ifc.org/project-detail/ESRS/51082/engro-fert-lcy',fact='Daharki Base 975000 t/year; EnVen 1300000 t/year',provenance_tag=R,verification_status='opened and checked 2026-11-24'),dict(evidence_id='E02',source_title='Corporate Briefing Q4 2025',publisher='Engro Fertilizers Limited via PSX',source_date='2026-03-27',section='Slide 9 Urea Business; slide 14 Sales Volume',url='https://dps.psx.com.pk/download/document/273122.pdf',fact='2025 company urea sales 2314 KT, includes broader urea portfolio; not SKU demand',provenance_tag=R,verification_status='opened and slide 9 visually checked 2026-11-24')]
    write('evidence','BOM_EVIDENCE_REGISTER.csv',evidence)
    assumption('A_DEMAND',2300000,2314000,2500000,'t/year','Approved scenario scale; base anchored to E02 company-wide sales, not SKU-specific demand')
    assumption('A_DATE',EFFECTIVE,EFFECTIVE,EFFECTIVE,'date','Academic version effective date, not company implementation date')
    assumption('A_CONFIG','A','A','B','config','Approved base no liner; B adds liner only')
    assumption('A_PACK',50,50,50,'kg/bag','Approved exact physical net content')
    assumption('A_SEED',42,42,42,'seed','Reserved for reproducible future operations')
    write('approved_bom','product_master.csv',[row(product_id=FG,product_name='Engro Urea 50 kg bag',company='Engro Fertilizers Limited',ticker='EFERT',production_node_id=NODE,finished_uom='bag',net_kg_per_bag=50,currency='PKR',source_or_assumption='A_PACK; approved teaching SKU')])
    write('approved_bom','bom_header.csv',[row(bom_id=BOM,version='1.0',effective_from=EFFECTIVE,parent_sku=FG,production_node_id=NODE,base_config='A',alternate_config='B',status='approved teaching model',source_or_assumption='A_DATE; A_CONFIG')])
    write('source','production_sources.csv',[dict(source_id='PSRC_001',node_id=NODE,name='Base Plant',capacity_t_year=975000,actual_split='',provenance_tag=R,source_or_assumption='E01'),dict(source_id='PSRC_002',node_id=NODE,name='EnVen Plant',capacity_t_year=1300000,actual_split='',provenance_tag=R,source_or_assumption='E01')])
    write('source','production_nodes.csv',[dict(node_id=NODE,name='Daharki Complex',location='Daharki, Sindh, Pakistan',capacity_t_year=2275000,provenance_tag=V,source_or_assumption='975000 + 1300000; E01')])
    specs=[('SFG_001','Bulk prilled urea','semi_finished','kg',(50,50,50),(.5,1,2),(40,50,58),'internal','base'),('PKG_001','Laminated printed PP woven bag','packaging','pc',(1,1,1),(1,1,1),(60,90,130),'external','base'),('PKG_003','Stitching thread','packaging','kg',(.003,.004,.006),(3,3,3),(700,900,1200),'external','base'),('PKG_002','PE inner liner','packaging','pc',(1,1,1),(1,1,1),(15,30,50),'external','optional')]
    lines=[]; materials=[]
    for mid,name,typ,uom,q,loss,cost,src,status in specs:
        for suffix,vals,unit,why in [('Q',q,uom,'Approved physical usage per bag'),('LOSS',loss,'%','Approved '+('handling loss' if mid=='SFG_001' else 'packaging reject/scrap')+'; fixed where no range supplied'),('COST',cost,'PKR/'+uom,'Teaching placeholder; not EFERT standard cost')]: assumption(mid+'_'+suffix,*vals,unit,why)
        gross=float(D(str(q[1]))/(1-D(str(loss[1]))/100))
        lines.append(row(bom_id=BOM,version='1.0',effective_from=EFFECTIVE,parent_sku=FG,component_id=mid,component_name=name,level=1,component_type=typ,quantity_per_parent=q[1],parent_output_uom='bag',component_uom=uom,conversion_factor=1,net_requirement=q[1],gross_usage=gross,scrap_yield_percent=loss[1],sourcing_type=src,lead_time_days='',unit_cost_PKR=cost[1],MOQ='',criticality='high' if status=='base' else 'conditional',line_status=status,alternate_group='PKG_CFG' if status=='optional' else '',source_or_assumption=mid+'_Q; '+mid+'_LOSS; '+mid+'_COST',low_value=q[0],base_value=q[1],high_value=q[2],verification_status='approved teaching assumption; gross derived',notes='gross=net/(1-loss/100); loss field is loss percent, not yield; cost per component UOM; lead time/MOQ unresolved; '+('B only' if status=='optional' else 'A and B')))
        materials.append(row(material_id=mid,material_name=name,material_type=typ,uom=uom,sourcing_type=src,unit_cost_PKR=cost[1],cost_low=cost[0],cost_high=cost[2],source_or_assumption=mid+'_COST',inventory_policy='physical component'))
    write('approved_bom','bom_lines.csv',lines)
    stages=['Gas receipt and pressure','Desulphurisation and reforming','CO shift','CO2 removal','Ammonia synthesis/storage','Urea synthesis/recovery/concentration','Prilling','Cooling/screening/bulk handling','Bagging/stitching/finished-goods storage']
    routes=[]; equipment=[]; links=[]
    eqnames=['Gas pressure equipment','Reformer/desulphurisation equipment','Shift reactor','CO2 removal equipment','Ammonia synthesis/storage equipment','Urea synthesis/concentration equipment','Prilling equipment','Cooling/screening/handling equipment','Bagging/stitching equipment']
    for i,(stage,eq) in enumerate(zip(stages,eqnames),1):
        pid=f'PROC_{i:03}'; eid=f'EQ_{i:03}'
        routes.append(row(process_id=pid,sequence=i,process_name=stage,production_node_id=NODE,source_or_assumption='approved high-level routing'))
        equipment.append(row(equipment_id=eid,equipment_name=eq,process_id=pid,production_node_id=NODE,source_or_assumption='generic teaching equipment class; not asset register'))
    flows=[('RM_001','Natural gas feed plus fuel','MMBtu',(21,25,30),1,'aggregate input'),('SFG_002','Ammonia memo/internal stream','t',(.565,.575,.590),5,'memo'),('SFG_003','CO2 memo/co-product stream','t',(.73,.75,.78),4,'memo'),('CONS_001','Prill conditioner','kg',(0,.3,1),7,'consumable')]
    for i,(n,u) in enumerate([('Electricity','kWh'),('Steam','t'),('Process water','m3'),('Cooling water','m3'),('Instrument air','Nm3')],1): flows.append((f'UTIL_{i:03}',n,u,('','',''),6,'utility placeholder'))
    pil=[]
    for i,(mid,name,uom,rate,stage,role) in enumerate(flows,1):
        typ=mid.split('_')[0]; src='internal' if typ in ('SFG','UTIL') else 'external'
        materials.append(row(material_id=mid,material_name=name,material_type=typ,uom=uom,sourcing_type=src,unit_cost_PKR='',cost_low='',cost_high='',source_or_assumption='approved process inputs; utility names provisional',inventory_policy='nonphysical process flow'))
        if rate[1]!='': assumption(mid+'_RATE',*rate,uom+'/gross t','Approved aggregate rate; not an EFERT operating specification')
        pil.append(row(process_input_link_id=f'PIL_{i:03}',process_id=f'PROC_{stage:03}',material_id=mid,flow_role=role,rate_uom=uom+'/gross t',low_value=rate[0],base_value=rate[1],high_value=rate[2],cost_additive='no',source_or_assumption=mid+'_RATE' if rate[1]!='' else 'utility rate and allocation TBD',notes='Aggregate gross urea basis; stage is reference only, not exclusive consumption location'))
        links.append(row(equipment_id=f'EQ_{stage:03}',material_id=mid,relationship=role,source_or_assumption='generic process association; no separate consumption quantity'))
    for mid,*_ in specs: links.append(row(equipment_id='EQ_009',material_id=mid,relationship='bagging input',source_or_assumption='approved physical components; liner B only'))
    write('approved_bom','material_master.csv',materials); write('approved_bom','routing_process.csv',routes); write('approved_bom','equipment_master.csv',equipment); write('approved_bom','equipment_material_links.csv',links); write('approved_bom','process_input_links.csv',pil)
    cats={'RM_001':('SUPCAT_001','Gas supply'),'PKG_001':('SUPCAT_002','Packaging converters'),'PKG_002':('SUPCAT_002','Packaging converters'),'PKG_003':('SUPCAT_003','Industrial thread suppliers'),'CONS_001':('SUPCAT_004','Process chemical suppliers')}
    write('approved_bom','supplier_category_map.csv',[row(material_id=m,supplier_category_id=c,category_name=n,source_or_assumption='generic teaching category; no actual supplier identity') for m,(c,n) in cats.items()])
    write('evidence','BOM_ASSUMPTIONS_REGISTER.csv',assumptions)
    def check(name,ok,actual,formula='',tag=V): checks.append(dict(check_id=f'V{len(checks)+1:03}',check=name,status='PASS' if ok else 'FAIL',actual=actual,formula_or_basis=formula,provenance_tag=tag))
    def near(a,b): return math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-10)
    for file,key in [('product_master.csv','product_id'),('bom_header.csv','bom_id'),('material_master.csv','material_id'),('routing_process.csv','process_id'),('equipment_master.csv','equipment_id'),('process_input_links.csv','process_input_link_id'),('production_sources.csv','source_id'),('production_nodes.csv','node_id'),('BOM_ASSUMPTIONS_REGISTER.csv','assumption_id'),('BOM_EVIDENCE_REGISTER.csv','evidence_id')]:
        ids=[r[key] for r in tables[file]]; check('Unique IDs: '+file,len(ids)==len(set(ids)),len(ids))
    for file,keys in [('bom_lines.csv',['bom_id','component_id']),('equipment_material_links.csv',['equipment_id','material_id']),('supplier_category_map.csv',['material_id','supplier_category_id'])]:
        ids=[tuple(r[k] for k in keys) for r in tables[file]]; check('Unique composite keys: '+file,len(ids)==len(set(ids)),len(ids))
    mids={m['material_id'] for m in materials}; pids={r['process_id'] for r in routes}; eids={e['equipment_id'] for e in equipment}
    graph={FG:[l['component_id'] for l in lines]}
    def acyclic(n,path): return n not in path and all(acyclic(c,path|{n}) for c in graph.get(n,[]))
    check('No circular BOM',all(acyclic(n,set()) for n in graph),'directed DFS')
    check('Valid parent-child links',all(l['parent_sku']==FG and l['component_id'] in mids and l['bom_id']==BOM for l in lines),'all physical links')
    check('Valid process and equipment links',all(p['process_id'] in pids and p['material_id'] in mids for p in pil) and all(e['process_id'] in pids for e in equipment) and all(l['equipment_id'] in eids and l['material_id'] in mids for l in links) and set(cats)<=mids,'all foreign keys')
    base=[l for l in lines if l['line_status']=='base']; bulk=base[0]
    check('Exactly 50 kg embedded urea',bulk['quantity_per_parent']==bulk['net_requirement']==50,bulk['net_requirement'])
    check('Pack conversion',1000/bulk['net_requirement']==20,20,'1000 kg / 50 kg')
    check('Gross vs net',all(near(l['gross_usage'],l['net_requirement']/(1-l['scrap_yield_percent']/100)) for l in lines),bulk['gross_usage'],'net/(1-loss fraction)')
    check('Liner excluded from base', {l['component_id'] for l in base}=={'SFG_001','PKG_001','PKG_003'} and lines[-1]['alternate_group']=='PKG_CFG','A excludes PKG_002; B adds it')
    check('No process inputs in BOM',not ({p['material_id'] for p in pil}&{l['component_id'] for l in lines}),'disjoint')
    check('No equipment/services in BOM',all(l['component_id'].startswith(('SFG_','PKG_')) for l in lines),'physical only')
    ranges=[(r['low_value'],r['base_value'],r['high_value']) for r in assumptions+pil if isinstance(r['base_value'],(int,float))]
    check('Ordered numeric ranges',all(a<=b<=c for a,b,c in ranges),len(ranges))
    check('Nonnegative quantities',all(a>=0 for a,b,c in ranges) and all(l['gross_usage']>=l['net_requirement']>=0 for l in lines),'all numeric ranges and usages')
    check('Valid effective dates',all(date.fromisoformat(l['effective_from'])==date.fromisoformat(EFFECTIVE) for l in lines+tables['bom_header.csv']),'ISO date; header matches lines')
    total=sum(l['gross_usage']*l['unit_cost_PKR'] for l in base); expected=50/.99*50+1/.99*90+.004/.97*900
    check('Cost roll-up A',near(total,expected),total,'gross bulk*50 + gross PP*90 + gross thread*900')
    check('Cost roll-up B',near(sum(l['gross_usage']*l['unit_cost_PKR'] for l in lines),expected+30/.99),total+30/.99,'A + liner gross*30')
    explosion=[]
    for l in lines:
        net=l['net_requirement']*1000; gross=l['gross_usage']*1000
        explosion.append(dict(component_id=l['component_id'],configuration='B only' if l['line_status']=='optional' else 'A and B',uom=l['component_uom'],net=net,gross=gross,loss_or_reject_allowance=gross-net,rounded_planning_quantity=math.ceil(gross) if l['component_uom']=='pc' else gross,cost_PKR=gross*l['unit_cost_PKR'],provenance_tag=V,formula='1000*net; gross=net/(1-loss); ceil only discrete pcs'))
    write('validation','requirements_1000_bags.csv',explosion)
    check('1000-bag explosion',near(explosion[0]['net'],50000) and near(explosion[0]['gross'],50000/.99) and near(explosion[1]['gross'],1000/.99) and near(explosion[2]['gross'],4/.97) and near(explosion[3]['gross'],1000/.99),explosion[0]['gross'],'bulk kg; separate packaging allowances in explosion')
    gross_t=explosion[0]['gross']/1000
    process=[]
    for p in pil:
        rate=p['base_value']; amount=gross_t*rate if rate!='' else ''
        process.append(dict(process_input_link_id=p['process_input_link_id'],material_id=p['material_id'],gross_urea_t=gross_t,rate=rate,rate_uom=p['rate_uom'],requirement=amount,provenance_tag=V if rate!='' else A,formula='gross tonnes * rate' if rate!='' else 'TBD; no quantity inferred'))
    write('validation','process_requirements_1000_bags.csv',process)
    check('Process rate reconciliation',all(near(p['requirement']/gross_t,r) for p,r in zip(process[:4],[25,.575,.75,.3])) and all(p['requirement']=='' for p in process[4:]),'4 quantified; 5 utilities TBD','gross t * base rate')
    check('No process double counting',all(p['cost_additive']=='no' for p in pil),'all excluded from roll-up')
    check('Capacity reconciliation',sum(r['capacity_t_year'] for r in tables['production_sources.csv'])==tables['production_nodes.csv'][0]['capacity_t_year']==2275000,'2275000 t/year')
    check('Every row tagged',all(r.get('provenance_tag') in (A,R,V,S) for rows in tables.values() for r in rows),'all generated CSV data rows')
    write('validation','BOM_VALIDATION_REPORT.csv',checks)
    print(f'{sum(c["status"]=="PASS" for c in checks)}/{len(checks)} checks passed; A cost {total:.6f} PKR/bag')
    if any(c['status']=='FAIL' for c in checks): raise SystemExit(1)
    (root/'documentation').mkdir(exist_ok=True)
    (root/'documentation'/'README_BOM.md').write_text(README,encoding='utf-8')
README='''# Approved BOM v1.0 — MGT-353, IBA Karachi
Academic teaching model only. No confidential or internal EFERT data accessed. No operational records generated. Seed 42 reserved; deterministic master data and calculated examples are not simulated transactions.

## Run
Python 3.9+; standard library only. `python source/bom_generator.py --output .` from 00_BOM. CSVs are UTF-8. Effective date is a teaching assumption. The generator recreates all CSVs and this README; the generator itself is distributed source. 

## Interpretation
One aggregated PNODE_001 with two source capacities, no actual production split. A uses bulk, PP bag and thread; B adds liner. Physical bulk is 50 kg; gross allowance is 50/0.99 kg. All component quantities are in component UOM; conversion_factor=1 means already normalized (thread 4 g = .004 kg). 1 bag = .05 t; 20 bags/t. Gross usage is expected consumption, not guaranteed physical issue or purchase quantity. Discrete packaging is rounded up only at batch planning; MOQ and lead time are deliberately blank. Scrap_yield_percent means loss %, not yield %. Low/base/high on BOM lines are physical quantity ranges; loss and costs have independent ranges in the assumptions register. Row tags describe the primary input; computed fields gross_usage and cost roll-ups are derived by documented formulas. Criticality, supplier categories and equipment classes are teaching placeholders, not verified plant specifics.

Cost roll-up = sum gross usage times assumed unit cost for active components. Bulk cost is a highly influential manufactured-cost placeholder, presumed inclusive of upstream process costs; do not add gas, memo streams, utilities or conditioner again. This is not a full standard cost or selling price. Utility names and reference-stage assignments are provisional; utility rates remain blank. NH3 and CO2 are internal memo flows, not independent purchased inputs. No physical BOM redesign.

## Downstream contract (not executed)
Use annual unconstrained demand target 2,314,000 t (46,280,000 bags); low/high 2,300,000/2,500,000 t. E02 is company-wide urea sales including other urea variants; SKU demand mapping is an assumption. Generate agricultural seasonality, daily variation and event multipliers using seed 42; scale positive daily weights to target whole bags using largest-remainder allocation, then reconcile exactly. Shipments = min(available stock, unconstrained demand) for lost-sales model; lost sales = demand - shipments. Beginning FG + production - shipments = ending FG (add separately tracked transfers/imports if explicitly modeled). Do not force production to equal sales; at nameplate and 99% yield, if capacity is interpreted as gross production, annual net is 2,252,250 t, so base demand exceeds it by 61,750 t; opening stock or other explicitly modeled supply, higher utilization, or lost sales needed. Confirm whether public nameplate is gross or saleable before applying yield; do not apply twice. No actual source split inferred. Establish opening stock, horizon, event/season weights, capacity basis, lead times, MOQ, supplier parameters, utility rates and cost sensitivity before downstream generation. All simulated operational rows must carry [SYNTHETIC] and method/seed 42.
'''
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--output',type=Path,default=Path(__file__).resolve().parents[1]); generate(ap.parse_args().output)
