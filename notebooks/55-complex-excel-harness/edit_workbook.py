"""Inspect and edit an Excel fixture without exposing the answer key."""
import argparse
from datetime import date, datetime, time
import json
import math
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from openpyxl import load_workbook
from openpyxl.utils.cell import range_boundaries

from generate import engine, equals, package_failures

ADDRESS = re.compile(r"[A-Z]{1,3}[1-9]\d{0,6}\Z")
MAX_CELLS = 300
KINDS = {"number", "formula"}


def small_value(value):
    if isinstance(value, (datetime, date, time)):
        return {"iso": value.isoformat()}
    return value


def describe(workbook, sheet=None, region=None):
    live = load_workbook(workbook)
    if not sheet:
        return [{
            "sheet": ws.title, "dimension": ws.calculate_dimension(), "state": ws.sheet_state,
            "tables": {name: ws.tables[name].ref for name in ws.tables},
            "merges": sorted(str(r) for r in ws.merged_cells.ranges), "freeze": ws.freeze_panes,
        } for ws in live]
    ws = live[sheet]
    columns_from, rows_from, columns_to, rows_to = range_boundaries(region)
    if not all((columns_from, rows_from, columns_to, rows_to)):
        raise ValueError("Supply a bounded A1 region with rows and columns")
    width, height = columns_to-columns_from+1, rows_to-rows_from+1
    if min(width, height) < 1 or width * height > MAX_CELLS:
        raise ValueError(f"Inspect between 1 and {MAX_CELLS} cells per request")
    cached = load_workbook(workbook, data_only=True)[sheet]
    result = []
    for row in ws.iter_rows(min_row=rows_from, max_row=rows_to, min_col=columns_from, max_col=columns_to):
        for cell in row:
            value = cached[cell.coordinate].value if cell.data_type == "f" else cell.value
            result.append({
                "address": cell.coordinate, "value": small_value(value), "type": cell.data_type,
                "formula": cell.value if cell.data_type == "f" else None,
            })
    return result


def plan_edit(input_path, plan):
    fields = {"sheet", "address", "kind", "before", "after"}
    if not isinstance(plan, dict) or set(plan) != fields:
        raise ValueError("Plan must contain sheet, address, kind, before and after")
    if not all(isinstance(plan[key], str) for key in ("kind", "sheet", "address")):
        raise ValueError("Kind, sheet and address must be text")
    if plan["kind"] not in KINDS or not ADDRESS.fullmatch(plan["address"]):
        raise ValueError("Use number or formula and a single uppercase A1 address")
    workbook = load_workbook(input_path)
    cell = workbook[plan["sheet"]][plan["address"]]
    if not equals(cell.value, plan["before"]):
        raise ValueError(f"Precondition failed at {cell.coordinate}. Inspect the starting workbook again.")
    if plan["kind"] == "number":
        if isinstance(plan["after"], bool) or not isinstance(plan["after"], (int, float)) or not math.isfinite(plan["after"]):
            raise ValueError("A number edit requires a finite numeric after value")
        if cell.data_type not in {"n"}:
            raise ValueError("A number edit requires a numeric or blank cell")
    else:
        formula = plan["after"]
        if not isinstance(formula, str) or not formula.startswith("=") or len(formula) > 8192:
            raise ValueError("A formula edit requires a valid formula string")
        if cell.value is not None and cell.data_type != "f":
            raise ValueError("A formula edit requires a formula or blank cell")
        # The experiment uses self-contained workbooks and formulas without external side effects.
        if re.search(r'\[|\||\b(?:WEBSERVICE|HYPERLINK|RTD|SQL\.REQUEST|CALL|REGISTER)\s*\(', formula, re.I):
            raise ValueError("Formula must use the benchmark workbook only")
    return {"sheet": plan["sheet"], "address": plan["address"], "value": plan["after"], "formula": plan["kind"] == "formula"}


def apply_plan(input_path, output, plan):
    source, target = input_path.resolve(), output.resolve()
    if source == target or target.exists() or target.suffix.lower() != ".xlsx":
        raise ValueError("Choose a new .xlsx output path distinct from the input")
    edit = plan_edit(source, plan)
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        temporary = work / "candidate.xlsx"
        engine("apply", {"filename": str(source), "edit": edit, "output": str(temporary)}, work)
        failures = package_failures(temporary, source, {"edit": edit})
        saved = load_workbook(temporary, data_only=True)
        errors = [f"{ws.title}!{c.coordinate}" for ws in saved for row in ws.iter_rows() for c in row
                  if c.data_type == "e"]
        if errors:
            failures.append("Recalculation produced errors at " + ", ".join(errors[:10]))
        if failures:
            raise ValueError("\n".join(failures))
        with target.open("xb") as f:
            f.write(temporary.read_bytes())
    return {"sheet": edit["sheet"], "address": edit["address"], "output": str(target)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    inspect = sub.add_parser("inspect")
    inspect.add_argument("workbook", type=Path)
    inspect.add_argument("--sheet")
    inspect.add_argument("--range", dest="region")
    apply = sub.add_parser("apply")
    apply.add_argument("workbook", type=Path)
    apply.add_argument("plan", type=Path)
    apply.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "inspect":
            if bool(args.sheet) != bool(args.region):
                parser.error("--sheet and --range belong together")
            result = describe(args.workbook, args.sheet, args.region)
        else:
            result = apply_plan(args.workbook, args.output, json.loads(args.plan.read_text(encoding="utf-8-sig")))
    except (ValueError, KeyError, OSError) as exc:
        parser.exit(1, str(exc) + "\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
