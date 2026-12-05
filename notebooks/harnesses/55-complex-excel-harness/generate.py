"""Generate Excel editing cases and check them against an independent Python oracle."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from datetime import date
from hashlib import sha256
import json
import math
from pathlib import Path
from random import Random
import subprocess
from tempfile import TemporaryDirectory
from zipfile import BadZipFile

from openpyxl import load_workbook
from openpyxl.xml.functions import tostring
from openpyxl.utils.exceptions import InvalidFileException

from collect import profile

ROOT = Path(__file__).resolve().parent
SEED = 5512026
OPTIONS = {"merges", "conditional_format", "validation", "freeze_or_split", "table", "chart", "defined_name"}
BASE = {"cross_sheet", "lookup", "conditional_aggregate", "branch", "custom_styles"}
DOMAINS = [
    ("Retail stock", "Inventory planner", "Reorder units", "On hand", "Shelf target", "shortfall", 42),
    ("Hospital operations", "Clinic scheduler", "Staff minutes", "Visits", "Minutes per visit", "multiply", 23),
    ("Industrial quality", "Production supervisor", "Reject units", "Units built", "Reject percent", "percent", 175),
    ("Freight planning", "Dispatch planner", "Spare pallet positions", "Pallets booked", "Truck positions", "shortfall", 28),
    ("Public works", "Capital budget analyst", "Extended cost", "Estimated units", "Bid rate", "multiply", 76),
    ("Utility operations", "Energy analyst", "Parasitic kWh", "Gross kWh", "Loss percent", "percent", 270),
    ("Insurance operations", "Claims analyst", "Payable amount", "Claim amount", "Deductible", "excess", 280),
    ("Farm planning", "Farm manager", "Seed requirement", "Acres", "Seed kg per acre", "multiply", 32),
    ("IT service", "Service operations lead", "Billable overage", "Elapsed minutes", "Included minutes", "excess", 45),
    ("Education program", "Program coordinator", "Open places", "Enrolled", "Funded places", "shortfall", 25),
]
TASKS = ("quantity", "rate", "limit", "repair", "fill")
DENSITY = [0, 1, 2, 2, 1, 0, 2, 1, 2, 0]


def put_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def band(worksheets):
    return 0 if worksheets <= 2 else (1 if worksheets <= 5 else 2)


def pick_profiles(manifest, count, seed, balance_tasks=False):
    rows = [json.loads(line) for line in manifest.read_text(encoding="utf-8-sig").splitlines() if line]
    primary = [row for row in rows if row["primary_family_example"]]
    groups = [[row for row in primary if band(row["worksheets"]) == t] for t in range(3)]
    if any(not group for group in groups):
        raise ValueError("Each worksheet-count band needs at least one source family")
    rng = Random(seed)
    task_counts = Counter()
    for index in range(count):
        task = TASKS[(index // 10 + index) % 5]
        level = task_counts[task] % 3 if balance_tasks else DENSITY[(index + index // 10) % 10]
        task_counts[task] += 1
        yield level, rng.choice(groups[level])


def tab(name, title, grids, **options):
    return {"name": name, "title": title, "grids": grids, "lastRow": 16, **options}


def block(row, rows):
    return {"row": row, "data": rows}


def fr(address, data):
    return {"range": address, "data": data}


def op(sheet, address, value, formula=False):
    return {"sheet": sheet, "address": address, "value": value, "formula": formula}


def ref(name):
    return "'" + name.replace("'", "''") + "'!"


def result_for(mode, qty, rate):
    if mode == "multiply":
        return qty * rate
    if mode == "shortfall":
        return max(rate - qty, 0)
    if mode == "percent":
        return qty * rate / 100
    if mode == "excess":
        return max(qty - rate, 0)
    raise ValueError(mode)


def detail_formula(mode, r):
    calc = {
        "multiply": f"E{r}*F{r}", "shortfall": f"MAX(0,F{r}-E{r})",
        "percent": f"ROUND(E{r}*F{r}/100,2)", "excess": f"MAX(0,E{r}-F{r})",
    }[mode]
    return f'=IF(G{r}="Posted",IF(H{r}<0,{calc},H{r}),0)'


def oracle(records, rates, limit, mode, target, extras, fault=None):
    """Compute expected values from business records, independently of workbook formulas."""
    totals = dict.fromkeys((1, 2, 3), 0)
    counts = Counter()
    for i, (_, period, _, key, qty, status, override, _) in enumerate(records):
        value = 0
        if status == "Posted":
            counts[period] += 1
            value = override if override is not None else result_for(mode, qty, rates[key])
        if i == target:
            value = {"repair": -1, "fill": 0}.get(fault, value)
            affected = value
        totals[period] += value
    total = round(sum(totals.values()), 2)
    values = [total, sum(counts.values()), round(limit-total, 2), affected]
    values += [round(totals[i], 2) for i in (1, 2, 3)]
    if extras:
        values += [0, 0]
        for i in range(1, extras):
            values += [round(totals[i], 2), counts[i], limit]
    return values


def records_for(rng, index, count, keys, center, target_mode="first"):
    records = []
    for i in range(count):
        p = rng.choices((1, 2, 3), (4, 7, 6))[0]
        d = (date(2026, p, rng.choice((2, 5, 10, 13, 18, 24, 28))) - date(1899, 12, 30)).days
        status = rng.choices(("Posted", "Held", "Cancelled"), (85, 10, 5))[0]
        qty = round(min(center * 4.5, center * rng.lognormvariate(-0.16, 0.62)))
        override = rng.choice((0, rng.randint(1, center))) if rng.random() < 0.07 else None
        records.append([f"FX-{index:03}-{i+1:04}", p, d, rng.choices(keys, (5, 3, 2))[0], qty, status,
                        override, "Manual review" if status == "Held" else None])
    if index % 2 == 0:
        records.sort(key=lambda row: (row[2], row[0]))
    records[-1][5:7] = ["Posted", 0]
    records[0][5:7] = ["Cancelled", None]
    candidates = [i for i in range(1, len(records)-1) if records[i][5] == "Posted" and records[i][6] is None]
    if target_mode == "deep":
        candidates = [i for i in candidates if i >= 15]
        if not candidates:
            raise ValueError("No eligible deeper record")
        target = rng.choice(candidates)
    else:
        target = next(iter(candidates), 1)
    records[target][5:7] = ["Posted", None]
    return records, target


def workbook_spec(index, level, source, seed, target_mode="first"):
    rng = Random(f"{seed}/{index}")
    domain, persona, unit, quantity, factor, mode, center = DOMAINS[(index - 1) % 10]
    task = TASKS[((index - 1) // 10 + index - 1) % 5]
    options = OPTIONS & set(source["features"])
    if level == 2:
        options |= {"chart", "validation"}
    keys = ["N-01", "C-02", "S-03"]
    rates = {k: rng.randint(3, 14) if mode == "percent" else max(4, round(center * scale))
             for k, scale in zip(keys, (0.65, 1.0, 1.45))}
    count = max(18, min((70, 145, 290)[level], round(source["cells"] ** 0.48))) + level * 12
    records, affected = records_for(rng, index, count, keys, center, target_mode)
    record = records[affected]
    key = record[3]
    if mode == "shortfall":
        record[4] = rates[key] // 2
    elif mode == "excess":
        record[4] = rates[key] + 12
    else:
        record[4] = max(3, record[4])
    header = rng.choice((5, 7, 9))
    first, last, target = header+1, header+count, header+1+affected
    raw = rng.choice(("Activity Log", "Source Ledger", "Period Inputs"))
    lookup = rng.choice(("Rate Card", "Reference Map", "Site Controls"))
    summary, checks = "Period Review", "Reconciliation"
    build = rng.choice(("Detail Calc", "Working Schedule", "Rollup Detail")) if level else summary
    extras = (0, 1 + index % 2, 3 + index % 2)[level]
    limit = max(10, round(oracle(records, rates, 0, mode, affected, 0)[0] * 0.92))
    edits = {
        "quantity": op(raw, f"F{target}", record[4] + (2 if mode == "shortfall" else 9)),
        "rate": op(lookup, f"C{6+keys.index(key)}", rates[key] + 3),
        "limit": op(lookup, "F6", limit + 15),
        "repair": op(build, f"I{target}", detail_formula(mode, target), True),
        "fill": op(build, f"I{target}", detail_formula(mode, target), True),
    }
    edit = edits[task]
    instructions = {
        "quantity": f"In {raw}, update {quantity.lower()} for record {record[0]} to {edit['value']}. Preserve the existing calculation and reports.",
        "rate": f"In {lookup}, change {factor.lower()} for code {key} to {edit['value']}. Keep the existing reference logic.",
        "limit": f"Set the review limit in {lookup} to {edit['value']}. Keep the headroom formula live.",
        "repair": f"Repair the {unit.lower()} formula for {record[0]} on {build}. Follow the surrounding rows, including the Posted and override rules.",
        "fill": f"Fill the missing {unit.lower()} formula for {record[0]} on {build}. Follow the surrounding rows, including the Posted and override rules.",
    }
    final_records, final_rates, final_limit = deepcopy(records), rates.copy(), limit
    if task == "quantity":
        final_records[affected][4] = edit["value"]
    elif task == "rate":
        final_rates[key] = edit["value"]
    elif task == "limit":
        final_limit = edit["value"]
    before = oracle(records, rates, limit, mode, affected, extras, fault=task)
    after = oracle(final_records, final_rates, final_limit, mode, affected, extras)
    if before == after:
        raise ValueError(f"Task has no observed effect for case {index}")

    source_tab = tab(raw, f"{domain} activity", [block(header, [
        ["Record ID", "Period", "Business Date", "Site Code", quantity, "Status", "Override", "Notes"], *records
    ])], lastRow=last, dateBand=f"D{first}:D{last}", editable=f"F{first}:F{last}",
        panes=header if "freeze_or_split" in options else None,
        table=f"B{header}:I{last}" if "table" in options else None,
        validation=f"G{first}:G{last}" if "validation" in options else None)
    reference = tab(lookup, f"{domain} controls", [
        block(5, [["Site Code", factor], *rates.items()])
    ], cells={"E5": "Review limit", "F6": limit}, editable="F6")
    review = 6 if level else last + 4
    report = tab(summary, f"{domain} period review", [
        block(review, [["Period", unit, "Posted records"], *[[p, None, None] for p in (1, 2, 3)],
                        ["Total", None, None], ["Headroom", None, None]]),
    ], lastRow=max(16, review+5), bands=[f"C{review+1}:C{review+5}"],
        chart=f"B{review}:C{review+3}" if "chart" in options else None,
        highlight=f"C{review+5}" if "conditional_format" in options else None,
        merge="B4:D4" if "merges" in options else None, wideLabel=True)
    if report["merge"]:
        report["cells"] = {"B4": "Quarterly activity by reporting period"}
    detail = tab(build, f"{domain} calculation", [], lastRow=last) if level else report
    detail["grids"].insert(0, block(header, [["Record ID", "Period", "Site Code", quantity, factor, "Status", "Override (-1 = blank)", unit]]))
    lines = []
    for r in range(first, last+1):
        refs = [f"={ref(raw)}{c}{r}" for c in "BCEF"]
        rate = f'=INDEX({ref(lookup)}$C$6:$C$8,MATCH(D{r},{ref(lookup)}$B$6:$B$8,0))'
        override = f'=IF(COUNT({ref(raw)}H{r})=0,-1,{ref(raw)}H{r})'
        amount = detail_formula(mode, r)
        if r == target:
            amount = {"repair": "=-1", "fill": None}.get(task, amount)
        lines.append([*refs, rate, f"={ref(raw)}G{r}", override, amount])
    detail["formulas"] = [fr(f"B{first}:I{last}", lines)]
    b = ref(build) if level else ""
    amount_range, period_range, status_range = (
        b + "$" + c + "$" + str(first) + ":$" + c + "$" + str(last) for c in "ICG"
    )
    limit_ref = "ReviewLimit" if "defined_name" in options else ref(lookup) + "F6"
    report.setdefault("formulas", []).append(fr(f"C{review+1}:D{review+5}", [
        *[[f"=SUMIFS({amount_range},{period_range},B{r})",
           f'=COUNTIFS({period_range},B{r},{status_range},"Posted")'] for r in range(review+1, review+4)],
        [f"=SUM(C{review+1}:C{review+3})", f"=SUM(D{review+1}:D{review+3})"],
        [f"={limit_ref}-C{review+4}", None],
    ]))
    tabs = [report] + ([detail] if level else []) + [source_tab, reference]
    targets = [(summary, f"C{review+4}"), (summary, f"D{review+4}"), (summary, f"C{review+5}"),
               (build, f"I{target}"), *((summary, f"C{review+p}") for p in (1, 2, 3))]
    if extras:
        tabs.append(tab(checks, f"{domain} reconciliation", [block(5, [
            ["Reconciliation", "Difference"], ["Detail vs report", None], ["Posted count vs report", None],
        ])], wideLabel=True, formulas=[fr("C6:C7", [
            [f"=ROUND(SUM({ref(build)}I{first}:I{last})-{ref(summary)}C{review+4},2)"],
            [f'=COUNTIF({ref(raw)}G{first}:G{last},"Posted")-{ref(summary)}D{review+4}'],
        ])]))
        targets += [(checks, c) for c in ("C6", "C7")]
    for p in range(1, extras):
        name = f"Period {p} Detail"
        tabs.append(tab(name, f"{domain} period {p} detail", [block(5, [
            ["Metric", "Period value"], [unit, None], ["Posted records", None], ["Review limit", None],
        ])], formulas=[fr("C6:C8", [
            [f"={ref(summary)}C{review+p}"], [f"={ref(summary)}D{review+p}"], [f"={ref(lookup)}F6"],
        ])]))
        targets += [(name, c) for c in ("C6", "C7", "C8")]
    probes = []
    for name, value in (("valid zero override", 0), ("positive override", 131)):
        probe_records = deepcopy(final_records)
        probe_records[affected][6] = value
        probes.append({"name": name, "edits": [op(raw, f"H{target}", value)], "restore": [op(raw, f"H{target}", None)],
                       "expected": oracle(probe_records, final_rates, final_limit, mode, affected, extras)})
    return {
        "id": f"XLS-{index:03}", "domain": domain, "persona": persona, "task": task,
        "instruction": instructions[task], "source_id": source["id"], "seed": seed, "level": level, "target_mode": target_mode,
        "row_count": count, "chartTitle": unit + " by period",
        "sheets": tabs, "compact": not level, "definedName": {"sheet": lookup} if "defined_name" in options else None,
        "required": sorted(BASE | options), "preview": index in (1, 3, 4),
        "edit": edit, "outputs": [{"sheet": s, "address": c} for s, c in targets], "probes": probes,
        "expected_input": before, "expected_answer": after,
        "worked": {"record": record, "rate": rates[key], "limit": limit,
                   "formula": detail_formula(mode, target), "measurement": quantity, "result": unit, "mode": mode},
    }


def engine(mode, payload, out, work=None):
    work = work or out
    work.mkdir(parents=True, exist_ok=True)
    config = work / "payload.json"
    put_json(config, payload)
    subprocess.run(["node", str(ROOT / "workbook_engine.mjs"), mode, str(config), str(out), str(work)],
                   check=True, timeout=900, stdout=None if mode == "build" else subprocess.DEVNULL)


def build_batch(shard, items, out):
    work = out / ("engine-" + str(shard))
    engine("build", items, out, work)
    return json.loads((work / "engine.json").read_text(encoding="utf-8"))


def equals(actual, expected):
    if isinstance(actual, (int, float)) and not isinstance(actual, bool) and isinstance(expected, (int, float)):
        return math.isclose(expected, actual, rel_tol=1e-10, abs_tol=1e-7)
    return type(actual) is type(expected) and actual == expected


def compare(observed, expected, label, missing_is_zero=False):
    failures = []
    for i, (row, value) in enumerate(zip(observed, expected, strict=True)):
        actual = row["value"]
        if missing_is_zero and i == 3 and actual is None:
            actual = 0
        if not equals(actual, value):
            failures.append(f"{label}: {row['sheet']}!{row['address']} expected {value!r}, obtained {actual!r}")
    return failures


def engine_failures(receipt, item, baseline=False):
    expected = item["expected_input" if baseline else "expected_answer"]
    missing = baseline and item["task"] == "fill"
    failures = compare(receipt["values"], expected, "recalculation", missing)
    failures += compare(receipt["recovered"], expected, "restored", missing)
    if not baseline:
        for probe, observed in zip(item["probes"], receipt["probes"], strict=True):
            failures += compare(observed, probe["expected"], probe["name"])
        for cell in receipt["values"]:
            if not (isinstance(cell.get("formula"), str) and cell["formula"].startswith("=")):
                failures.append(f"{cell['sheet']}!{cell['address']} must remain a formula")
    return failures


def cell_signature(sheet):
    return {(c.row, c.column): (c.data_type, c.value, c._style)
            for row in sheet.iter_rows() for c in row if c.value is not None or c.has_style}


def chart_signature(chart):
    root = chart._write()
    for node in root.iter():
        for child in list(node):
            if str(child.tag).split("}")[-1] in {"numCache", "strCache", "multiLvlStrCache"}:
                node.remove(child)
    return tostring(root), tostring(chart.anchor.to_tree())


def sheet_signature(sheet):
    return (
        sheet.sheet_state, str(sheet.freeze_panes), str(sheet.merged_cells),
        str(sheet.data_validations), tostring(sheet.auto_filter.to_tree()),
        [(str(k), str(v)) for k, v in sheet.column_dimensions.items()],
        [(str(k), str(v)) for k, v in sheet.row_dimensions.items()],
        [(n, str(sheet.tables[n])) for n in sheet.tables],
        [(str(r), tuple(str(x) for x in sheet.conditional_formatting[r])) for r in sheet.conditional_formatting],
        [chart_signature(chart) for chart in sheet._charts],
        str(sheet.sheet_view), str(sheet.protection),
    )


def package_failures(candidate, baseline, item):
    received, original = load_workbook(candidate), load_workbook(baseline)
    if received.sheetnames != original.sheetnames:
        return ["sheet names or order changed"]
    failures = []
    if str(received.defined_names) != str(original.defined_names):
        failures.append("defined names changed")
    edit = item["edit"]
    for ws in received:
        base = original[ws.title]
        actual, expected = cell_signature(ws), cell_signature(base)
        if sheet_signature(ws) != sheet_signature(base):
            failures.append(f"{ws.title}: worksheet features changed")
        if ws.title == edit["sheet"]:
            cell = ws[edit["address"]]
            if edit["formula"]:
                if cell.data_type != "f":
                    failures.append("edit cell must contain a formula")
            elif not equals(cell.value, edit["value"]):
                failures.append(f"edit cell expected {edit['value']!r}, obtained {cell.value!r}")
            key = (cell.row, cell.column)
            if actual.get(key, (None, None, None))[2] != expected.get(key, (None, None, None))[2]:
                failures.append("edit cell style changed")
            actual.pop(key, None)
            expected.pop(key, None)
        if actual != expected:
            changed = sum(actual.get(key) != expected.get(key) for key in actual.keys() | expected.keys())
            failures.append(f"{ws.title}: {changed} out-of-scope cell changes")
    return failures


def cached_failures(path, item, baseline):
    workbook = load_workbook(path, data_only=True)
    cells = [row | {"value": workbook[row["sheet"]][row["address"]].value} for row in item["outputs"]]
    failures = compare(cells, item["expected_input" if baseline else "expected_answer"], "saved cache",
                       baseline and item["task"] == "fill")
    for ws in workbook:
        errors = [c.coordinate for row in ws.iter_rows() for c in row if c.data_type == "e"]
        if errors:
            failures.append(f"{ws.title}: errors at {', '.join(errors[:5])}")
    return failures


def score(candidate, baseline, item):
    try:
        failures = package_failures(candidate, baseline, item)
        if failures:
            return {"case": item["id"], "result": "wrong", "failures": failures}
        with TemporaryDirectory() as temp:
            work = Path(temp)
            engine("verify", {"filename": str(candidate.resolve()), "item": item}, work)
            receipt = json.loads((work / "candidate-engine.json").read_text(encoding="utf-8"))
        failures = engine_failures(receipt, item)
        result = "pass" if not failures else "wrong"
    except (subprocess.CalledProcessError, BadZipFile, InvalidFileException, ValueError, KeyError, OSError, subprocess.TimeoutExpired) as exc:
        result, failures = "unreadable", [str(exc)]
    return {"case": item["id"], "result": result, "failures": failures}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--count", type=int, default=100)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--batch-size", type=int, default=0, help="Maximum cases per engine process; 0 uses one shard per worker")
    p.add_argument("--no-preview", action="store_true", help="Skip optional workbook image rendering")
    p.add_argument("--target-mode", choices=("first", "deep"), default="first")
    p.add_argument("--balance-tasks", action="store_true", help="Cycle each edit type through all three tab bands")
    p.add_argument("--seed", type=int, default=SEED)
    p.add_argument("--out", type=Path, default=ROOT / "outputs")
    p.add_argument("--manifest", type=Path, default=ROOT / "data/source_manifest.jsonl")
    p.add_argument("--candidate", type=Path)
    p.add_argument("--case", type=int)
    p.add_argument("--write-results", action="store_true")
    a = p.parse_args()
    if a.workers < 1 or a.batch_size < 0 or a.count < 1 or (a.case is not None and not 1 <= a.case <= a.count):
        p.error("invalid case or count")
    if a.candidate and not a.case:
        p.error("--candidate requires --case")
    if a.write_results and (a.case or a.count != 100 or a.seed != SEED or a.target_mode != "first" or a.balance_tasks):
        p.error("--write-results requires the full canonical 100-case run")
    out = a.out.resolve()
    items = [workbook_spec(i, level, src, a.seed, a.target_mode)
             for i, (level, src) in enumerate(pick_profiles(a.manifest, a.count, a.seed, a.balance_tasks), 1)]
    if a.no_preview:
        for item in items:
            item["preview"] = False
    if a.case:
        items = [items[a.case-1]]
    if a.candidate:
        item = items[0]
        verdict = score(a.candidate, out / "inputs" / (item["id"] + ".xlsx"), item)
        print(json.dumps(verdict, indent=2))
        return 0 if verdict["result"] == "pass" else 1
    for name in ("inputs", "answers"):
        (out / name).mkdir(parents=True, exist_ok=True)
    n = min(a.workers, len(items))
    batches = ([items[i:i+a.batch_size] for i in range(0, len(items), a.batch_size)]
               if a.batch_size else [items[j::n] for j in range(n)])
    with ThreadPoolExecutor(n) as workers:
        jobs = [workers.submit(build_batch, j, batch, out) for j, batch in enumerate(batches)]
        engine_rows = sorted((row for job in jobs for row in job.result()), key=lambda row: int(row["id"].split("-")[-1]))
    results, tasks = [], []
    for item, observed in zip(items, engine_rows, strict=True):
        case = item["id"]
        if case != observed["id"]:
            raise ValueError("Engine receipt IDs are out of order")
        baseline, golden = (out / name / f"{case}.xlsx" for name in ("inputs", "answers"))
        fp = profile(golden.read_bytes())
        failures = {
            "structure": [f"missing feature {f}" for f in sorted(set(item["required"]) - set(fp["features"]))],
            "python_oracle": engine_failures(observed["input"], item, baseline=True) +
                            compare(observed["answer"]["values"], item["expected_answer"], "answer"),
            "saved_cache": cached_failures(baseline, item, True) + cached_failures(golden, item, False),
            "recalculation_and_probes": engine_failures(observed["answer"], item),
            "preservation": package_failures(golden, baseline, item),
        }
        results.append({"id": case, "level": item["level"], "source_id": item["source_id"],
                        "domain": item["domain"], "task": item["task"], "features": fp["features"],
                        "worksheets": fp["worksheets"], "rows": item["row_count"], "formulas": fp["formulas"],
                        "input_sha256": sha256(baseline.read_bytes()).hexdigest(),
                        "answer_sha256": sha256(golden.read_bytes()).hexdigest(),
                        "failures": failures, "pass": not any(failures.values()),
                        "before_total": item["expected_input"][0], "after_total": item["expected_answer"][0],
                        "worked": item["worked"], "edit": item["edit"], "input_outputs": item["expected_input"],
                        "answer_outputs": item["expected_answer"]})
        tasks.append({key: item[key] for key in ("id", "domain", "persona", "task", "instruction", "level", "source_id", "seed", "target_mode")})
    put_json(out / "verification.json", results)
    put_json(out / "tasks.json", tasks)
    if a.write_results:
        put_json(ROOT / "data/synthetic_verification.json", results)
        put_json(ROOT / "data/edit_tasks.json", tasks)
    print(f"{sum(r['pass'] for r in results)}/{len(results)} workbook pairs passed", flush=True)
    for result in results:
        if not result["pass"]:
            print(result["id"], {k: v[:3] for k, v in result["failures"].items() if v})
    return 0 if all(r["pass"] for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
