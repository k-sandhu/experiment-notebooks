"""Plot the actual polylines recovered from the three saved DXF issues."""
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from cad import read_drawing
from harness import read_json

STAGE_LABELS = {"initial": "Original issue", "plain": "Plain review", "verified": "Verified review"}

def view_data(case, results):
    stages = {}
    all_points = []
    for arm in STAGE_LABELS:
        row = next(row for row in results if row["id"] == case["id"] and row["arm"] == arm)
        folder = row["artifact_dir"]
        drawing = read_drawing(Path(folder) / "drawing.dxf", case["plan_unit"]) if folder else None
        if drawing:
            drawing["routes"].sort(key=lambda route: route["tag"])
            all_points.extend(point for route in drawing["routes"] for point in route["points"])
            for zone in drawing["keepouts"]:
                all_points.extend(((zone["xmin"], zone["ymin"]), (zone["xmax"], zone["ymax"])))
        metrics = read_json(Path(folder) / "calculation.json")["metrics"] if folder else None
        stages[arm] = {"drawing": drawing, "metrics": metrics, "package": row["status"],
                       "geometry": drawing is not None and not any(
                           field.startswith("drawing.") for field in row["failed"])}
    xmin, ymin, xmax, ymax = case["bounds"]
    for x, y in all_points:
        xmin, ymin, xmax, ymax = min(x, xmin), min(y, ymin), max(x, xmax), max(y, ymax)
    return {"bounds": [xmin, ymin, xmax, ymax], "unit": case["plan_unit"], "stages": stages}

def select_view_cases(cases, results):
    selection = []
    for family in dict.fromkeys(case["family"] for case in cases):
        candidates = [case for case in cases if case["family"] == family]
        error_ids = {row["id"] for row in results if row["arm"] == "plain"
                     and any(field in ("drawing.routes", "drawing.keepouts") for field in row["failed"])}
        selection.append(next((case for case in candidates if case["id"] in error_ids), candidates[0]))
    return selection

def render_cad_views(case, results, destination):
    evidence = view_data(case, results)
    colors = ("#12667a", "#79529b")
    with plt.rc_context({"font.size": 9, "figure.facecolor": "white",
                         "axes.spines.top": False, "axes.spines.right": False}):
        figure, axes = plt.subplots(1, 3, figsize=(11.2, 4.1), layout="constrained")
        figure.suptitle(case["title"], weight="bold", fontsize=14)
        xmin, ymin, xmax, ymax = evidence["bounds"]
        for axis, (arm, title) in zip(axes, STAGE_LABELS.items()):
            status = evidence["stages"][arm]
            drawing = status["drawing"]
            if drawing:
                for zone in drawing["keepouts"]:
                    axis.add_patch(Rectangle((zone["xmin"], zone["ymin"]), zone["xmax"]-zone["xmin"],
                                             zone["ymax"]-zone["ymin"], facecolor="#f9dad1",
                                             edgecolor="#a64329", linewidth=1.2))
                for i, route in enumerate(drawing["routes"]):
                    x, y = zip(*route["points"])
                    axis.plot(x, y, color=colors[i % len(colors)], linewidth=2.1,
                              linestyle="-" if i % 2 == 0 else "--", marker="o", markersize=3.6, markevery=[0, len(route["points"])-1])
                metrics = status["metrics"]
                verdict = "Passed" if status["package"] == "correct" else "Package differs"
                suffix = f"{verdict} · {metrics['total_bends']:g} bends · {metrics['installed_cost']:g} cr"
            else:
                suffix = "No validated drawing"
            axis.set(xlim=(xmin, xmax), ylim=(ymin, ymax), aspect="equal",
                     title=f"{title}\n{suffix}", xlabel=f"x ({case['plan_unit']})")
            axis.grid(alpha=.25)
        axes[0].set_ylabel(f"y ({case['plan_unit']})")
        figure.text(.5, .024, "Lines are submitted routes. The shaded rectangle is the submitted keepout.",
                    ha="center", fontsize=9)
        figure.get_layout_engine().set(rect=(0, .08, 1, .91))
        destination = Path(destination)
        destination.parent.mkdir(parents=True, exist_ok=True)
        figure.savefig(destination, dpi=165)
        plt.close(figure)
    return destination


def render_cad_acceptance(results, destination):
    palette = {"correct": "#14685e", "wrong": "#b65a30", "unreadable": "#756084"}
    legend = {"correct": "Accepted", "wrong": "Readable wrong", "unreadable": "Unreadable"}
    with plt.rc_context({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False}):
        figure, axes = plt.subplots(1, 2, figsize=(9.7, 3.4), layout="constrained")
        for axis, group, title in zip(axes, ("cad", "cad_network"),
                                     ("Prescribed layouts", "Constructed network routes")):
            arm_counts = []
            for y, arm in enumerate(("plain", "verified")):
                counts = Counter(row["status"] for row in results[group] if row["arm"] == arm)
                arm_counts.append(sum(counts.values()))
                left = 0
                for verdict, color in palette.items():
                    count = counts[verdict]
                    if count:
                        axis.barh(y, count, left=left, height=.45, color=color)
                        axis.text(left + count/2, y, str(count), va="center", ha="center",
                                  color="white", weight="bold")
                    left += count
            axis.set(title=title, xlim=(0, max(arm_counts)), yticks=[0, 1],
                     yticklabels=["Plain review", "Verified review"], xlabel="Revised packages")
            axis.invert_yaxis()
        figure.legend([Rectangle((0, 0), 1, 1, color=c) for c in palette.values()],
                      list(legend.values()), ncols=3, loc="outside lower center")
        destination = Path(destination)
        destination.parent.mkdir(exist_ok=True, parents=True)
        figure.savefig(destination, dpi=150)
        plt.close(figure)
    return destination
