"""Fictional design-office exercises and a release-aware reference enumerator."""
import csv
import io
import random


def fixture(o, s):
    span, x, p, q = (s[k] for k in ("span_m", "x_m", "payload_N", "rail_N"))
    contact = (p*x + (q + o["dead_N"])*span/2)/span
    left = p + q + o["dead_N"] - contact
    moment = left*x - (q + o["dead_N"])*x*x/(2*span)
    return (1.2*max(left, contact)/o["seat_N"], 1.25*moment/o["bend_Nm"],
            p*x*x*(span-x)**2/(3*span*o["EI_Nm2"])*1000/s["sag_mm"])


def drainage(o, s):
    stored = peak = discharge = 0
    for rain in (s["first_mm_h"], s["second_mm_h"], 0):
        inflow = rain*s["area_m2"]*s["runoff"]/3600
        sent = min(o["out_Ls"], stored/s["step_s"] + inflow)
        stored = max(0, stored + (inflow-sent)*s["step_s"])
        peak, discharge = max(peak, stored), max(discharge, sent)
    return (peak/o["tank_L"], (discharge+s["other_Ls"])/s["main_Ls"],
            stored/s["end_L"])


def electric(o, s):
    a, b = s["a_A"], s["b_A"]
    shared = (a+b)*o["trunk_mohm"]/1000
    da = shared + a*o["spurA_mohm"]/1000
    db = shared + b*o["spurB_mohm"]/1000
    heat = (a+b)*shared + a*(da-shared) + b*(db-shared)
    return (max(da/s["allowA_V"], db/s["allowB_V"]), heat/o["heat_W"],
            (a+b)/(o["rated_A"]*s["derate"]))


def thermal(o, s):
    # One fan feeds two parallel passages. All loss laws are quadratic.
    ka, kb = o["kA"]*s["filterA"], o["kB"]*s["filterB"]
    frac = kb**0.5/(ka**0.5+kb**0.5)
    total = (o["head_Pa"]/(o["fan_k"] + s["duct_k"] + ka*frac**2))**0.5
    rise_a = s["loadA_W"]/(1.2*total*frac)
    rise_b = s["loadB_W"]/(1.2*total*(1-frac))
    return (rise_a/s["riseA_K"], rise_b/s["riseB_K"], total/s["flow_limit_Ls"])


# Each codebook describes a separate procurement exercise. Ratios are demand/limit.
FAMILIES = {
"fixture": (fixture, "Portable light-table rail", "seat_ratio bend_ratio sag_ratio",
"span_m x_m payload_N rail_N sag_mm", "dead_N seat_N bend_Nm EI_Nm2",
[(1.2,.32,110,36,1.8),(1.2,.86,130,36,1.8)],
[(1.2,.32,145,36,1.8),(1.2,.86,195,36,1.8)],
[(12,155,55,1900),(9,190,65,2200),(20,210,72,2500),(18,260,92,3100),(28,310,120,3400),(15,170,110,3900),(12,300,47,3000),(12,290,110,700)],
"""Treat two seats as simple supports. Span L, distance x from left. Payload P is concentrated at x. Rail and option dead weight form one uniform total W. Right reaction R=(P*x+W*L/2)/L; left reaction H=P+W-R. seat_ratio=1.20*max(H,R)/seat_N. At the specified inspection section x only, bend_ratio=1.25*(H*x-W*x^2/(2*L))/bend_Nm. The allowable incremental sag applies to the payload alone: sag_ratio=1000*P*x^2*(L-x)^2/(3*L*EI_Nm2*sag_mm).""",
("Seat reactions","Section moment","Incremental sag")),
"drainage": (drainage, "Courtyard runoff demonstration tank", "storage_ratio main_ratio residual_ratio",
"first_mm_h second_mm_h area_m2 runoff step_s other_Ls main_Ls end_L","tank_L out_Ls",
[(35,64,300,.8,120,1.2,6,120),(72,30,300,.8,120,1.8,6,120)],
[(63,88,300,.8,120,1.2,6,120),(92,45,300,.8,120,1.8,6,120)],
[(160,3.3),(210,3.6),(260,3.9),(330,4.1),(420,4.2),(650,4.7),(145,3.0),(220,4.6)],
"""Each scenario starts with an empty tank. Apply first_mm_h, second_mm_h, then zero rain in three equal steps. Inflow I in L/s = rain*area_m2*runoff/3600. At each step outlet Q=min(out_Ls,I+starting_storage/step_s). Ending storage in litres = starting_storage+(I-Q)*step_s. No spill credit. storage_ratio=largest ending storage/tank_L; main_ratio=largest (Q+other_Ls)/main_Ls; residual_ratio=third ending storage/end_L. The adjacent drain contributes other_Ls throughout.""",
("Tank storage","Shared main","End storage")),
"electric": (electric, "Classroom instrument distribution board","drop_ratio heat_ratio current_ratio",
"a_A b_A allowA_V allowB_V derate","trunk_mohm spurA_mohm spurB_mohm heat_W rated_A",
[(3,1.5,.55,.55,.82),(1.6,3.5,.55,.60,.90)],
[(4.5,2,.55,.55,.82),(2,5,.55,.60,.90)],
[(66,63,66,4,7),(59,61,58,4.4,8),(54,57,53,4.8,8.5),(42,48,49,5,9),(38,39,45,5.5,10),(63,35,78,5.9,12),(44,52,40,2.3,12),(50,58,62,6,6)],
"""All tabulated resistances are complete loop resistances in milliohms, already including return. Convert to ohms. Two simultaneously loaded branches draw a_A and b_A from one trunk. Trunk drop T=(a+b)*trunk resistance. Far-end drops A=T+a*spurA resistance and B=T+b*spurB resistance. drop_ratio=max(A/allowA_V,B/allowB_V). heat_ratio=((a+b)*T+a*(A-T)+b*(B-T))/heat_W. current_ratio=(a+b)/(rated_A*derate). This is a fictional classroom calculation.""",
("Far-end drop","Total loss","Derated feed")),
"thermal": (thermal,"Two-bay display cabinet ventilation","bayA_ratio bayB_ratio flow_ratio",
"filterA filterB duct_k loadA_W loadB_W riseA_K riseB_K flow_limit_Ls","head_Pa fan_k kA kB",
[(1,1,.11,95,80,10,10,30),(1.3,1.1,.14,75,100,10,10,30)],
[(1.6,1.2,.14,135,105,10,10,30),(1.4,1.6,.16,100,145,10,10,30)],
[(115,.10,.34,.38),(140,.11,.38,.36),(160,.11,.42,.40),(190,.10,.38,.39),(215,.11,.40,.39),(250,.09,.28,.27),(170,.10,.52,.27),(155,.10,.26,.58)],
"""The fan head equals head_Pa minus fan_k*Q^2, where Q is total L/s. A common duct consumes duct_k*Q^2. Parallel passage coefficients are u=kA*filterA and v=kB*filterB (all coefficients in Pa/(L/s)^2). Equal passage pressure drops give A's flow fraction f=sqrt(v)/(sqrt(u)+sqrt(v)). Thus Q=sqrt(head_Pa/(fan_k+duct_k+u*f^2)). Bay temperature rises in kelvins are loadA_W/(1.2*f*Q) and loadB_W/(1.2*(1-f)*Q). Divide these by riseA_K and riseB_K to get bayA_ratio and bayB_ratio. flow_ratio=Q/flow_limit_Ls; the limit is an upper limit imposed by the display housing.""",
("Bay A rise","Bay B rise","Housing flow"))}


def table(columns, rows):
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(columns.split())
    writer.writerows(rows)
    return stream.getvalue()


def rows(txt):
    return list(csv.DictReader(io.StringIO(txt)))


def evaluate_case(case_id, public_files):
    releases = rows(public_files.get("change_order.csv", public_files["issue.csv"]))
    release = releases[0]
    assert release["case"] == case_id
    rev = release["revision"]
    family = release["family"]
    fn, _, metric_text, *_ = FAMILIES[family]
    scenario_rows = rows(public_files[release["schedule"]])
    keys = metric_text.split()
    sources = {"release": release["row_id"], "schedule": scenario_rows[0]["sheet_id"],
               "method": "CALC-"+family.upper(), "catalog": "LOT-"+case_id}
    selected = None
    metrics = dict.fromkeys(keys)
    eligible = []
    if any("PENDING" in s.values() for s in scenario_rows):
        decision = "request_input"
    else:
        scenarios = [{k:float(v) for k,v in s.items() if k not in ("sheet_id","scenario")} for s in scenario_rows]
        for option in rows(public_files["catalog.csv"]):
            physical = {k:float(v) for k,v in option.items() if k not in ("lot","option","price")}
            maxima = [max(values) for values in zip(*(fn(physical, s) for s in scenarios))]
            if max(maxima) <= 1 + 1e-12:
                eligible.append((float(option["price"]), option["option"], maxima))
        eligible.sort()
        decision = "no_feasible_option"
        if eligible:
            _, selected, values = eligible[0]
            metrics = dict(zip(keys, values))
            decision = "select_option"
    withdrawn = False
    if rev == "R2":
        prior = evaluate_case(case_id, {k:v for k,v in public_files.items() if k != "change_order.csv"})
        withdrawn = prior["option"] is not None and prior["option"] != selected
    return dict(revision=rev, decision=decision, option=selected, metrics=metrics, sources=sources,
                eligible_options=sorted(item[1] for item in eligible), expected_withdrawn=withdrawn)


def build_cases():
    cases = []
    for i,(family, spec) in enumerate(FAMILIES.items()):
        _,title,metrics, inputs, parts, baseline, updated, choices, method, checks = spec
        for j in range(2):
            cid = f"{family}-{j+1:02}"
            rng = random.Random(6088+i*53+j)
            ids = rng.sample(range(110,990),len(choices))
            prices = [19,23,26,31,37,22,24,20]
            if j:
                prices = [21,20,23,25,29,19,22,20]
            catalog = [(f"LOT-{cid}",f"K-{n}",price,*values) for n,price,values in zip(ids,prices,choices)]
            rng.shuffle(catalog)
            revision = [list(s) for s in updated]
            if j and family == "drainage":
                revision[0][0] = 200
            if j and family == "thermal":
                revision[1][4] = "PENDING"
            if j and family == "fixture":
                revision[1][2] = 260
            if j and family == "electric":
                revision[1][1] = 7.4
            fieldnames = "sheet_id scenario "+inputs
            def schedule(rev, data):
                return table(fieldnames, [(f"ENV-{cid}-{rev}",f"mode-{n}",*s) for n,s in enumerate(data,1)])
            meta = "row_id case revision family schedule"
            files = {"brief.txt": f"""{title}. Project {cid}. Release a single purchased option for all operating modes. issue.csv authorizes the original schedule. A signed change_order.csv supersedes that issue and replaces the entire schedule identified there. The catalog and calculation sheet stay effective.
Enumerate catalog options. Compute each ratio separately for every mode and report its largest value for the selected option (all ratios dimensionless). Every maximum must be <=1 inclusive before rounding. Rank eligible options by lowest price in credits then alphabetically by option code. Report decision select_option and the winner. With none use no_feasible_option. If any required schedule input is PENDING, suspend approval with request_input, an empty eligible list, and no numerical claims. For either non-selection return null option and null for each metric. Metrics (exact keys): {metrics}. Provide all eligible option codes in alphabetical order. Withdraw an earlier approved selection when it can no longer be released as the winner.
Required sources: release=effective authorizing row_id; schedule=effective sheet_id; method=calculation sheet row ID; catalog=catalog lot ID. Copy IDs verbatim.""",
                     "issue.csv": table(meta,[(f"ISS-{cid}",cid,"R1",family,"original_modes.csv")]),
                     "original_modes.csv": schedule("A",baseline),
                     "calculation.txt": f"Row ID CALC-{family.upper()}\n{method}",
                     "catalog.csv": table("lot option price "+parts,catalog)}
            change = {"change_order.csv": table(meta,[(f"CO-{cid}",cid,"R2",family,"replacement_modes.csv")]),
                      "replacement_modes.csv": schedule("B",revision)}
            initial, revised = evaluate_case(cid,files), evaluate_case(cid,files|change)
            nodes = [dict(id="schedule",x=.19,y=.5,label="Operating modes\nRevised schedule",changed=True)]
            nodes += [dict(id=f"c{n}",x=.52,y=y,label=label) for n,(label,y) in enumerate(zip(checks,(.78,.50,.22)))]
            nodes.append(dict(id="result",x=.84,y=.50,label="Eligible options\nRank by price"))
            edges = [{"from":a,"to":b} for n in range(3) for a,b in (("schedule",f"c{n}"),(f"c{n}","result"))]
            design = dict(title=title,subtitle=f"Project {cid} | design review",nodes=nodes,edges=edges,
                          revision=dict(before=f"Original approval: {initial['option']}.",
                                        after="Replace the full operating schedule; check both modes.",
                                        decision=f"Revised disposition: {revised['option'] or revised['decision'].replace('_',' ')}."))
            cases.append(dict(id=cid,family=family,initial_files=files,revision_files=change,initial=initial,revised=revised,design=design))
    return cases
