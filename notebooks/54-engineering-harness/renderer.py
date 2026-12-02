"""Render an original engineering case as a schematic and revision comparison."""
import argparse
import json
from pathlib import Path
from textwrap import fill

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

def render_design(design, destination):
    """Draw a conceptual schematic from explicit labels and normalized positions."""
    nodes = {node["id"]: node for node in design["nodes"]}
    figure = plt.figure(figsize=(11.2, 6.4), facecolor="#f6f8fa")
    diagram = figure.add_axes((0.055, 0.25, 0.89, 0.55), facecolor="#edf2f6")
    diagram.set(xlim=(0, 1), ylim=(0, 1), xticks=[], yticks=[])
    for spine in diagram.spines.values():
        spine.set_color("#c8d3dc")

    figure.text(0.055, 0.93, design["title"], fontsize=23, color="#142c42", weight="bold")
    figure.text(0.056, 0.875, design["subtitle"], fontsize=11, color="#425c70")
    figure.text(0.945, 0.817, "Concept schematic · dimensions shown in labels", ha="right",
                fontsize=8.5, color="#53677a")

    for edge in design["edges"]:
        first, second = (nodes[edge[key]] for key in ("from", "to"))
        x1, y1, x2, y2 = first["x"], first["y"], second["x"], second["y"]
        diagram.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                         mutation_scale=13, shrinkA=26, shrinkB=29,
                                         linewidth=1.35, color="#49677d"))
        if edge.get("label"):
            diagram.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.045, edge["label"], ha="center",
                         va="center", fontsize=9, color="#425c70",
                         bbox={"facecolor": "#edf2f6", "edgecolor": "none", "pad": 1.5})

    for node in nodes.values():
        changed = node.get("changed", False)
        diagram.text(node["x"], node["y"], node["label"], ha="center", va="center",
                     fontsize=11, weight="bold", linespacing=1.35,
                     color="#823919" if changed else "#183a50",
                     bbox={"boxstyle": "round,pad=0.55", "facecolor": "#fff3e6" if changed else "#ffffff",
                           "edgecolor": "#bd6b42" if changed else "#76a0b0", "linewidth": 1.35})

    revision = design["revision"]
    for x, text in ((0.055, "Original issue"), (0.365, "Revised issue"), (0.675, "Decision to check")):
        figure.text(x, 0.185, text, fontsize=10.5, color="#773917" if x == 0.365 else "#176555",
                    weight="bold")
    for x, key in ((0.055, "before"), (0.365, "after"), (0.675, "decision")):
        figure.text(x, 0.143, fill(revision[key], width=41), fontsize=10, va="top",
                    linespacing=1.35, color="#183a50")
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(destination, dpi=170, facecolor=figure.get_facecolor())
    plt.close(figure)
    return destination

def renderer_cli():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("design", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    design = json.loads(args.design.read_text(encoding="utf-8"))
    print(render_design(design, args.output))

if __name__ == "__main__":
    renderer_cli()
