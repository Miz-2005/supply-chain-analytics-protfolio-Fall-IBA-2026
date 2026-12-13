"""Final EFERT Milestone 3 validation and independent checks."""
import hashlib, json, math, subprocess, sys
import pandas as pd
import config as c, network as n
D=lambda f: pd.read_csv(c.DATA/f); O=lambda f: pd.read_csv(c.OUT/f)
T=[]
def t(group,name,ok,detail): T.append(dict(id=f"V{len(T)+1:02d}",group=group,test=name,result="PASS" if ok else "FAIL",detail=detail))
s,d,l,nd,fr=D('shipments.csv'),D('demand_monthly.csv'),D('lanes_and_distances.csv'),D('nodes.csv'),D('freight_rates.csv')
fin=s[s.final_delivery_flag==1]; st=D('dc_stock_monthly.csv'); dzm=D('zone_district_map.csv')
t('Keys','Shipment IDs unique',s.shipment_id.is_unique,f'{len(s):,} rows')
t('Keys','At least 15,000 shipment rows',len(s)>=15000,f'{len(s):,} rows')
t('Keys','No duplicate rows ignoring ID',not s.drop(columns='shipment_id').duplicated().any(),'0 duplicates expected')
t('Keys','Lane/node/zone-month keys unique',l.lane_id.is_unique and nd.node_id.is_unique and not d.duplicated(['month','zone_id']).any(),f'{len(l)} lanes, {len(nd)} nodes, {len(d)} zone-months')
t('Foreign keys','Every shipment lane exists',s.lane_id.isin(l.lane_id).all(),f"orphans={(~s.lane_id.isin(l.lane_id)).sum()}")
t('Foreign keys','Every lane endpoint is a node',l.origin_id.isin(nd.node_id).all() and l.destination_id.isin(nd.node_id).all(),'both ends checked')
t('Foreign keys','Every lane has one freight rate',set(l.lane_id)==set(fr.lane_id) and fr.lane_id.is_unique,f'{len(fr)} rates')
t('Dates','24 complete months',d.month.nunique()==24 and s.month.nunique()==24,f'{d.month.min()} to {d.month.max()}')
dd,pr,de=(pd.to_datetime(s[x]) for x in ('dispatch_date','promised_date','delivered_date')); op=s.status=='IN_TRANSIT'
t('Dates','Dispatch before promised',(dd<pr).all(),'all rows')
t('Dates','Delivered on/after dispatch',(de[~op]>=dd[~op]).all(),'closed rows')
t('Missing values','Open shipment blanks preserved',s[['delivered_date','on_time','in_full','otif']].isna().any(axis=1).eq(op).all(),f'{op.sum()} open rows')
t('Units','Bags x 0.05 = tonnes',(s.bags*c.BAG_T-s.quantity_t).abs().max()<.006,'max diff %.4f t'%((s.bags*c.BAG_T-s.quantity_t).abs().max()))
t('Units','Positive quantities and ordered >= shipped',(s.quantity_t>0).all() and (s.ordered_t>=s.quantity_t-1e-6).all(),'all rows')
t('Units','Truck capacity not exceeded',(s.quantity_t<=s.trucks*s.truck_capacity_t+1e-6).all(),'all rows')
for y,v in c.ANNUAL_SALES.items():
    q=fin[fin.month.str[:4]==str(y)].quantity_t.sum(); t('Reconciliation',f'{y} final-leg tonnes = Engro public sales anchor',abs(q-v)<.5,f'{q:,.1f} vs {v:,} t')
a=fin.groupby(['month','destination_id'])[['quantity_t','ordered_t']].sum(); b=d.set_index(['month','zone_id'])
t('Reconciliation','Final-leg tonnes = fulfilled demand',(a.quantity_t.values-b.fulfilled_demand_t.reindex(a.index).values).__abs__().max()<.01 and len(a)==312,'312 zone-months')
t('Reconciliation','Ordered tonnes = unconstrained demand',abs(a.ordered_t.values-b.unconstrained_demand_t.reindex(a.index).values).max()<.01,'312 zone-months')
sp=d[['month','seasonality_index']].drop_duplicates(); t('Reconciliation','Seasonality averages 1.0 each year',all(abs(g.seasonality_index.mean()-1)<1e-5 for _,g in sp.groupby(sp.month.str[:4])),'2024 and 2025')
t('Stock','DC stock rolls forward',(st.opening_t+st.inbound_t-st.inbound_damage_t-st.outbound_t-st.closing_t).abs().max()<.02,'every DC-month')
t('Stock','DC stock within capacity',(st.closing_t>=0).all() and (st.closing_t<=st.storage_capacity_t).all(),f"min {st.closing_t.min():,.0f} t")
m=s.merge(l[['lane_id','rate_key']],on='lane_id'); exp=m.apply(lambda r:r.quantity_t*n.lane_rate(r.rate_key,r.road_km,r.fuel_index),axis=1)
t('Freight','Synthetic freight within 10% of rate card',((m.freight_pkr/exp-1).abs()<.10).all(),'max deviation %.1f%%'%((m.freight_pkr/exp-1).abs().max()*100))
S=json.load(open(c.OUT/'summary.json')); P=O('plan_comparison.csv').set_index('plan'); sc=O('scenario_results.csv'); F=O('lane_flows.csv'); E=O('footprint_enumeration.csv')
t('Model','Enumerated location-allocation optimum equals reported optimum',abs(S['milp_objective']-S['enumeration_best_objective'])<1 and sorted(S['milp_footprint'])==str(S['enumeration_best']).split(),str(S['enumeration_best']))
t('Model','DC flow balance <0.1t',max(P.max_balance_error_t.max(),sc.max_balance_error_t.max())<.1,f"max {max(P.max_balance_error_t.max(),sc.max_balance_error_t.max()):.6f} t")
t('Model','Seven cost lines reconcile',abs(P[[x for x in P.columns if x.endswith('_pkr') and x in ['production_pkr','freight_pkr','handling_pkr','dc_fixed_pkr','opening_closing_pkr','dc_holding_pkr','transit_holding_pkr']]].sum(axis=1)-P.total_cost_pkr).max()<1,'all base plans')
t('Model','Base optimised plans meet service floor',(P.loc[['Re-route only (as-is DCs)','Recommended network','MILP optimum']].in_window_share>=c.MIN_NETWORK_INWIN-1e-6).all(),f'floor {c.MIN_NETWORK_INWIN:.1%}')
hf=O('hard_feasibility.csv').set_index('scenario_id').hard_model_status
t('Model','Demand +20% and plant outage report infeasibility without recourse',hf['S2']=='Infeasible' and hf['S3']=='Infeasible','S2/S3')
t('Model','Required five scenarios present',set(['S1','S2','S3','S4','S5']).issubset(set(sc.scenario_id)),','.join(sorted(sc.scenario_id.unique())))
# reproducibility
H=lambda:{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(c.DATA.glob('*.csv'))}
h1=H(); subprocess.run([sys.executable,str(c.ROOT/'src'/'generate_data.py')],check=True,capture_output=True); h2=H(); t('Reproducibility','Seed 42 rebuild gives identical CSVs',h1==h2,f'{len(h1)} files by SHA-256')
pd.DataFrame([dict(file=k,sha256=v) for k,v in h2.items()]).to_csv(c.OUT/'data_checksums.csv',index=False)
# independent calculations
HC=[]
def hc(name,working,hand,model,unit): HC.append(dict(check=name,working=working,hand_result=hand,model_result=model,unit=unit,difference=hand-model,checked_by='Independent recalculation',status='PASS' if abs(hand-model)<=max(1e-6,abs(model)*1e-4) else 'CHECK'))
# 1 distance/rate
r=l[l.lane_id=='P1-Z04-ROAD'].iloc[0]; lat1,lon1,lat2,lon2=map(math.radians,(c.PLANTS['P1'][1],c.PLANTS['P1'][2],c.ZONES['Z04'][3],c.ZONES['Z04'][4])); km=2*6371*math.asin(math.sqrt(math.sin((lat2-lat1)/2)**2+math.cos(lat1)*math.cos(lat2)*math.sin((lon2-lon1)/2)**2))*c.CIRCUITY; hand=900+7.6*round(km,1); model=float(fr.set_index('lane_id').loc['P1-Z04-ROAD','effective_pkr_per_t']); hc('1. Direct road rate, Daharki to Bahawalpur',f'haversine x 1.30={km:.1f} km; 900 + 7.6 x km',hand,model,'PKR/t')
# 2 Nowshera safety stock
iv=D('inventory_params.csv').set_index('location_id').loc['D6']; dem=n.annual_demand(); zs=iv.reference_zones.split('|'); mu=sum(dem[z]/365 for z in zs); sd=math.sqrt(sum((0.60*(dem[z]/365))**2 for z in zs)); lt=.5+n.haversine(c.PLANTS['P1'][1:3],c.DCS['D6'][1:3])*c.CIRCUITY/400; ss=c.Z_SL*sd*math.sqrt(lt+c.REVIEW_DAYS); hc('2. Safety stock, Nowshera DC',f'1.645 x sigma_daily x sqrt({lt:.3f}+7)',round(ss,1),float(iv.safety_stock_t),'t')
# 3 savings/service bridge
asis=P.loc['As-is rule']; rec=P.loc['Recommended network']; hand=(rec.total_cost_pkr-asis.total_cost_pkr)/1e9; model=(S['recommended_total']-S['as_is_total'])/1e9; hc('3. Cost premium of service-improved network','recommended total - as-is total',hand,model,'PKR bn')
pd.DataFrame(HC).to_csv(c.OUT/'hand_checks.csv',index=False); t('Hand checks','Three independent calculations match',all(x['status']=='PASS' for x in HC),'3 of 3')
R=pd.DataFrame(T); R.to_csv(c.OUT/'validation_results.csv',index=False); print(R.to_string(index=False)); print('\n',pd.DataFrame(HC).drop(columns='working').to_string(index=False)); print(f"\n{(R.result=='PASS').sum()} of {len(R)} tests passed")
sys.exit(int((R.result=='FAIL').any()))
