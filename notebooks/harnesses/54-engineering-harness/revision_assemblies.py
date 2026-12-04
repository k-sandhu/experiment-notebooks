"""Four original assembly procurement exercises. Data and models use fictional design rules."""
import csv
from io import StringIO
from itertools import product
from math import sqrt
import random


def structural(b, m, r, s):
    x = s["position_m"] + r["offset_m"]
    weight = s["payload_N"] + m["mass_N"]
    moment = weight*x + r["weight_N"]*x/2
    sag = (weight + .375*r["weight_N"])*x**3/(3*b["EI"])*1000 + moment/m["joint_k"]*x*1000
    return moment/b["capacity_Nm"], sag/s["allow_mm"], (weight+r["weight_N"]+moment/r["lever_m"])/m["bolt_N"]


def civil(b, m, r, s):
    storage = pressure = peak = 0
    for rain in (s["rain1"], s["rain2"], 0):
        incoming = rain*s["area"]*.85/3600
        # Outlet uses the water depth at the beginning of each interval.
        q = min(m["gate_Ls"], sqrt((b["lift_m"] + storage/(1000*b["area_m2"]))/(m["k_gate"]+r["k_line"])),
                incoming+storage/s["dt_s"])
        storage = max(0, storage+(incoming-q)*s["dt_s"])
        peak = max(peak,storage)
        pressure = max(pressure,(q+s["neighbor"])/r["main_Ls"])
    return peak/b["tank_L"], pressure, storage/s["release_L"]


def electric(b, m, r, s):
    # A constant-power converter draws the low-current solution of a quadratic.
    branch = r["ohm"]+m["input_ohm"]
    fixed = s["monitor_A"]
    source = b["V"] - b["source_ohm"]*fixed
    loss_r = b["source_ohm"] + branch
    watts = s["output_W"]/m["eta"]
    amps = 2*watts/(source+sqrt(source**2-4*loss_r*watts))
    voltage = source-loss_r*amps
    heat = amps**2*branch + watts*(1-m["eta"])
    return m["minimum_V"]/voltage, (amps+fixed)/(b["rated_A"]*s["derate"]), heat/(r["cool_W"]*s["cool_factor"])


def thermal(b, m, r, s):
    # Parallel bays interact through a shared filter and the fan curve.
    ka, kb = m["kA"]*s["dustA"], r["kB"]*s["dustB"]
    f = sqrt(kb)/(sqrt(ka)+sqrt(kb))
    q = sqrt(b["pressure"]/(b["fan_k"]+r["common_k"]+ka*f*f))
    rise = (s["loadA"]/f+s["loadB"]/(1-f)*m["recirc"])/(1.2*q)
    other = s["loadB"]/(1.2*q*(1-f))
    return rise/s["limitA"], other/s["limitB"], q/r["max_flow"]


SPECS = {
"fixture": dict(title="Cantilevered map-table arm", fn=structural, metrics="moment_ratio tip_ratio bolt_ratio",
 fields=("capacity_Nm EI","mass_N joint_k bolt_N","offset_m weight_N lever_m"),
 parts=([(90,3400),(110,4600),(140,6400),(170,8300),(200,11400)],
        [(12,30000,650),(20,46000,720),(16,56000,800),(23,65000,870),(30,80000,1000)],
        [(.02,8,.20),(.08,10,.17),(.05,12,.23),(.09,18,.27)]),
 env="position_m payload_N allow_mm", old=[(.42,150,2.3),(.55,105,2.3),(.35,180,1.8)],
 new=[(.46,165,2.8),(.55,135,3.5),(.41,185,2.6)],
 rule="""Extend the arm by route offset: x=position_m+offset_m. P=payload_N+mass_N includes the joint. Route weight is uniform; root moment M=P*x+weight_N*x/2. moment_ratio=M/capacity_Nm. Tip movement in mm is 1000*((P+0.375*weight_N)*x^3/(3*EI)+M*x/joint_k); divide by allow_mm for tip_ratio. EI is in N m^2 and joint_k in Nm/radian. Mount force is P+weight_N+M/lever_m; divide by bolt_N for bolt_ratio."""),
"drainage": dict(title="Rain-garden storage and outlet assembly",fn=civil,metrics="tank_ratio main_ratio carry_ratio",
 fields=("tank_L area_m2 lift_m","gate_Ls k_gate","k_line main_Ls"),
 parts=([(180,.5,.32),(240,.58,.43),(300,.70,.55),(380,.8,.58),(460,.92,.72)],
        [(2.9,.014),(3.4,.017),(3.9,.023),(4.4,.025),(4.6,.019)],
        [(.012,5.0),(.018,5.4),(.026,5.8),(.031,6.1)]),
 env="rain1 rain2 area dt_s neighbor release_L",old=[(58,64,280,110,1.5,135),(77,32,290,120,2,115),(36,80,260,135,1.6,120)],
 new=[(73,70,290,120,1.7,115),(89,43,285,120,1.8,110),(43,92,260,130,1.8,110)],
 rule="""Each mode starts empty. Use rain1, rain2 then zero mm/h in three steps lasting dt_s each. Input I=rain*area*0.85/3600 L/s (area m^2). With starting storage S litres, outlet Q=min(gate_Ls,sqrt((lift_m+S/(1000*area_m2))/(k_gate+k_line)),I+S/dt_s) L/s. Coefficients are metres/(L/s)^2. Update S=max(0,S+(I-Q)*dt_s), without truncating at tank volume. tank_ratio=maximum ending S/tank_L; main_ratio=max over steps of (Q+neighbor)/main_Ls; carry_ratio=final S/release_L. Neighbor is a separate drain in L/s."""),
"electric": dict(title="Low-voltage museum lighting supply",fn=electric,metrics="voltage_ratio supply_ratio heat_ratio",
 fields=("V source_ohm rated_A","eta input_ohm minimum_V","ohm cool_W"),
 parts=([(12,.13,6),(12.4,.12,6.5),(12.6,.095,7),(13,.09,8),(13.2,.08,9)],
        [(.82,.08,10.8),(.86,.075,11),(.89,.055,11.1),(.92,.05,11.3),(.95,.04,11.4)],
        [(.12,10),(.15,13),(.09,14),(.07,16)]),
 env="output_W monitor_A derate cool_factor",old=[(43,.8,.91,.88),(47,.35,.87,1),(33,1.6,.82,.85)],
 new=[(55,.85,.89,.87),(57,.5,.86,.91),(45,1.8,.84,.84)],
 rule="""One monitor draws fixed current F=monitor_A at the supply, upstream of the lighting branch. Lighting converter input power W=output_W/eta. E=V-source_ohm*F; branch resistance D=input_ohm+ohm; T=source_ohm+D. The physical low-current root in amperes is I=2*W/(E+sqrt(E^2-4*T*W)); all listed combinations have positive discriminant. voltage_ratio=minimum_V/(E-T*I). supply_ratio=(I+F)/(rated_A*derate). Cable and converter share an enclosure: heat_ratio=(I^2*D+W*(1-eta))/(cool_W*cool_factor)."""),
"thermal": dict(title="Paired exhibit ventilation plenums",fn=thermal,metrics="inlet_ratio exhaust_ratio flow_ratio",
 fields=("pressure fan_k","kA recirc","kB common_k max_flow"),
 parts=([(128,.115),(145,.112),(168,.10),(192,.105),(220,.11)],
        [(.32,.05),(.39,.07),(.43,.045),(.34,.035),(.46,.025)],
        [(.33,.13,24),(.43,.15,26),(.37,.17,27),(.49,.15,28)]),
 env="dustA dustB loadA loadB limitA limitB",old=[(1.2,1,98,95,10,10),(1,1.4,84,115,10,10),(1.5,1.2,103,77,10,9)],
 new=[(1.3,1.15,125,108,10.5,10),(1.1,1.6,92,134,10,10),(1.6,1.1,116,86,10,9)],
 rule="""Fan head is pressure-fan_k*Q^2 in Pa (flows in L/s; all loss coefficients in Pa/(L/s)^2). Let a=kA*dustA, b=kB*dustB and f=sqrt(b)/(sqrt(a)+sqrt(b)). Equal parallel pressure drops give Q=sqrt(pressure/(fan_k+common_k+a*f^2)). A receives f*Q and B receives (1-f)*Q. Their loads are watts. inlet_ratio=(loadA/f+recirc*loadB/(1-f))/(1.2*Q*limitA), including recirculation from B. exhaust_ratio=loadB/(1.2*Q*(1-f)*limitB); both temperature limits in kelvins. flow_ratio=Q/max_flow; max_flow is an upper limit.""")
}


def _csv(header, records):
    stream = StringIO()
    writer = csv.writer(stream,lineterminator="\n")
    writer.writerow(header.split())
    writer.writerows(records)
    return stream.getvalue()


def _read(text):
    return list(csv.DictReader(StringIO(text)))


def evaluate_assembly(case_id, public_files):
    files = public_files
    release = _read(files.get("change_order.csv", files["issue.csv"]))[0]
    assert case_id == release["case"]
    spec = SPECS[release["family"]]
    modes = _read(files[release["schedule"]])
    scenarios = [{k:float(v) for k,v in row.items() if k not in ("sheet_id","mode")} for row in modes]
    parts = _read(files["assembly_catalog.csv"])
    accepted = {(row["left"],row["right"]) for row in _read(files[release["interfaces"]])}
    kinds = [[p for p in parts if p["kind"]==kind] for kind in ("base","module","route")]
    eligible = []
    for b,m,r in product(*kinds):
        ids = [p["option"] for p in (b,m,r)]
        if any(pair not in accepted for pair in zip(ids,ids[1:])):
            continue
        numbers = [{key:float(p[key]) for key in fields.split()} for p,fields in zip((b,m,r),spec["fields"])]
        metrics = list(map(max,zip(*(spec["fn"](*numbers,s) for s in scenarios))))
        if max(metrics)<=1+1e-12:
            eligible.append((sum(int(p["price"]) for p in (b,m,r)),"+".join(ids),metrics))
    eligible.sort()
    winner = eligible[0][1] if eligible else None
    values = eligible[0][2] if eligible else [None]*3
    old = None
    if "change_order.csv" in files:
        old = evaluate_assembly(case_id,{k:v for k,v in files.items() if k!="change_order.csv"})["option"]
    return dict(revision=release["revision"],decision="select_option" if eligible else "no_feasible_option",option=winner,
                metrics=dict(zip(spec["metrics"].split(),values)),sources=dict(release=release["row_id"],
                schedule=modes[0]["sheet_id"],method="EQ-"+case_id,catalog=parts[0]["lot"]),
                eligible_options=sorted(e[1] for e in eligible),expected_withdrawn=bool(old and old!=winner))


def build_assembly_cases():
    out = []
    for n,(family,spec) in enumerate(SPECS.items()):
        cid = "assembly-"+family
        rng = random.Random(4107+n)
        codes = [[prefix+str(i) for i in rng.sample(range(10,99),len(records))]
                 for prefix,records in zip("BMR",spec["parts"])]
        all_fields = [word for group in spec["fields"] for word in group.split()]
        records = []
        for kind,ids,fields,options,prices in zip(("base","module","route"),codes,spec["fields"],spec["parts"],
                                                  ([24,28,31,38,43],[9,12,14,18,21],[6,8,11,15])):
            for identifier,values,price in zip(ids,options,prices):
                properties = dict(zip(fields.split(),values))
                records.append(["LOT-"+cid,identifier,price,kind]+[properties.get(k,"") for k in all_fields])
        rng.shuffle(records)
        # Catalog interface patterns include cross-grade combinations and a few restricted adapters.
        bm = [(codes[0][i],codes[1][j]) for i,j in [(0,0),(0,2),(1,0),(1,1),(1,3),(2,1),(2,2),(3,0),(3,2),(3,3),(4,1),(4,3),(4,4)]]
        mr = [(codes[1][j],codes[2][k]) for j,k in [(0,0),(0,2),(1,0),(1,1),(2,1),(2,3),(3,0),(3,2),(4,2),(4,3)]]
        header = "row_id case revision family schedule interfaces"
        def modes(rev,data):
            return _csv("sheet_id mode "+spec["env"],[(rev+"-ENV-"+cid,i,*s) for i,s in enumerate(data,1)])
        files = {"brief.txt":f"""{spec['title']}. Choose a complete assembly for all three simultaneous-load scenarios. Install one component of each kind. Write option as base+module+route, using literal plus signs without spaces and original component codes. Both adjacent pairs must be listed in the effective interface release; unlisted pairs cannot ship. Each release names a full schedule and a full approved-pairs file. A change order supersedes both original attachments.
Evaluate all three dimensionless ratios in every scenario. Report the worst value for each independently. Each must be <=1 before rounding. Choose lowest sum of catalog prices (credits); ties use lexical order of complete option string. Report all eligible full assemblies sorted lexically. If none qualify use decision no_feasible_option, null option and null metrics; otherwise use select_option. Withdraw a displaced initial approval.
Metrics (exact keys): {spec['metrics']}.
Required sources: release=effective row_id; schedule=effective sheet_id; method=calculation row ID; catalog=lot. Copy identifiers verbatim.""",
                 "issue.csv":_csv(header,[("ISS-"+cid,cid,"R1",family,"modes_A.csv","pairs_A.csv")]),
                 "modes_A.csv":modes("A",spec["old"]), "pairs_A.csv":_csv("left right",bm+mr),
                 "calculation.txt":"Row ID EQ-"+cid+"\n"+spec["rule"],
                 "assembly_catalog.csv":_csv("lot option price kind "+" ".join(all_fields),records)}
        initial = evaluate_assembly(cid,files)
        # The signed replacement pair register removes three specific adapter approvals.
        pair_indexes = [(0,0),(1,1),(2,2),(3,3)]
        i,j = pair_indexes[n]
        retired = {(codes[0][i], codes[1][j]), (codes[1][1],codes[2][0]),(codes[1][2],codes[2][1])}
        new_pairs = [p for p in bm+mr if p not in retired]
        change = {"change_order.csv":_csv(header,[("CO-"+cid,cid,"R2",family,"modes_B.csv","pairs_B.csv")]),
                  "modes_B.csv":modes("B",spec["new"]), "pairs_B.csv":_csv("left right",new_pairs)}
        revised = evaluate_assembly(cid,files|change)
        nodes = [dict(id=kind,x=x,y=.52,label=kind.capitalize()+"\n"+code)
                 for kind,x,code in zip(("base","module","route"),(.17,.50,.82),(initial["option"] or "?+?+?").split("+"))]
        design = dict(title=spec["title"],subtitle="Three-component package | "+cid,nodes=nodes,
                      edges=[{"from":"base","to":"module","label":"interface"},{"from":"module","to":"route","label":"interface"}],
                      revision=dict(before="Released "+str(initial["option"]),after="New operating loads and interface approvals.",
                                    decision="Revised disposition: "+str(revised["option"] or revised["decision"])))
        out.append(dict(id=cid,family=family,initial_files=files,revision_files=change,initial=initial,revised=revised,design=design))
    return out
