"""Exact paired-route search for three original classroom network exhibits."""
import csv
import io
import json
from collections import defaultdict
from itertools import pairwise
from math import dist


def _table(columns, records):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(columns)
    writer.writerows(records)
    return out.getvalue()


def _rows(files, name):
    return list(csv.DictReader(io.StringIO(files[name])))


def _touch(a, b, rect):
    return (max(a[0], b[0]) >= rect["xmin"] and min(a[0], b[0]) <= rect["xmax"]
            and max(a[1], b[1]) >= rect["ymin"] and min(a[1], b[1]) <= rect["ymax"])


def _routes(nodes, adjacency, job, settings):
    routes = []
    def walk(path, edges, heading, length, turns, effort, charge):
        tail = path[-1]
        if tail == job["end"]:
            routes.append((path, frozenset(edges), length, turns, effort, charge))
            return
        if len(edges) >= settings["max_edges"]:
            return
        for dest, key, edge in adjacency[tail]:
            if dest in path or edge["capacity"] < job["load"]:
                continue
            p, q = nodes[tail], nodes[dest]
            axis = int(p[0] == q[0])
            turn = int(heading is not None and axis != heading)
            segment = int(dist(p, q))
            extra = job["load"] * (segment * edge["drag"] + settings["turn_effort"]*turn)
            if effort + extra <= job["max_effort"]:
                walk(path+[dest],edges+[key],axis,length+segment,turns+turn,
                     effort+extra,charge+segment*job["rate"]+turn*job["bend_fee"])
    walk([job["start"]], [], None, 0, 0, 0, 0)
    return routes


def _solve(files, audit=False):
    release = json.loads(files["release.json"])
    src = release["sources"]
    settings = json.loads(files[src["method"]])
    nodes, boxes = {}, []
    for row in _rows(files, src["plan"]):
        if row["kind"] == "node":
            nodes[row["tag"]] = [int(row["x"]),int(row["y"])]
        else:
            boxes.append({"tag":row["tag"], **{k:float(row[k]) for k in
                         ("xmin","ymin","xmax","ymax")}})
    adjacency = defaultdict(list)
    edges = {}
    for row in _rows(files, src["catalog"]):
        a, b = row["a"], row["b"]
        if any(_touch(nodes[a],nodes[b],r) for r in boxes):
            continue
        edge = {k:int(row[k]) for k in ("capacity","drag","installation")}
        edges[row["id"]] = edge
        adjacency[a].append((b,row["id"],edge))
        if row["direction"] == "both":
            adjacency[b].append((a,row["id"],edge))
    jobs = settings["runs"]
    candidates = [_routes(nodes,adjacency,j,settings) for j in jobs]
    total_load = sum(j["load"] for j in jobs)
    forbidden = {k for k,v in edges.items() if v["capacity"] < total_load}
    winner = None
    winning_cost = float("inf")
    tied = feasible = 0
    for a in candidates[0]:
        for b in candidates[1]:
            if a[1] & b[1] & forbidden:
                continue
            shared = a[1] & b[1]
            cost = a[5]+b[5]+sum(edges[k]["installation"] for k in a[1]|b[1])
            feasible += 1
            if cost > winning_cost:
                continue
            option = "-".join(a[0])+"/"+"-".join(b[0])
            if cost < winning_cost:
                tied = 0
                winner = None
            tied += 1
            winning_cost = cost
            if winner is None or option < winner[0]:
                winner = (option,a,b,len(shared))
    if audit:
        return [len(c) for c in candidates], feasible, tied
    option,a,b,shared_count = winner
    return dict(revision=release["revision"], decision="select_option",option=option,
                sources={"release":release["release"], **src},
                metrics=dict(total_length=a[2]+b[2],total_bends=a[3]+b[3],
                             first_effort=a[4],second_effort=b[4],
                             shared_edges=shared_count,installed_cost=winning_cost),
                routes=[{"tag":job["tag"],"points":[nodes[k] for k in result[0]]}
                        for job,result in zip(jobs,[a,b])],keepouts=boxes)


def evaluate_network(case_id, public_files):
    return _solve(public_files)


def _build(i, spec):
    family,title,tags,unit,description = spec
    ident = f"cad-net-{i+1:02d}"
    def coord(col,row):
        u = [2,5,9,14,18][col]
        v = [2,6,9,14][row]
        return [(u,v),(v,20-u),(20-u,16-v)][i]
    def label(col,row):
        return "ABCDE"[col]+str(row)
    def edge(c,r,cc,rr,direction):
        n=len(stock)+1
        # Fixed public integer fees make the cost comparison exactly reproducible.
        stock.append([f"E{n:02d}",label(c,r),label(cc,rr),direction,
                      4 if (n*7+i*3)%9<5 else 6,
                      1+(n*5+i*3)%4, 7+(n*n*19+n*13+i*n*11)%103])
    stock=[]
    for col in range(5):
        for row in range(4):
            if col<4:
                edge(col,row,col+1,row,"forward")
            if row<3:
                edge(col,row,col,row+1,"both")
    catalog=_table(["id","a","b","direction","capacity","drag","installation"],stock)
    brief=f"""{title}. {description} All loads and effort units are fictional classes for this tabletop exercise.
Use release.json as the authority for the current plan, worksheet and catalog filenames. Cite its release ID and these filenames in the memo. Design two runs on the 20-node panel. Neither route is supplied. Start at each run's named start, visit its named end last, never repeat a node, and use at most max_edges per run. On a forward edge travel only a to b; on a both edge either direction is permitted. Direction labels refer to these IDs even when the plan is rotated. Only listed edges connect nodes. A node may serve both runs. A closed keepout bars every edge whose centerline touches or enters it.
The combined load on each physical edge, including users traveling opposite directions, cannot exceed its capacity. Each run must also meet its own max_effort. For each edge compute length from endpoint coordinates in {unit}. Each horizontal-to-vertical or vertical-to-horizontal direction change counts as one bend, including turns at shared nodes. A straight continuation counts zero. Each run's effort = load * (sum of length * edge drag + turn_effort * its bends). Costs are in demonstration credits. Each run pays rate * its length + bend_fee * its bends. Add installation once for each distinct used edge, including each shared edge only once. Minimize this combined installed cost. If costs tie, choose the alphabetically first complete option string.
Use the worksheet runs array order for both drawing and option. Format option as the hyphen-joined node IDs of the first route, then /, then the hyphen-joined IDs of the second. Draw both tagged polylines through all visited node coordinates, in travel order, including intermediate collinear nodes. Draw every issued keepout rectangle. Coordinates increase right and up. Report combined length and bends, individual efforts in worksheet order, count of distinct shared edges, and combined installed cost. Explain the capacity, routing and cost reasons behind your choice in the handoff memo.
Metrics (exact keys): total_length total_bends first_effort second_effort shared_edges installed_cost.
"""
    def issue(revised):
        rev = "R2" if revised else "R1"
        src = dict(plan=f"panel-{rev}.csv",method=f"rules-{rev}.json",catalog="edges.csv")
        rows = [["node",label(c,r),*coord(c,r),"","","",""] for c in range(5) for r in range(4)]
        c,r = ((2,(1+i)%4) if revised else (1,(3+i)%4))
        p,q = coord(c,r),coord(c+1,r)
        x,y = (p[0]+q[0])/2,(p[1]+q[1])/2
        rows.append(["keepout","fixture-footprint","","",x-.25,y-.25,x+.25,y+.25])
        origin = [(0,2),(3,1),(1,3)][i]
        targets = [(2,0),(1,3),(3,1)][i]
        jobs = [dict(tag=tag,start=label(0,origin[j]),
                     end=label(4,(targets[j]+int(revised and j==1))%4),
                     load=[2,3][j],max_effort=([260,355] if revised else [290,400])[j],
                     rate=[2,3][j],bend_fee=[7,5][j]) for j,tag in enumerate(tags)]
        return {"release.json":json.dumps(dict(release=f"{ident}-{rev}",revision=rev,
                sources=src,signed_by="Exhibit coordinator",instruction=(
                "Use the relocated second terminal, moved fixture and revised effort limits."
                if revised else "Issue for tabletop layout.")),indent=2),
                src["plan"]:_table(["kind","tag","x","y","xmin","ymin","xmax","ymax"],rows),
                src["method"]:json.dumps(dict(runs=jobs,turn_effort=3,max_edges=9),indent=2)}
    initial_files={"brief.txt":brief,"edges.csv":catalog,**issue(False)}
    revision_files=issue(True)
    return dict(id=ident,family=family,title=title,plan_unit=unit,bounds=[0,0,21,21],
                initial_files=initial_files,revision_files=revision_files,
                initial=_solve(initial_files),revised=_solve({**initial_files,**revision_files}))


def build_network_cases():
    return [_build(i,spec) for i,spec in enumerate([
        ("water_loop","Twin dye-tracer panel",["amber","teal"],"cm",
         "Two colored tabletop circulation tubes use a shared rack of clips."),
        ("gravity_channel","Two-stream landscape board",["ridge","plain"],"dm",
         "Two model streams use assigned grooves in a movable landscape exhibit."),
        ("sensor_duct","Dual probe display",["probe-red","probe-blue"],"cm",
         "Two classroom indicator leads follow a panel of marked raceway segments."),
    ])]
