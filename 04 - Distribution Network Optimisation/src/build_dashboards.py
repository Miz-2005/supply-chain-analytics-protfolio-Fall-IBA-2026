"""Build dashboards/dashboards.html (self-contained, offline) from data/ and outputs/. No KPI is typed by hand."""
import json
import pandas as pd
import config as c
s = pd.read_csv(c.DATA/"shipments.csv"); O = lambda f: pd.read_csv(c.OUT/f)
s["tkm"] = s.quantity_t*s.road_km; s["capt"] = s.trucks*s.truck_capacity_t; s["closed"] = (s.status == "DELIVERED").astype(int)
s["late"] = ((s.closed == 1) & (s.on_time == 0)).astype(int)
g = s.groupby(["month","origin_id","destination_id","leg_type"]).agg(n=("shipment_id","count"), closed=("closed","sum"), ot=("on_time","sum"), otif=("otif","sum"), late=("late","sum"),
    q=("quantity_t","sum"), f=("freight_pkr","sum"), tkm=("tkm","sum"), cap=("capt","sum")).reset_index()
fact = [[r.month, r.origin_id, r.destination_id, r.leg_type[0], int(r.n), int(r.closed), int(r.ot), int(r.otif), int(r.late), round(r.q,1), round(r.f), round(r.tkm), round(r.cap)] for r in g.itertuples()]
def recs(df): return json.loads(df.to_json(orient="records"))
nodes = pd.read_csv(c.DATA/"nodes.csv")[["node_id","node_name","node_type","province","latitude","longitude"]]
data = dict(fact=fact, nodes=recs(nodes), plans=recs(O("plan_comparison.csv")), flows=recs(O("lane_flows.csv")[["plan","origin_id","destination_id","leg_type","mode","flow_t","in_window"]]),
    scen=recs(O("scenario_results.csv")), sens=recs(O("sensitivity.csv").head(5)), rev=recs(O("site_change_reversals.csv")), regret=recs(O("footprint_regret_summary.csv")),
    stock=recs(pd.read_csv(c.DATA/"dc_stock_monthly.csv")[["month","dc_id","closing_t","outbound_t","storage_capacity_t"]]), hard=recs(O("hard_feasibility.csv")),
    summary=json.load(open(c.OUT/"summary.json")), dccap={k: v[7] for k, v in c.DCS.items()}, dcfix={k: v[4]*12 for k, v in c.DCS.items()}, dcopen={k: v[8] for k, v in c.DCS.items()},
    pcap={k: v[4] for k, v in c.PLANTS.items()}, fleet=c.FLEET_CAP_TRIPS, asis=[d for d, v in c.DCS.items() if v[3]], close=c.CLOSE_COST, disclaimer=c.DISCLAIMER)
html = (c.ROOT/"src"/"dashboard_template.html").read_text().replace("/*DATA*/null", json.dumps(data, separators=(",",":")))
out = c.ROOT/"dashboards"/"dashboards.html"; out.write_text(html); print(out.name, f"{out.stat().st_size/1024:.0f} KB, {len(fact)} fact rows")
