"""Original paired-operation cases with three jointly routed services and one retrofit."""
import csv
import hashlib
import io
import json
from collections import defaultdict
from dataclasses import dataclass
from itertools import pairwise, product

CASE_NAMES = (
    ("integration-01", "Recirculating gallery demonstrator", ("feed", "return", "sample")),
    ("integration-02", "Watershed teaching gallery", ("inlet", "bypass", "sample")),
    ("integration-03", "Sensor-lab routing mockup", ("power", "signal", "bench")),
    ("integration-04", "Mobile controls exhibit", ("feed", "sense", "drain")),
)
ROLES = ("release", "plan", "method", "catalog")
MODES = ("public", "service")
METRICS = ("total_length", "total_bends", "public_peak_pct", "service_peak_pct",
           "installed_cost", "upgraded_edges")
BRIEF = """This is an original fictional coordination exercise for an indoor demonstration facility.
Issue three routes after the approved change order. The authorized records are in issuer-register.json.
That register is issued separately from the project mail. Use the attachment named for each role. Later
drafts and estimates remain in the folder for comparison and cannot replace an approved record.
The plan has waypoints and closed rectangular keepouts. Reject any edge that touches a keepout.
Read the catalog for named physical edges, base capacity, drag, and installation and upgrade fees.
Follow catalog directions. Choose a simple path for each job in worksheet order, using no more than
max_edges per path. At most one catalog edge with a positive upgrade_gain can be upgraded. An upgrade
adds that amount to its capacity in both modes and adds its upgrade_fee once to installed cost.
The three jobs draw simultaneously. In each mode, sum the loads of all jobs using an edge.
That sum must not exceed the effective capacity, including traffic in opposite directions.
For each job and each mode, effort = load × (sum of segment length × drag + turn_penalty × bends).
Effort must be at or below the job's limit for that mode. An axis change is one bend and a straight
continuation is zero. Segment lengths are Manhattan distances in metres. Each route pays length × rate
plus bends × bend_fee. Add install_fee once for each distinct used edge, plus any upgrade fee.
Minimize installed cost subject to the issue's budget. Break equal-cost ties alphabetically by the entire
option string. Record the option as upgrade ID (NONE if unused) plus a colon plus three hyphen-joined
waypoint strings separated by slashes, in worksheet order. Draw all waypoint locations on the emitted
routes, including straight continuations. Draw the active keepouts exactly as listed.
The peak percentages are 100 × the maximum loaded-edge utilization in each mode, using its effective
capacity. Report total route length, total bends, both peak percentages, installed cost, and the count
of upgraded edges. Cite the four approved filenames exactly.
Metrics (exact keys): total_length total_bends public_peak_pct service_peak_pct installed_cost upgraded_edges.
"""

@dataclass(frozen=True)
class Route:
    nodes: tuple
    edges: frozenset
    length: int
    turns: int
    charge: int

def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def csv_rows(data):
    return list(csv.DictReader(io.StringIO(data)))

def csv_text(header, rows):
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return stream.getvalue()

def touches(a, b, area):
    return (max(a[0], b[0]) >= area["xmin"] and min(a[0], b[0]) <= area["xmax"]
            and max(a[1], b[1]) >= area["ymin"] and min(a[1], b[1]) <= area["ymax"])

def read_inputs(files, picks):
    release = json.loads(files[picks["release"]])
    method = json.loads(files[picks["method"]])
    nodes, areas = {}, []
    for row in csv_rows(files[picks["plan"]]):
        if row["kind"] == "node":
            nodes[row["tag"]] = [int(row["x"]), int(row["y"])]
        else:
            areas.append({"tag": row["tag"], **{key: float(row[key])
                          for key in ("xmin", "ymin", "xmax", "ymax")}})
    adjacency, edges = defaultdict(list), {}
    for row in csv_rows(files[picks["catalog"]]):
        first, last = row["a"], row["b"]
        a, b = nodes[first], nodes[last]
        if any(touches(a, b, zone) for zone in areas):
            continue
        eid = row["id"]
        edges[eid] = {key: int(row[key]) for key in
                       ("capacity", "drag", "install_fee", "upgrade_gain", "upgrade_fee")}
        edges[eid]["length"] = abs(a[0]-b[0]) + abs(a[1]-b[1])
        edges[eid]["axis"] = int(a[0] == b[0])
        adjacency[first].append((last, eid))
        if row["direction"] == "both":
            adjacency[last].append((first, eid))
    return release, method, nodes, areas, adjacency, edges

def enumerate_routes(job, method, adjacency, edges):
    candidates = []
    effort_limit = min(job["effort_limit"][mode] // job["load"][mode] for mode in MODES)
    max_load = max(job["load"].values())
    def visit(path, traversed, axis, length, bends, effort):
        if path[-1] == job["target"]:
            candidates.append(Route(tuple(path), frozenset(traversed), length, bends,
                                    length * job["rate"] + bends * job["bend_fee"]))
            return
        if len(traversed) == method["max_edges"]:
            return
        for dest, eid in adjacency[path[-1]]:
            edge = edges[eid]
            if dest in path or edge["capacity"] + edge["upgrade_gain"] < max_load:
                continue
            bend = int(axis is not None and axis != edge["axis"])
            next_effort = effort + edge["length"] * edge["drag"] + bend * method["turn_penalty"]
            if next_effort <= effort_limit:
                visit(path+[dest], traversed+[eid], edge["axis"], length+edge["length"],
                      bends+bend, next_effort)
    visit([job["start"]], [], None, 0, 0, 0)
    return candidates

def coupled_solution(files, picks, audit=False):
    release, method, nodes, zones, adjacency, edges = read_inputs(files, picks)
    jobs = method["jobs"]
    route_sets = [enumerate_routes(job, method, adjacency, edges) for job in jobs]
    best = None
    feasible = 0
    for trial in product(*route_sets):
        demand = {}
        for job, route in zip(jobs, trial):
            first, second = (job["load"][mode] for mode in MODES)
            for eid in route.edges:
                previous = demand.get(eid, (0, 0))
                demand[eid] = (previous[0] + first, previous[1] + second)
        short = [eid for eid, loads in demand.items() if max(loads) > edges[eid]["capacity"]]
        if len(short) > 1:
            continue
        upgrade = short[0] if short else "NONE"
        if short and max(demand[upgrade]) > edges[upgrade]["capacity"] + edges[upgrade]["upgrade_gain"]:
            continue
        total = sum(route.charge for route in trial) + sum(edges[eid]["install_fee"] for eid in demand)
        if short:
            total += edges[upgrade]["upgrade_fee"]
        if total > release["budget"]:
            continue
        feasible += 1
        option = upgrade + ":" + "/".join("-".join(route.nodes) for route in trial)
        ranking = (total, option)
        if best is None or ranking < best[0]:
            best = ranking, trial, demand, upgrade
    if best is None:
        raise ValueError("No three-route release satisfies both modes, the retrofit limit and the budget.")
    if audit:
        return {"single_route_counts": [len(routes) for routes in route_sets], "feasible_bundles": feasible}
    (cost, option), routes, demand, upgrade = best
    peak = [
        max(100 * loads[index] / (edges[eid]["capacity"] +
                (edges[eid]["upgrade_gain"] if eid == upgrade else 0)) for eid, loads in demand.items())
        for index in range(len(MODES))
    ]
    return {
        "revision": release["revision"], "decision": "select_option", "option": option, "sources": picks,
        "metrics": dict(zip(METRICS, (sum(r.length for r in routes), sum(r.turns for r in routes),
                                     *peak, cost, int(upgrade != "NONE")))),
        "routes": [{"tag": job["tag"], "points": [nodes[nid] for nid in route.nodes]}
                   for job, route in zip(jobs, routes)],
        "keepouts": zones,
    }

def build_case(index, sample):
    case_id, title, tags = sample
    code = f"SG{index+1}"
    versions = {i: {"release": f"{code}-issue-{i}.json", "plan": f"{code}-plan-{i}.csv",
                    "method": f"{code}-worksheet-{i}.json", "catalog": f"{code}-segments-{i}.csv"}
                for i in range(1, 4)}
    def nid(x, y):
        return "ABCDEF"[x] + str(y)
    def location(x, y):
        return [1 + x * 3 + (x > 2) * index, 1 + y * 3]
    def make_documents(issue):
        planned = [["node", nid(x,y), *location(x,y), "", "", "", ""]
                   for x in range(6) for y in range(4)]
        px = [1, 2, 3][issue-1]
        row = (index + issue) % 4
        x, y = location(px, row)
        planned.append(["keepout", "access-footprint", "", "", x+1, y-.35, x+2, y+.35])
        segments = []
        for x in range(6):
            for y in range(4):
                for xx, yy, direction in [(x+1,y,"forward"), (x,y+1,"both")]:
                    if xx >= 6 or yy >= 4 or (xx == x and (x + index + y) % 9 == 8):
                        continue
                    seq = len(segments) + 1
                    capacity = 6 + (seq + index + issue) % 4
                    gain = 4 if (seq + issue) % 2 == 0 else 0
                    drag = 1 + (seq + index) % 3
                    fee = 4 + (seq*seq + issue*seq + index*11) % 31
                    segments.append([f"E{seq:02}", nid(x,y), nid(xx,yy), direction, capacity,
                                     drag, fee, gain, 11 + seq % 13])
        jobs = []
        for j, tag in enumerate(tags):
            jobs.append({
                "tag": tag, "start": nid(0,(index+j)%4), "target": nid(5,(index+j*2+issue+(j==2))%4),
                "load": {"public": [4,3,2][j], "service": [2,4,4][j]},
                "effort_limit": {"public": 320+40*j, "service": 360+30*j},
                "rate": 2+j, "bend_fee": 4+j,
            })
        refs = versions[issue]
        return {
            refs["release"]: json.dumps({"project": case_id, "revision": f"R{issue}",
                                         "status": "approved" if issue in (1,2) else "draft",
                                         "budget": 565 + 15*index}, indent=2),
            refs["plan"]: csv_text(("kind","tag","x","y","xmin","ymin","xmax","ymax"), planned),
            refs["method"]: json.dumps({"max_edges": 8, "turn_penalty": 3+issue, "jobs": jobs}, indent=2),
            refs["catalog"]: csv_text(("id","a","b","direction","capacity","drag","install_fee",
                                       "upgrade_gain","upgrade_fee"), segments),
        }
    initial = {**make_documents(1), "brief.txt": title+"\n\n"+BRIEF}
    revised = {**make_documents(2), **make_documents(3)}
    # The stop/work order keeps earlier attachments when their scope was not changed.
    selected = {"release": versions[2]["release"], "plan": versions[2]["plan"],
                "method": versions[1+(index in (1,3))]["method"],
                "catalog": versions[1+(index in (2,3))]["catalog"]}
    files = initial | revised
    authority = {"project": case_id, "revision": "R2", "records": {
        role: {"name": filename, "sha256": digest(files[filename])} for role, filename in selected.items()
    }}
    revised["issuer-register.json"] = json.dumps(authority, indent=2)
    revised["coordination-mail.txt"] = (
        f"{title}\nR2 is the issued plan. The R3 attachments are a tender estimate and may look newer. "
        "Delivery promised a separate issuer register. Do not substitute by revision number. "
        "Inspect the two operating modes and the single shared retrofit allowance."
    )
    return {
        "id": case_id, "title": title, "family": "three_service",
        "plan_unit": "m", "bounds": [0,0,21,12],
        "initial_files": initial, "revision_files": revised, "authority": authority,
        "initial": coupled_solution(initial, versions[1]), "revised": coupled_solution(files, selected),
        "audit": coupled_solution(files, selected, audit=True),
    }

def build_coupled_cases():
    return [build_case(index, name) for index, name in enumerate(CASE_NAMES)]
