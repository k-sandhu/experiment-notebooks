"""Replay submitted routes to distinguish feasibility errors from cost or reporting errors."""
import csv
import io
import json
from collections import Counter
from itertools import pairwise
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from cad import read_cad_bundle

def inspect_option(case, option):
    if not option:
        return {"feasible": False, "violations": ["missing option"]}
    docs = case["initial_files"] | case["revision_files"]
    src = case["revised"]["sources"]
    constraints = json.loads(docs[src["method"]])
    budget = json.loads(docs[src["release"]])["budget"]
    rows = list(csv.DictReader(io.StringIO(docs[src["plan"]])))
    points = {r["tag"]: (int(r["x"]), int(r["y"])) for r in rows if r["kind"] == "node"}
    keepouts = [tuple(float(r[k]) for k in ("xmin","ymin","xmax","ymax"))
                for r in rows if r["kind"] != "node"]
    edges = {r["id"]: r for r in csv.DictReader(io.StringIO(docs[src["catalog"]]))}
    lookup = {(r["a"], r["b"]): eid for eid, r in edges.items()}
    lookup.update({(r["b"], r["a"]): eid for eid, r in edges.items() if r["direction"] == "both"})
    upgrade, separator, listing = option.partition(":")
    paths = [part.split("-") for part in listing.split("/")]
    jobs = constraints["jobs"]
    if not separator or len(paths) != len(jobs) or (upgrade != "NONE" and upgrade not in edges):
        return {"feasible": False, "violations": ["option does not name three routes and a known upgrade"]}
    violations = []
    demand = {mode: Counter() for mode in ("public", "service")}
    active_edges = set()
    price = 0
    for job, path in zip(jobs, paths):
        tag = job["tag"]
        if len(path) != len(set(path)) or len(path)-1 > constraints["max_edges"]:
            violations.append(f"{tag} is not a bounded simple path")
        if (path[0], path[-1]) != (job["start"], job["target"]):
            violations.append(f"{tag} has the wrong endpoints")
        if not all(pair in lookup for pair in pairwise(path)):
            return {"feasible": False, "violations": violations + [f"{tag} uses an unavailable segment"]}
        axes, lengths, drags = [], [], []
        for a, b in pairwise(path):
            eid = lookup[a, b]
            u, v = points[a], points[b]
            if any(max(u[0], v[0]) >= x0 and min(u[0], v[0]) <= x1 and
                   max(u[1], v[1]) >= y0 and min(u[1], v[1]) <= y1
                   for x0, y0, x1, y1 in keepouts):
                violations.append(f"{tag} touches a keepout")
            axes.append("y" if u[0] == v[0] else "x")
            lengths.append(abs(u[0]-v[0]) + abs(u[1]-v[1]))
            drags.append(int(edges[eid]["drag"]))
            active_edges.add(eid)
            for mode in demand:
                demand[mode][eid] += job["load"][mode]
        bends = sum(a != b for a, b in pairwise(axes))
        effort = sum(length * drag for length, drag in zip(lengths, drags)) + constraints["turn_penalty"] * bends
        for mode in demand:
            if effort * job["load"][mode] > job["effort_limit"][mode]:
                violations.append(f"{tag} exceeds {mode} effort")
        price += sum(lengths) * job["rate"] + bends * job["bend_fee"]
    if upgrade != "NONE":
        if upgrade not in active_edges or int(edges[upgrade]["upgrade_gain"]) <= 0:
            violations.append("retrofit does not apply to an active eligible edge")
        price += int(edges[upgrade]["upgrade_fee"])
    price += sum(int(edges[eid]["install_fee"]) for eid in active_edges)
    for mode, counts in demand.items():
        for eid, load in counts.items():
            capacity = int(edges[eid]["capacity"])
            if upgrade == eid:
                capacity += int(edges[eid]["upgrade_gain"])
            if load > capacity:
                violations.append(f"{eid} overloads in {mode} mode")
    if price > budget:
        violations.append("installed cost exceeds budget")
    return {"cost": price, "feasible": not violations, "violations": sorted(set(violations))}

def render_selected(case, results, destination):
    records = {(row["model_label"], row["arm"]): row for row in results if row["id"] == case["id"]}
    choices = [
        ("Original issue", f"data/coupled_cad_runs/{case['id']}/issued"),
        ("Luna · direct", records["luna","direct"]["artifact_dir"]),
        ("Luna · scope-bound", records["luna","scope_bound"]["artifact_dir"]),
    ]
    figures = [read_cad_bundle(Path(folder), case["plan_unit"]) if folder else None
               for _, folder in choices]
    with plt.rc_context({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False}):
        fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.8), layout="constrained")
        fig.suptitle(case["title"], fontsize=14, weight="bold")
        shades = ["#165c75", "#167367", "#825497"]
        lines = ["-", "--", ":"]
        for completed, (label, _), ax in zip(figures, choices, axes):
            if completed is None:
                cost = "No readable package"
            else:
                drawing = completed["drawing"]
                for area in drawing["keepouts"]:
                    ax.add_patch(Rectangle((area["xmin"], area["ymin"]), area["xmax"]-area["xmin"],
                                           area["ymax"]-area["ymin"], facecolor="#fbddd0", edgecolor="#9e4727"))
                for index, route in enumerate(drawing["routes"]):
                    x, y = zip(*route["points"])
                    ax.plot(x, y, color=shades[index % 3], linestyle=lines[index % 3], linewidth=2.6,
                            marker="o", markersize=3, label=route["tag"])
                metrics = completed["calculation"]["metrics"]
                cost = f"Reported cost {metrics['installed_cost']:g}"
            ax.set(title=f"{label}\n{cost}", xlabel="x (m)", aspect="equal",
                   xlim=(0, case["bounds"][2]), ylim=(0, case["bounds"][3]))
            ax.grid(alpha=.25)
        axes[0].set_ylabel("y (m)")
        legend, labels = axes[0].get_legend_handles_labels()
        fig.legend(legend, labels, ncols=3, loc="outside lower center")
        destination = Path(destination)
        destination.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(destination, dpi=160)
        plt.close(fig)
    return destination
