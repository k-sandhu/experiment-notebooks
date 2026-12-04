"""Draw the actual selected design and the two saved files' release state."""
import argparse
import csv
import io
import json
import math
from pathlib import Path
from textwrap import fill

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Polygon, Rectangle

INK = "#18354b"
BLUE = "#2e718c"
PALE = "#e6eff4"
TEAL = "#146654"
ORANGE = "#9b471f"
COLUMNS = {
    "fixture": ("seat_N", "bend_Nm", "EI_Nm2", "dead_N"),
    "drainage": ("tank_L", "out_Ls"),
    "electric": ("rated_A", "trunk_mohm", "spurA_mohm", "spurB_mohm", "heat_W"),
    "thermal": ("head_Pa", "fan_k", "kA", "kB"),
}
LABELS = {
    "seat_N": "Seat rating (N)", "bend_Nm": "Bend rating (N·m)", "EI_Nm2": "Stiffness (N·m²)",
    "dead_N": "Dead load (N)", "tank_L": "Tank (L)", "out_Ls": "Outlet (L/s)",
    "rated_A": "Current rating (A)", "trunk_mohm": "Trunk (mΩ)", "spurA_mohm": "Spur A (mΩ)",
    "spurB_mohm": "Spur B (mΩ)", "heat_W": "Heat rating (W)",
    "head_Pa": "Fan head (Pa)", "fan_k": "Fan loss coefficient", "kA": "Bay A coefficient",
    "kB": "Bay B coefficient",
}
DECISIONS = {"no_feasible_option": "No feasible option", "request_input": "Input required",
             "select_option": "Select option"}

def flow(ax, start, end):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=13,
                                 linewidth=1.6, color=BLUE, zorder=3))

def box(ax, x, y, width, height, label="", color=PALE):
    ax.add_patch(Rectangle((x, y), width, height, facecolor=color, edgecolor=INK, lw=1.6))
    if label:
        ax.text(x + width / 2, y + height / 2, label, ha="center", va="center", color=INK, fontsize=10)

def draw_system(ax, family, assembly=False, option=None):
    ax.set(xlim=(0, 10), ylim=(0, 6), xticks=[], yticks=[])
    ax.set_facecolor("#f4f8fa")
    for spine in ax.spines.values():
        spine.set_color("#b4c5d1")
    if family == "fixture" and assembly:
        parts = option.split("+") if option and option.count("+") == 2 else ("Base", "Joint", "Arm")
        box(ax, 1.05, .8, 2.35, .34, color="#c9dce6")
        box(ax, 1.72, 1.14, 1.02, 2.56, color="#d6e5ec")
        box(ax, 2.74, 3.08, 1.12, .72, color="#bdd9e7")
        box(ax, 3.86, 3.22, 4.48, .44, color="#d9edf4")
        for x in (3.0, 3.59):
            ax.add_patch(Circle((x, 3.45), .073, facecolor=INK))
        flow(ax, (7.78, 5.13), (7.78, 3.73))
        ax.text(7.78, 5.37, "Payload", color=INK, fontsize=10, ha="center")
        for x, y, part, role in ((1.32, 2.24, parts[0], "base"), (3.31, 2.79, parts[1], "joint"),
                                 (6.16, 2.89, parts[2], "reach")):
            ax.text(x, y, f"{part} {role}", ha="center", va="center", fontsize=9, color=INK)
        ax.text(6.7, .92, "Fixed base · single free end", ha="center", fontsize=10, color=INK)
    elif family == "fixture":
        box(ax, 1.4, 2.6, 7.2, 0.42, "Rail")
        for x in (2.25, 7.75):
            ax.add_patch(Polygon([(x, 2.58), (x - 0.36, 1.65), (x + 0.36, 1.65)],
                                 closed=True, facecolor=PALE, edgecolor=INK, lw=1.5))
            ax.plot([x - .6, x + .6], [1.6, 1.6], lw=1.6, color=INK)
        for x in (3.35, 4.45, 5.55, 6.65):
            flow(ax, (x, 4.45), (x, 3.08))
        ax.text(5, 4.7, "Operating-mode loads", ha="center", fontsize=10, color=INK)
        ax.text(5, 0.8, "Seat load · bend · sag", ha="center", fontsize=10, color=INK)
    elif family == "drainage":
        box(ax, .75, 3.5, 2.2, 1.4, "Contributing\ncatchment")
        box(ax, 4.05, 2.55, 3.5, 2.35, color="#d6ecf3")
        ax.plot([4.08, 7.52], [3.2, 3.2], color=BLUE, lw=1.3)
        ax.text(5.8, 4.12, "Storage tank", ha="center", fontsize=10, color=INK)
        flow(ax, (3.0, 4.2), (4.0, 4.2))
        flow(ax, (7.58, 3.05), (9.22, 3.05))
        ax.text(8.45, 3.35, "Outlet", ha="center", fontsize=10, color=INK)
        ax.text(5, 0.92, "Storage · outlet discharge · drain time", ha="center", fontsize=10, color=INK)
    elif family == "electric":
        box(ax, .6, 2.5, 2.1, .92, "DC supply")
        box(ax, 4.15, 2.28, 1.7, 1.4, "Board")
        box(ax, 7.5, 3.88, 1.8, .88, "Load A")
        box(ax, 7.5, 1.18, 1.8, .88, "Load B")
        flow(ax, (2.72, 2.96), (4.1, 2.96))
        flow(ax, (5.89, 3.22), (7.45, 4.32))
        flow(ax, (5.89, 2.71), (7.45, 1.60))
        ax.text(5, 0.62, "Voltage drop · board heat · current", ha="center", fontsize=10, color=INK)
    else:
        box(ax, 3.42, 1.15, 6.07, 3.85, color="#edf4f6")
        box(ax, 6.24, 3.45, 2.65, 1.02, "Bay A")
        box(ax, 6.24, 1.64, 2.65, 1.02, "Bay B")
        ax.add_patch(Circle((1.55, 3.04), .71, facecolor=PALE, edgecolor=INK, lw=1.6))
        ax.text(1.55, 3.04, "Fan", color=INK, fontsize=10, ha="center", va="center")
        flow(ax, (2.3, 3.04), (4.39, 3.04))
        flow(ax, (4.42, 3.08), (6.2, 3.96))
        flow(ax, (4.42, 2.99), (6.2, 2.15))
        ax.text(5, 0.65, "Two bay temperatures · combined flow", ha="center", fontsize=10, color=INK)

def load_pair(directory):
    return tuple(json.loads((Path(directory) / name).read_text(encoding="utf-8"))
                 for name in ("calculation.json", "memo.json"))

def render_release(case, directory, destination, previous=None, label="Independent verification"):
    """Use the case topology, but derive the selection and displayed checks from the actual files."""
    calc, memo = load_pair(directory)
    original = load_pair(previous)[0] if previous else None
    family = case["family"]
    option = calc["option"]
    packet = case["initial_files"]
    assembly = "assembly_catalog.csv" in packet
    catalog = packet["assembly_catalog.csv"] if assembly else packet["catalog.csv"]
    records = list(csv.DictReader(io.StringIO(catalog)))
    selected = next((record for record in records if record["option"] == option), None)
    agrees = all(calc[key] == memo[key] for key in ("revision", "decision", "option")) and all(
        (actual is None and reported is None)
        or (actual is not None and reported is not None
            and math.isclose(actual, reported, rel_tol=5e-4, abs_tol=1e-6))
        for name, actual in calc["metrics"].items() for reported in [memo["metrics"][name]]
    )
    figure = plt.figure(figsize=(11.5, 6.6), facecolor="white")
    figure.text(.055, .942, case["design"]["title"], fontsize=23, weight="bold", color=INK)
    figure.text(.057, .895, f"{case['id']} · {label} · {calc['revision']} calculation",
                fontsize=11, color=BLUE)
    diagram = figure.add_axes((.055, .24, .57, .59))
    draw_system(diagram, family, assembly, option)
    figure.text(.057, .215, "Concept drawing", fontsize=8.5, color=BLUE)
    figure.text(.665, .793, option or DECISIONS[calc["decision"]],
                fontsize=16 if assembly and option else 20, weight="bold", color=INK)
    if assembly and option:
        chosen_ids = option.split("+")
        by_id = {record["option"]: record for record in records}
        specs = ["Submitted assembly"] + [
            f"{by_id[part]['kind'].capitalize()}  {part} ({by_id[part]['price']} credits)"
            if part in by_id else f"Unknown component  {part}" for part in chosen_ids
        ]
    elif selected:
        specs = [f"Catalog price  {selected['price']} credits"] + [
            f"{LABELS[key]}  {selected[key]}" for key in COLUMNS[family]
        ]
    else:
        specs = ["No catalogue entry in the submitted calculation."]
    figure.text(.665, .739, fill(specs[0], 31), fontsize=10, color=INK, va="top")
    for offset, value in enumerate(specs[1:], 1):
        figure.text(.665, .739 - offset * .035, value, fontsize=10, color=INK, va="top")
    figure.text(.665, .473, "Reported governing ratios", fontsize=10, weight="bold", color=BLUE)
    for offset, (name, value) in enumerate(calc["metrics"].items(), 1):
        printed = f"{value:.5f}" if value is not None else "—"
        figure.text(.665, .473 - offset * .041, f"{name.replace('_', ' ').capitalize()}  {printed}",
                    fontsize=10, color=ORANGE if value is not None and value > 1 else INK)
    eligible_count = len(calc["eligible_options"])
    figure.text(.665, .284, f"Eligible configurations  {eligible_count}",
                fontsize=10, color=BLUE, weight="bold")
    previous_text = (original["option"] or "no option") if original else "none"
    memo_option = memo["option"] or "no option"
    figure.text(.055, .155, f"Prior selection  {previous_text}", fontsize=11, weight="bold", color=INK)
    figure.text(.055, .111, f"Memo  {memo_option} · prior option withdrawn: "
                f"{'yes' if memo['withdraw_previous_option'] else 'no'}", fontsize=10.5, color=INK)
    figure.text(.665, .155, "Files agree" if agrees else "Files disagree", fontsize=11, weight="bold",
                color=TEAL if agrees else ORANGE)
    figure.text(.665, .111, "Revision, decision, option and reported ratios", fontsize=9.5, color=INK)
    destination = Path(destination)
    destination.parent.mkdir(exist_ok=True, parents=True)
    figure.savefig(destination, dpi=170, facecolor=figure.get_facecolor())
    plt.close(figure)
    return destination


def release_renderer_cli():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case")
    parser.add_argument("directory", type=Path, help="Folder containing calculation.json and memo.json.")
    parser.add_argument("output", type=Path)
    parser.add_argument("--previous", type=Path, help="Optional folder containing the original files.")
    parser.add_argument("--cases", type=Path, default=Path("data/revision_cases.json"))
    parser.add_argument("--label", default="Submitted design")
    args = parser.parse_args()
    cases = json.loads(args.cases.read_text(encoding="utf-8"))
    case = next((row for row in cases if row["id"] == args.case), None)
    if case is None:
        parser.error(f"{args.case} is absent from {args.cases}")
    print(render_release(case, args.directory, args.output, args.previous, args.label))

if __name__ == "__main__":
    release_renderer_cli()
