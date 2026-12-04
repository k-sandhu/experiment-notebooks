"""Original, fictional engineering cases and independently checked reference values."""
import csv
import io
import json
from pathlib import Path

DATA = Path("data")
CREATED = "2026-12-01"

FAMILIES = {
    "fixture": (
        "Calculate the vertical lab-fixture load in N. Add the supplied payload forces.",
        "Calculate the vertical fixture load in N. Multiply rail length (m) by the "
        "distributed load (N/m) and add the point load (N).",
        "N", ("payload_a", "payload_b"), ("rail_m", "rail_N_per_m", "point_N"),
    ),
    "runoff": (
        "Calculate the teaching-site runoff in L/min. Multiply surface area (m2) by "
        "rainfall (mm/h) and the runoff fraction, then divide by 60.",
        "Calculate runoff in L/min for two surfaces under the same rainfall (mm/h). "
        "Multiply each area (m2) by its own runoff fraction, add, multiply by rainfall "
        "and divide by 60.",
        "L/min", ("area", "rain", "fraction"), ("area_a", "fraction_a", "area_b", "fraction_b", "rain"),
    ),
    "circuit": (
        "Calculate steady lab supply current in A. Divide the load power in W by the "
        "supply voltage in V.",
        "Calculate total lab supply current in A. Divide each branch power in W "
        "by the common supply voltage in V, then add branch currents.",
        "A", ("power", "voltage"), ("power_a", "power_b", "voltage"),
    ),
    "cooling": (
        "Calculate required benchtop water flow in kg/s. Divide heat (kW) by "
        "specific heat (kJ/(kg*K)) times the allowed temperature rise (K).",
        "Calculate required water flow in kg/s for two parallel branches. For each "
        "divide heat (kW) by specific heat (kJ/(kg*K)) times that branch's temperature "
        "rise (K), then add the flows.",
        "kg/s", ("heat", "cp", "rise"), ("heat_a", "rise_a", "heat_b", "rise_b", "cp"),
    ),
}

# Reference values are computed here in canonical units before rendering any files.
def quantities(family, i, variant, revision):
    scale = i + 1
    if family == "fixture":
        if variant:
            row = [1.25 + scale / 4, 49 + 11 * revision, 23 + scale * 4]
            return row, row[0] * row[1] + row[2]
        row = [89 + scale * 17, 39 + 13 * revision]
        return row, sum(row)
    if family == "runoff":
        rain = 36 + scale * 6 + revision * 12
        if variant:
            row = [78 + scale * 10, 0.35, 25 + scale * 4, 0.8, rain]
            return row, (row[0] * row[1] + row[2] * row[3]) * rain / 60
        row = [102 + scale * 23, rain, 0.4 + scale * 0.05]
        return row, row[0] * row[1] * row[2] / 60
    if family == "circuit":
        if variant:
            row = [12 + scale * 3, 30 + revision * 13, 12]
            return row, (row[0] + row[1]) / row[2]
        row = [23 + scale * 4 + revision * 9, 12]
        return row, row[0] / row[1]
    if variant:
        row = [0.8 + scale / 10, 4, 1.1 + revision / 2, 6, 4.18]
        return row, row[0] / (row[4] * row[1]) + row[2] / (row[4] * row[3])
    row = [1 + scale / 4 + revision / 2, 4.18, 5 + scale]
    return row, row[0] / (row[1] * row[2])


SOURCE_UNIT = {
    "payload_a": "N", "payload_b": "N", "rail_m": "m", "rail_N_per_m": "N/m",
    "point_N": "N", "area": "m2", "area_a": "m2", "area_b": "m2", "rain": "mm/h",
    "fraction": "1", "fraction_a": "1", "fraction_b": "1", "power": "W",
    "power_a": "W", "power_b": "W", "voltage": "V", "heat": "kW", "heat_a": "kW",
    "heat_b": "kW", "cp": "kJ/(kg*K)", "rise": "K", "rise_a": "K", "rise_b": "K",
}
DISPLAY = {"N": ("kN", 0.001), "m": ("cm", 100), "W": ("mW", 1000),
           "kW": ("W", 1000), "1": ("%", 100), "mm/h": ("cm/h", 0.1)}

def csv_text(columns, rows):
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(columns)
    writer.writerows(rows)
    return stream.getvalue()


def suite():
    cases = []
    for split, count in (("clean", 3), ("sources", 3), ("holdout", 6)):
        for family, (basic, extended, unit, basic_fields, extended_fields) in FAMILIES.items():
            for i in range(count):
                case_id = f"{split}-{family}-{i + 1:02}"
                variant = split == "holdout"
                fields = extended_fields if variant else basic_fields
                messy = split != "clean"
                revision = int(messy)
                missing = int(messy and i % 3 == 2)
                values, demand = quantities(family, i, variant, revision)
                stale, _ = quantities(family, i, variant, 0)
                rows = []
                sources = {}
                for j, (field, value) in enumerate(zip(fields, values)):
                    normal = SOURCE_UNIT[field]
                    shown, factor = DISPLAY.get(normal, (normal, 1)) if messy else (normal, 1)
                    if messy:
                        rows.append((f"P{j + 1}", "R1", field, f"{stale[j]:.9g}", normal))
                    if not (missing and j == len(fields) - 1):
                        source = f"V{j + 1}"
                        rows.append((source, f"R{revision + 1}", field, f"{value * factor:.9g}", shown))
                        sources[field] = source
                # Two equal-price adequate choices deliberately exercise valid alternatives.
                options = [(f"{x}", round(demand * factor, 8), price) for x, factor, price in
                           (("A", 0.92, 12), ("B", 1.14, 18), ("C", 1.23, 18), ("D", 1.4, 25))]
                rule = extended if variant else basic
                brief = (
                    f"Fictional {family} exercise {case_id}. {rule}\n"
                    f"Choose a lowest-price listed option with capacity at least demand times 1.10. "
                    f"Report demand and required capacity in {unit}. Either tied option is valid. "
                    "Use the active revision listed in the revision note. If an active input is missing, "
                    "request that input and leave the calculation and option blank. "
                    "The memo must carry the active revision, decision, and reported demand."
                )
                revision_name = f"R{revision + 1}"
                public = {"id": case_id, "family": family, "split": split,
                          "files": {"brief.txt": brief,
                                    "inputs.csv": csv_text(("row_id", "revision", "quantity", "value", "unit"), rows),
                                    "options.csv": csv_text(("option", f"capacity_{unit}", "price"), options),
                                    "revision.txt": f"Active revision: {revision_name}. Only rows from this revision govern."}}
                key = {"revision": revision_name, "sources": sources, "missing": list(set(fields) - sources.keys()),
                       "demand": demand, "required": demand * 1.10, "unit": unit, "options": options}
                cases.append((public, key))
    return cases


if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    pairs = suite()
    for filename, index in (("cases.json", 0), ("keys.json", 1)):
        payload = {public["id"]: pair[index] for pair in pairs for public in [pair[0]]}
        (DATA / filename).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
