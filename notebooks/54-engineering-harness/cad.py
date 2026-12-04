"""Validate and compare revisions of native CAD, calculation, and memo artifacts."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

import ezdxf
from ezdxf import units

from harness import Collector, DATA, parse, read_json, save_json
from revision import CHOICES, ID, OPTION, actual_withdrawal, compare_metrics, object_schema, package_errors
from cad_cases import build_cad_cases, evaluate_cad

CAD_PACK_SIZES = {"catalog": 6, "network": 3}
CAD_STAGE = "native-cad-v2"
CAD_FILES = ("drawing.dxf", "calculation.json", "memo.md")
TAG = {"type": "string", "pattern": "^[A-Za-z0-9_-]+$"}
COORDINATE = {"type": "number", "minimum": -10000, "maximum": 10000}
MEMO_HEADER = chr(96) * 3 + "json\n"
PLAN_UNITS = {"cm": units.CM, "dm": units.DM, "m": units.M}
MEMO_END = "\n" + chr(96) * 3 + "\n\n"

def cad_schema(case):
    brief = case["initial_files"]["brief.txt"]
    metric_names = brief.split("Metrics (exact keys): ", 1)[1].split(".", 1)[0].split()
    issue = {"revision": {"type": "string", "enum": ["R1", "R2"]}, "option": OPTION}
    outcomes = {"decision": CHOICES, "metrics": object_schema(
        **dict.fromkeys(metric_names, {"type": "number"}))}
    point = {"type": "array", "minItems": 2, "maxItems": 2, "items": COORDINATE}
    route = object_schema(tag=TAG, points={"type": "array", "minItems": 2, "items": point})
    zone = object_schema(tag=TAG, **dict.fromkeys(("xmin", "ymin", "xmax", "ymax"), COORDINATE))
    return object_schema(
        drawing=object_schema(**issue, routes={"type": "array", "items": route},
                              keepouts={"type": "array", "items": zone}),
        calculation=object_schema(**issue, **outcomes, sources=object_schema(
            **dict.fromkeys(("release", "plan", "method", "catalog"), ID))),
        memo=object_schema(**issue, **outcomes, withdraw_previous_option={"type": "boolean"},
                           explanation={"type": "string"}),
    )

def rectangle(zone):
    return [[zone["xmin"], zone["ymin"]], [zone["xmax"], zone["ymin"]],
            [zone["xmax"], zone["ymax"]], [zone["xmin"], zone["ymax"]]]

def write_drawing(path, drawing, plan_unit):
    # Fixed DXF metadata makes cache replay byte-stable. Geometry is written directly from the response.
    ezdxf.options.write_fixed_meta_data_for_testing = True
    document = ezdxf.new("R2010", units=PLAN_UNITS[plan_unit])
    model = document.modelspace()
    document.layers.new("ISSUE", dxfattribs={"color": 7})
    model.add_text(f"{drawing['revision']}|{drawing['option'] or ''}", dxfattribs={"layer": "ISSUE"})
    for prefix, items in (("ROUTE", drawing["routes"]), ("KEEPOUT", drawing["keepouts"])):
        for item in items:
            name = f"{prefix}_{item['tag']}"
            if name not in document.layers:
                document.layers.new(name, dxfattribs={"color": 4 if prefix == "ROUTE" else 1})
            model.add_lwpolyline(item["points"] if prefix == "ROUTE" else rectangle(item),
                                 format="xy", close=prefix == "KEEPOUT", dxfattribs={"layer": name})
    document.saveas(path)

def read_drawing(path, plan_unit=None):
    document = ezdxf.readfile(path)
    expected = {PLAN_UNITS[plan_unit]} if plan_unit else set(PLAN_UNITS.values())
    if document.units not in expected or document.audit().errors:
        raise ValueError("DXF failed declared units or drawing audit")
    geometry = {"routes": [], "keepouts": []}
    stamps = []
    for entity in document.modelspace():
        layer = entity.dxf.layer
        if layer == "ISSUE" and entity.dxftype() == "TEXT":
            stamps.append(entity.dxf.text)
            continue
        header, _, tag = layer.partition("_")
        if header not in ("ROUTE", "KEEPOUT") or entity.dxftype() != "LWPOLYLINE":
            raise ValueError("Unexpected entity in the submitted CAD plan")
        points = [list(map(float, point)) for point in entity.get_points("xy")]
        if header == "ROUTE" and not entity.closed:
            geometry["routes"].append({"tag": tag, "points": points})
        elif header == "KEEPOUT" and entity.closed and len(points) == 4:
            x1, y1 = points[0]
            x2, y2 = points[2]
            zone = {"tag": tag, "xmin": x1, "ymin": y1, "xmax": x2, "ymax": y2}
            if points != rectangle(zone):
                raise ValueError("Keepout is not an axis-aligned rectangle")
            geometry["keepouts"].append(zone)
        else:
            raise ValueError("Drawing layer has the wrong polyline closure")
    if len(stamps) != 1 or "|" not in stamps[0]:
        raise ValueError("Drawing issue or option stamp is missing or duplicated")
    revision, option = stamps[0].split("|", 1)
    return {"revision": revision, "option": option or None, **geometry}

def write_cad_bundle(directory, bundle, plan_unit):
    directory.mkdir(parents=True, exist_ok=True)
    write_drawing(directory / CAD_FILES[0], bundle["drawing"], plan_unit)
    save_json(directory / CAD_FILES[1], bundle["calculation"])
    memo = bundle["memo"]
    metadata = {field: value for field, value in memo.items() if field != "explanation"}
    markdown = (MEMO_HEADER + json.dumps(metadata, indent=2) + MEMO_END
                + memo["explanation"].strip() + "\n")
    (directory / CAD_FILES[2]).write_text(markdown, encoding="utf-8")

def read_cad_bundle(directory, plan_unit=None):
    drawing = read_drawing(directory / CAD_FILES[0], plan_unit)
    calculation = read_json(directory / CAD_FILES[1])
    text = (directory / CAD_FILES[2]).read_text(encoding="utf-8")
    header, separator, body = text.partition(MEMO_END)
    metadata = parse(header.removeprefix(MEMO_HEADER))
    if not text.startswith(MEMO_HEADER) or not separator or not isinstance(metadata, dict):
        raise ValueError("Memo metadata block is missing or invalid")
    return {"drawing": drawing, "calculation": calculation,
            "memo": {**metadata, "explanation": body.strip()}}

def close_vertices(actual, expected):
    if len(actual) != len(expected):
        return False
    return all(math.isclose(x, y, rel_tol=0, abs_tol=1e-4)
               for point, reference in zip(actual, expected)
               for x, y in zip(point, reference))

def same_shapes(actual, expected, coordinates):
    items = {item["tag"]: item for item in actual}
    return len(items) == len(actual) == len(expected) and all(
        item["tag"] in items and close_vertices(coordinates(items[item["tag"]]), coordinates(item))
        for item in expected
    )

def grade_cad(directory, key, schema, old_option, plan_unit):
    try:
        bundle = read_cad_bundle(directory, plan_unit)
    except (OSError, ValueError, ezdxf.DXFError) as error:
        return {"status": "unreadable", "failed": [str(error)]}
    errors = package_errors(bundle, schema)
    if errors:
        return {"status": "unreadable", "failed": errors}
    drawing, calculation, memo = (bundle[name] for name in ("drawing", "calculation", "memo"))
    failed = []
    for name, artifact in bundle.items():
        for field in ("revision", "option"):
            if artifact[field] != key[field]:
                failed.append(f"{name}.{field}")
    for name, artifact in (("calculation", calculation), ("memo", memo)):
        if artifact["decision"] != key["decision"]:
            failed.append(f"{name}.decision")
        if not compare_metrics(artifact["metrics"], key["metrics"]):
            failed.append(f"{name}.metrics")
    if calculation["sources"] != key["sources"]:
        failed.append("calculation.sources")
    if not same_shapes(drawing["routes"], key["routes"], lambda item: item["points"]):
        failed.append("drawing.routes")
    if not same_shapes(drawing["keepouts"], key["keepouts"], rectangle):
        failed.append("drawing.keepouts")
    if memo["withdraw_previous_option"] != actual_withdrawal(old_option, key["option"]):
        failed.append("memo.withdraw_previous_option")
    if not memo["explanation"]:
        failed.append("memo.explanation")
    if (any(len({artifact[field] for artifact in bundle.values()}) != 1 for field in ("revision", "option"))
            or memo["decision"] != calculation["decision"]
            or not compare_metrics(memo["metrics"], calculation["metrics"])):
        failed.append("cross-file consistency")
    return {"status": "wrong" if failed else "correct", "failed": failed}

def cad_prompt(files, previous=None, verification=None):
    text = [
        "Produce one coordinated engineering issue from the supplied files. "
        "Return the drawing geometry, calculation, and memo according to the output schema. "
        "Write original model-space coordinates in the plan unit declared in the brief, without converting them. "
        "Preserve the exact route vertex order and "
        "tags in the chosen design, and include only the currently active keepout rectangles. "
        "Copy revision and option consistently into all three artifacts. "
        "The memo must repeat the decision and numerical metrics and explain the disposition. "
        "Report metrics to at least six significant digits. Flag withdrawal only when replacing an option actually issued earlier.",
    ]
    text.extend(f"--- {filename} ---\n{contents}" for filename, contents in files.items())
    if previous is not None:
        text.append("A signed change order arrived after issue. Update the CAD geometry, calculation, and memo. "
                    "The three previously issued documents, including geometry read back from the DXF, are below.")
        text.append(json.dumps(previous, ensure_ascii=False))
    if verification is not None:
        text.append("Independent recomputation from the effective documents:\n"
                    + json.dumps(verification, ensure_ascii=False))
    return "\n\n".join(text)

def collect_cad(case, arm, prompt, key, schema, old_option, collector):
    row = collector.call(case, f"{CAD_STAGE}-{arm}", prompt, schema=schema)
    folder = DATA / "cad_runs" / case["id"] / arm
    return materialize_cad_result(case, arm, row, key, schema, old_option, folder)

def materialize_cad_result(case, arm, row, key, schema, old_option, folder):
    response = row["response"] or {}
    bundle = response.get("structured_output") if not row["error"] else None
    validation = package_errors(bundle, schema)
    if validation:
        verdict = {"status": "unreadable", "failed": validation}
    else:
        write_cad_bundle(folder, bundle, case["plan_unit"])
        verdict = grade_cad(folder, key, schema, old_option, case["plan_unit"])
    return {"id": case["id"], "arm": arm, "cache_key": row["key"],
            "error": row["error"], "elapsed_s": row["elapsed_s"], "turns": response.get("num_turns"),
            "artifact_dir": folder.as_posix() if not validation else None, **verdict}

def cad_case(case, collector):
    schema = cad_schema(case)
    first = collect_cad(case, "initial", cad_prompt(case["initial_files"]), case["initial"],
                        schema, None, collector)
    previous = (read_cad_bundle(Path(first["artifact_dir"]), case["plan_unit"]) if first["artifact_dir"]
                else {"drawing": None, "calculation": None, "memo": None})
    prior = (previous["calculation"] or {}).get("option")
    public = case["initial_files"] | case["revision_files"]
    if case["id"].startswith("cad-net-"):
        from cad_networks import evaluate_network
        check = evaluate_network(case["id"], public)
    else:
        check = evaluate_cad(case["id"], public)
    plain = collect_cad(case, "plain", cad_prompt(public, previous), case["revised"],
                        schema, prior, collector)
    verified = collect_cad(case, "verified", cad_prompt(public, previous, check), case["revised"],
                           schema, prior, collector)
    return [first, plain, verified]

def cad_controls(cases):
    results = []
    for case in cases:
        key = case["revised"]
        old_option = case["initial"]["option"]
        schema = cad_schema(case)
        common = {field: key[field] for field in ("revision", "option", "decision", "metrics")}
        drawing = {field: key[field] for field in ("revision", "option", "routes", "keepouts")}
        memo = {**common, "withdraw_previous_option": True, "explanation": "Reissued after change."}
        bundle = {"drawing": drawing, "calculation": {**common, "sources": key["sources"]}, "memo": memo}
        assert not package_errors(bundle, schema)
        with TemporaryDirectory() as name:
            folder = Path(name)
            write_cad_bundle(folder, bundle, case["plan_unit"])
            gold = grade_cad(folder, key, schema, old_option, case["plan_unit"])
            write_drawing(folder / CAD_FILES[0], {
                **drawing, "routes": case["initial"]["routes"], "keepouts": case["initial"]["keepouts"]
            }, case["plan_unit"])
            stale = grade_cad(folder, key, schema, old_option, case["plan_unit"])
            (folder / CAD_FILES[2]).unlink()
            missing = grade_cad(folder, key, schema, old_option, case["plan_unit"])
        assert gold["status"] == "correct"
        assert stale["status"] == "wrong" and "drawing.routes" in stale["failed"]
        assert missing["status"] == "unreadable"
        results.append({"id": case["id"], "gold": gold, "stale_geometry": stale, "missing_memo": missing})
    return results

def run_cad(cases, live=False, workers=1):
    collector = Collector(live=live)
    def run(case):
        result = cad_case(case, collector)
        print(case["id"] + ": " + ", ".join(row["status"] for row in result), flush=True)
        return result
    with ThreadPoolExecutor(max_workers=workers) as pool:
        return [row for group in pool.map(run, cases) for row in group]

def cad_cli():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--workers", type=int, default=1, choices=range(1, 5))
    parser.add_argument("--pack", choices=tuple(CAD_PACK_SIZES), default="catalog")
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    size = CAD_PACK_SIZES[args.pack]
    limit = args.limit if args.limit is not None else size
    if not 1 <= limit <= size:
        parser.error(f"--limit must be between 1 and {size} for {args.pack}")
    stem = "cad" if args.pack == "catalog" else "cad_network"
    fixture_path = DATA / f"{stem}_cases.json"
    if args.live and not fixture_path.exists():
        if args.pack == "network":
            from cad_networks import build_network_cases
            save_json(fixture_path, build_network_cases())
        else:
            save_json(fixture_path, build_cad_cases())
    cases = read_json(fixture_path)[:limit]
    controls = cad_controls(cases)
    results = run_cad(cases, args.live, args.workers)
    label = "" if limit == size else f"_first_{limit}"
    save_json(DATA / f"{stem}_controls{label}.json", controls)
    save_json(DATA / f"{stem}_results{label}.json", results)
    print(f"{len(results)} graded packages. Incremental subscription spend unavailable.")

if __name__ == "__main__":
    cad_cli()
