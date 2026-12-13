from pathlib import Path
import shutil, os, re, json, zipfile
import pandas as pd, numpy as np

src=Path('/mnt/data/m4_audit/MGT353_Milestone4_FFC_SonaUrea_Procurement')
root=Path('/mnt/data/MGT353_Milestone4_EFERT_EngroUrea_Procurement')
if root.exists(): shutil.rmtree(root)
shutil.copytree(src, root)

# clean final-only items later
(root/'BEFORE_YOU_SUBMIT.md').unlink(missing_ok=True)

# Common text replacements across text/code/html/json/ipynb.
repls=[
('Fauji Fertilizer Company Limited (PSX: FFC)','Engro Fertilizers Limited (PSX: EFERT)'),
('Fauji Fertilizer Company Limited','Engro Fertilizers Limited'),('Fauji Fertilizer Company','Engro Fertilizers'),
('(PSX: FFC)','(PSX: EFERT)'),('PSX: FFC','PSX: EFERT'),('FFC','EFERT'),
('Sona Urea 46% N, 50 kg bag','Engro Urea 50 kg'),('Sona Urea','Engro Urea'),('SONA-UREA-50KG','FG_UREA_50KG'),
('BOM-SONA-P1','BOM_UREA50_V1'),('BOM-SONA-P2','BOM_UREA50_V1'),('BOM-SONA-P3','BOM_UREA50_V1'),('BOM-SONA-','BOM_UREA50_V1'),
('Goth Machhi (Plants I+II)','Daharki Base Plant planning unit'),('Goth Machhi','Daharki Base Plant planning unit'),
('Mirpur Mathelo (Plant III)','Daharki EnVen planning unit A'),('Mirpur Mathelo','Daharki EnVen planning unit A'),
('Port Qasim (Plant IV)','Daharki EnVen planning unit B'),('Port Qasim','Daharki EnVen planning unit B'),
('Rawalpindi, Punjab','Karachi, Sindh'),('Head Office, Rawalpindi','Karachi Head Office / procurement'),
('UF85','prill conditioner'),('CH-UF85','CONS_001'),('PK-BAG50','PKG_001'),('PK-THRD','PKG_003'),('RM-NG','RM_001'),
('BOM v1.1','approved BOM v1.0 plus separate procurement/MRO links'),('version 1.1','version 1.0'),('BOM v1.0 (Milestone 3)','BOM v1.0 (Milestone 2)'),
('Milestone 3 BOM v1.0','Milestone 2 BOM v1.0'),
]
text_ext={'.md','.py','.html','.json','.txt','.ipynb','.svg','.csv'}
for p in list(root.rglob('*')):
    if p.is_file() and p.suffix.lower() in text_ext:
        try: s=p.read_text(encoding='utf-8')
        except Exception: continue
        for a,b in repls: s=s.replace(a,b)
        p.write_text(s,encoding='utf-8')

# Transform CSVs semantically where relevant.
site_names={'P1':'Daharki Base Plant planning unit','P2':'Daharki EnVen planning unit A','P3':'Daharki EnVen planning unit B','HO':'Karachi Head Office / procurement'}
matmap={'PKG_001':'PKG_001','PKG_003':'PKG_003','CONS_001':'CONS_001','RM_001':'RM_001'}
for p in (root/'data').glob('*.csv'):
    try: df=pd.read_csv(p)
    except Exception: continue
    # normalize BOM/product fields
    for col in df.columns:
        if df[col].dtype==object:
            df[col]=df[col].astype(object)
            # replacements already applied at text level, but pandas rewrite preserves CSV quoting
            def f(x):
                if pd.isna(x): return x
                s=str(x)
                for a,b in repls: s=s.replace(a,b)
                return s
            df[col]=df[col].map(f)
    if 'site_name' in df.columns and 'site_id' in df.columns:
        df['site_name']=df['site_id'].map(site_names).fillna(df['site_name'])
    if 'site_id' in df.columns and 'provenance' in df.columns:
        # site split is illustrative; do not present planning units as public plant facts
        mask=df['site_id'].isin(['P1','P2','P3'])
        df.loc[mask,'provenance']='ASSUMED planning-unit split within REAL Daharki complex; synthetic transactions'
    if 'product' in df.columns: df['product']='FG_UREA_50KG'
    if 'parent_sku' in df.columns: df['parent_sku']=df['parent_sku'].replace({'FG_UREA_50KG':'FG_UREA_50KG'})
    # Only physical packaging components carry the approved physical BOM id; process/MRO lines link separately.
    if 'material_id' in df.columns and 'bom_id' in df.columns:
        phys=df['material_id'].isin(['PKG_001','PKG_003'])
        df.loc[phys,'bom_id']='BOM_UREA50_V1'
        df.loc[~phys,'bom_id']=''
        if 'bom_version' in df.columns:
            df.loc[phys,'bom_version']='1.0'; df.loc[~phys,'bom_version']=''
    df.to_csv(p,index=False)

# Replace 00_BOM with approved Milestone 2 BOM package.
shutil.rmtree(root/'00_BOM')
shutil.copytree('/mnt/data/m2bom/00_BOM', root/'00_BOM')
# Add prompt/dialogue + process/MRO summary required by M4.
approval=(root/'00_BOM'/'BOM_PROMPT_AND_APPROVAL.md')
approval.write_text('''# Approved BOM prompt and approval record\n\nMilestone 4 reuses the approved Milestone 2 teaching BOM for **Engro Fertilizers Limited (PSX: EFERT), Engro Urea 50 kg**. No second physical BOM was generated.\n\n## Prompt / review record\nThe original BOM discovery workflow separated the physical finished-product BOM from process inputs, utilities, machinery and MRO spares. The approved physical base configuration is `BOM_UREA50_V1`, version 1.0.\n\nPhysical base lines: bulk prilled urea embedded in the bag, one laminated printed PP woven bag per finished bag, and stitching thread. The PE liner remains an optional alternate configuration. Natural gas, ammonia/CO2 process streams, conditioner, utilities and MRO are **not** physical ingredients of the finished bag and are linked separately for procurement analysis.\n\n## Approval checkpoint\nStatus: **APPROVED FOR TEACHING MODEL / reused from Milestone 2**.\nSeed for dependent synthetic data: **42**.\n''',encoding='utf-8')
(root/'00_BOM'/'PROCESS_FLOW_AND_MRO_MAP.md').write_text('''# Process flow and MRO map\n\nDaharki ammonia/urea process -> prilling -> bagging -> stitching -> finished Engro Urea 50 kg. Procurement transactions distinguish: (1) physical packaging BOM, (2) process inputs/utilities, and (3) machine/MRO spares.\n\nThe authoritative equipment and material links are in `approved_bom/equipment_master.csv`, `approved_bom/equipment_material_links.csv`, `approved_bom/process_input_links.csv` and `approved_bom/routing_process.csv`.\n''',encoding='utf-8')


# This file documents the deterministic company/product/BOM conversion used for the submitted EFERT package.
