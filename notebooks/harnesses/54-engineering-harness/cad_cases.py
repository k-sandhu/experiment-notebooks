"""Original tabletop routing exercises. All dimensions and rules are fictional."""
import csv
import io
import json
from math import hypot


def _csv(header, rows):
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return output.getvalue()


def _rows(public, path):
    return list(csv.DictReader(io.StringIO(public[path])))


def _blocked(points, box):
    for (x, y), (u, v) in zip(points, points[1:]):
        if (max(x, u) >= box["xmin"] and min(x, u) <= box["xmax"]
                and max(y, v) >= box["ymin"] and min(y, v) <= box["ymax"]):
            return True
    return False


def evaluate_cad(case_id, public_files):
    """Read current release, then exhaustively test the issued orthogonal paths."""
    release = json.loads(public_files["release.json"])
    sources = {"release": release["release"], **release["sources"]}
    plan = _rows(public_files, sources["plan"])
    method = json.loads(public_files[sources["method"]])
    boxes = [{"tag": r["tag"], **{k: float(r[k]) for k in
              ("xmin", "ymin", "xmax", "ymax")}} for r in plan if r["kind"] == "keepout"]
    options = []
    for stock in _rows(public_files, sources["catalog"]):
        option = stock["option"]
        records = [r for r in plan if r["kind"] == "vertex" and r["option"] == option]
        routes, loads, lengths, bends = [], [], [], []
        for tag, duty in method["duties"].items():
            vertices = sorted((r for r in records if r["tag"] == tag), key=lambda r: int(r["seq"]))
            points = [[float(r["x"]), float(r["y"])] for r in vertices]
            length = sum(hypot(u-x, v-y) for (x,y), (u,v) in zip(points, points[1:]))
            turn_count = len(points)-2
            loads.append((length + turn_count*method["bend_allowance"])*duty / float(stock["capacity"]))
            routes.append({"tag": tag, "points": points})
            lengths.append(length)
            bends.append(turn_count)
        if max(loads) > method["limit"] or any(
                _blocked(route["points"], box) for route in routes for box in boxes):
            continue
        cost = sum(lengths)*float(stock["per_unit"]) + sum(bends)*float(stock["per_turn"]) + float(stock["fixed"])
        metrics = {"total_length": sum(lengths), "total_bends": sum(bends),
                   method["index_name"]: max(loads), "installed_cost": cost}
        options.append((cost, option, metrics, routes))
    _, option, metrics, routes = min(options, key=lambda r: (r[0], r[1]))
    return dict(revision=release["revision"], decision="select_option", option=option,
                metrics=metrics, sources=sources, routes=routes, keepouts=boxes)


_PROJECTS = [
    ("cad-01","water_loop","Twin tray cooling demonstrator","tray","loss_index"),
    ("cad-02","water_loop","Gallery dye-loop layout","coil","loss_index"),
    ("cad-03","gravity_channel","Sand-table runoff exhibit","flume","fall_index"),
    ("cad-04","gravity_channel","Contour-table drainage display","rill","fall_index"),
    ("cad-05","sensor_duct","Optics bench sensor raceways","lead","pull_index"),
    ("cad-06","sensor_duct","Teaching gantry signal harness","loom","pull_index"),
]


def _make(i, spec):
    ident, family, title, prefix, index = spec
    tags = [prefix+"-west", prefix+"-east"]
    span = 15+i
    scale = 1+i%2
    def xy(x,y):
        if i%3 == 1:
            return (2+y*scale, 1+(span-x)*scale)
        if i%3 == 2:
            return (1+(span-x)*scale, 2+y*scale)
        return (1+x*scale, 2+y*scale)

    codes = ["K"+str(11+i), "L"+str(20+i), "P"+str(32+i), "V"+str(44+i)]
    codes = codes[i % 4:] + codes[:i % 4]
    # Each row specifies the two elbow stations, upper detour height, capacity,
    # straight-stock price, bend price and one-time assembly fee.
    designs = [
        (3, 10, 0, 90, 2.0, 1.0, 7),
        (6, 7, 0, 38, 2.4, 1.5, 8),
        (9, 5, 0, 76, 2.8, 2.0, 9),
        (12, 3, 0, 90, 3.2, 2.5, 10),
        (9, 4, 2, 14, 1.2, 1.0, 4),
        (3, 5, 3, 82, 2.1, 1.1, 5),
        (4, 6, 2, 16, 1.7, 1.5, 7),
        (7, 8, 1, 37, 2.4, 1.0, 9),
        (8, 4, 3, 85, 2.8, 2.3, 6),
        (10, 5, 2, 72, 3.1, 0.9, 12),
        (9, 8, 1, 30, 1.5, 0.8, 8),
        (5, 7, 3, 92, 2.4, 4.2, 20),
    ]
    codes += [f"{letter}{55+i+j}" for j, letter in enumerate("BUWFNRHT")]
    source_catalog = "assemblies.csv"
    catalog = _csv(["option","capacity","per_unit","per_turn","fixed"],
                   sorted([[code, cap*scale, rate, turn, fixed]
                           for code, (_, _, _, cap, rate, turn, fixed)
                           in zip(codes, designs)]))
    units = ["cm","cm","dm","dm","cm","cm"][i]
    story = {
        "water_loop":"Two separate flexible tubes feed teaching trays. The trainer uses a normalized loss index to compare its tray feeds.",
        "gravity_channel":"Two separate model flumes drain a landscape table. The exhibit assigns each a normalized fall demand for the available channel stock.",
        "sensor_duct":"Two separate signal bundles connect teaching fixtures. The workshop assigns a pull index to each bundle and raceway assembly."
    }[family]
    brief = f"""{title}. {story} This tabletop exercise uses fictional design indices.
Read release.json for the active revision and the issued plan, method and assembly catalog. Older files may remain in the packet. For memo source IDs report release.release plus its three exact source filenames.
Choose one complete assembly; both prescribed runs must use its listed vertices. Do not mix routes, reroute individual vertices, or combine stock. Draw both centerlines using the listed tags, in ascending seq from inlet to outlet; each run has its own material. Draw every active keepout with its exact tag and bounds. Coordinates are Cartesian, +x right and +y up; each plan unit is one {units}. Rectangles are closed: touching or crossing a boundary disqualifies the assembly. The predefined runs are orthogonal and every interior vertex is a 90-degree bend.
For each run sum segment lengths in plan units. Compute its index as (length + bends * bend_allowance) * duty / capacity, with that tag's duty. The higher of the two indices must be at most limit. Add both lengths and both bend counts, then compute cost in exhibit credits as total_length * per_unit + total_bends * per_turn + fixed (one fixed fee per assembly). Among assemblies passing both checks choose lowest unrounded cost, breaking exact ties by option code alphabetically. Report the selected assembly's maximum run index. Explain the choice and change in the handoff memo.
Metrics (exact keys): total_length total_bends {index} installed_cost.
"""
    def issue(revised):
        rev = "R2" if revised else "R1"
        planfile = f"layout-{rev}.csv"
        methodfile = f"worksheet-{rev}.json"
        src = dict(plan=planfile,method=methodfile,catalog=source_catalog)
        release = dict(revision=rev, release=f"{ident}-{rev}",sources=src,
                       note=("Move the second outlet and reserve the new fixture footprint. Apply the tighter index ceiling."
                             if revised else "Use the issued fixture footprint and original outlet pair."))
        rows = []
        for code, (k, h, rise, *_stock) in sorted(zip(codes, designs)):
            end_y = 7-int(revised)
            first = [(1,2),(k,2),(k,4),(span,4)]
            second = [(1,10),(h,10),(h,end_y),(span-2,end_y)]
            if rise:
                second = [(1,10),(h,10),(h,10+rise),(h+2,10+rise),
                          (h+2,end_y),(span-2,end_y)]
            if i//2 == 1:
                second += [(span-2,end_y-1)]
            if i//2 == 2:
                first += [(span,5),(span-1,5)]
            for tag, path in zip(tags,[first,second]):
                for n,p in enumerate(path,1):
                    rows.append(["vertex",code,tag,n,*xy(*p),"","","",""])
        center = 3 if revised else 9
        a,b = xy(center-.4,2.6), xy(center+.4,3.4)
        rows.append(["keepout","","fixture-pad","","","",min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1])])
        worksheet = dict(duties={tags[0]:1.0,tags[1]:1.45},bend_allowance=.6*scale,
                         limit=.58 if revised else 1.25,index_name=index)
        return {"release.json":json.dumps(release,indent=2),planfile:_csv(
            ["kind","option","tag","seq","x","y","xmin","ymin","xmax","ymax"], rows),
            methodfile:json.dumps(worksheet,indent=2)}
    initial_files = {"brief.txt":brief,source_catalog:catalog,**issue(False)}
    revision_files = issue(True)
    initial = evaluate_cad(ident, initial_files)
    revised = evaluate_cad(ident, {**initial_files,**revision_files})
    corners = [xy(x,y) for x in (0,span) for y in (0,13)]
    return dict(id=ident,family=family,title=title,plan_unit=units,initial_files=initial_files,
                revision_files=revision_files,initial=initial,revised=revised,
                bounds=[0,0, max(p[0] for p in corners)+2,
                        max(p[1] for p in corners)+2])


def build_cad_cases():
    return [_make(i, spec) for i,spec in enumerate(_PROJECTS)]
