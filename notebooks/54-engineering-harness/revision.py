"""Run paired reviews of a delivered engineering change order."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import math
from pathlib import Path

from jsonschema import Draft202012Validator

from harness import Collector, DATA, read_json, save_json
from revision_cases import build_cases, evaluate_case

STAGE = "mid-job-v1"
PACK_SIZES = {"components": 8, "assemblies": 4}
FILES = ("calculation.json", "memo.json")

def object_schema(**properties):
    return {"type": "object", "properties": properties, "required": list(properties),
            "additionalProperties": False}

ID = {"type": "string"}
NUMBER = {"type": ["number", "null"]}
OPTION = {"type": ["string", "null"]}
CHOICES = {"type": "string", "enum": ["select_option", "no_feasible_option", "request_input"]}

def bundle_schema(case):
    # These names repeat the model-visible brief and are fixed for the family.
    metric_marker = "Metrics (exact keys): "
    metric_names = case["initial_files"]["brief.txt"].split(metric_marker, 1)[1].split(".", 1)[0].split()
    common = {"revision": {"type": "string", "enum": ["R1", "R2"]}, "decision": CHOICES,
              "option": OPTION, "metrics": object_schema(**dict.fromkeys(metric_names, NUMBER))}
    return object_schema(
        calculation=object_schema(**common, sources=object_schema(**dict.fromkeys(
            ("release", "schedule", "method", "catalog"), ID)),
            eligible_options={"type": "array", "items": ID}),
        memo=object_schema(**common, withdraw_previous_option={"type": "boolean"},
                           explanation={"type": "string"}),
    )

def package_errors(bundle, schema):
    if bundle is None:
        return ["structured output missing"]
    errors = sorted(Draft202012Validator(schema).iter_errors(bundle), key=lambda err: list(err.path))
    return [f"{'.'.join(map(str, err.path)) or 'package'}: {err.message}" for err in errors]

def compare_metrics(actual, reference):
    return all(
        (actual[name] is None if expected is None else
         actual[name] is not None and math.isclose(actual[name], expected, rel_tol=5e-4, abs_tol=1e-6))
        for name, expected in reference.items()
    )

def inspect_files(directory, key, schema, withdrawal):
    try:
        calculation, memo = (read_json(directory / name) for name in FILES)
    except (OSError, ValueError):
        return {"status": "unreadable", "failed": ["missing or unreadable file"]}
    errors = package_errors({"calculation": calculation, "memo": memo}, schema)
    if errors:
        return {"status": "unreadable", "failed": errors}
    failed = []
    for field in ("revision", "decision", "option", "sources", "eligible_options"):
        if calculation[field] != key[field]:
            failed.append(f"calculation.{field}")
    if not compare_metrics(calculation["metrics"], key["metrics"]):
        failed.append("calculation.metrics")
    for field in ("revision", "decision", "option"):
        if memo[field] != key[field]:
            failed.append(f"memo.{field}")
    if not compare_metrics(memo["metrics"], key["metrics"]):
        failed.append("memo.metrics")
    if memo["withdraw_previous_option"] != withdrawal:
        failed.append("memo.withdraw_previous_option")
    if not memo["explanation"].strip():
        failed.append("memo.explanation")
    consistent = (all(memo[field] == calculation[field] for field in ("revision", "decision", "option"))
                  and compare_metrics(memo["metrics"], calculation["metrics"]))
    if not consistent:
        failed.append("cross-file consistency")
    return {"status": "wrong" if failed else "correct", "failed": failed}

def package_from_key(key, withdrawal):
    common = {name: key[name] for name in ("revision", "decision", "option", "metrics")}
    return {"calculation": {**common, "sources": key["sources"], "eligible_options": key["eligible_options"]},
            "memo": {**common, "withdraw_previous_option": withdrawal,
                     "explanation": "Recomputed the disposition under the effective issue."}}

def save_bundle(directory, bundle):
    for name in FILES:
        save_json(directory / name, bundle[name.removesuffix(".json")])

def phase_prompt(files, previous=None, verification=None):
    instructions = (
        "Complete the fictional engineering design release using the named project documents. "
        "Return both calculation and memo using the requested structured response. "
        "Repeat the three final metrics faithfully in both files. When selecting an option, keep "
        "at least six significant digits. Include all eligible options sorted alphabetically. "
        "Use a nonempty memo explanation. If there is no previous issued option, report "
        "withdraw_previous_option=false. Otherwise set it true when your new disposition removes or "
        "replaces the actual previous issued option, and explain the change."
    )
    result = [instructions, "PROJECT FILES"]
    result.extend(f"--- {filename} ---\n{text}" for filename, text in files.items())
    if previous is not None:
        result.append("A signed change order arrived after your original files were issued. "
                      "Rework both files from the newly effective documents. The prior files follow.")
        result.append(json.dumps(previous, ensure_ascii=False))
    if verification is not None:
        result.append("Independent deterministic review of the now-effective project files:\n"
                      + json.dumps(verification, ensure_ascii=False))
    return "\n\n".join(result)

def actual_withdrawal(previous_option, current_option):
    return previous_option is not None and previous_option != current_option

def collect_package(case, step, prompt, schema, key, prior_option, collector):
    row = collector.call(case, f"{STAGE}-{step}", prompt, schema=schema)
    response = row["response"] or {}
    package = response.get("structured_output") if not row["error"] else None
    errors = package_errors(package, schema)
    directory = DATA / "revision_runs" / case["id"] / step
    if errors:
        verdict = {"status": "unreadable", "failed": errors}
    else:
        save_bundle(directory, package)
        withdrawal = actual_withdrawal(prior_option, key["option"])
        verdict = inspect_files(directory, key, schema, withdrawal)
    return {
        "id": case["id"], "family": case["family"], "arm": step, "cache_key": row["key"],
        "elapsed_s": row["elapsed_s"], "transport_error": row["error"],
        "turns": response.get("num_turns"), "accepted_files": not errors,
        "artifact_dir": directory.as_posix() if not errors else None,
        **verdict,
    }

def revision_case(case, collector):
    schema = bundle_schema(case)
    initial = collect_package(case, "initial", phase_prompt(case["initial_files"]),
                              schema, case["initial"], None, collector)
    previous = {"calculation": None, "memo": None}
    if initial["artifact_dir"]:
        directory = Path(initial["artifact_dir"])
        previous = {name.removesuffix(".json"): read_json(directory / name) for name in FILES}
    prior_option = (previous["calculation"] or {}).get("option")
    revised_files = case["initial_files"] | case["revision_files"]
    # This verifier receives only the public documents and the recorded prior option.
    if case["id"].startswith("assembly-"):
        from revision_assemblies import evaluate_assembly
        check = evaluate_assembly(case["id"], revised_files)
    else:
        check = evaluate_case(case["id"], revised_files)
    check["expected_withdrawn"] = actual_withdrawal(prior_option, check["option"])
    plain = collect_package(case, "plain", phase_prompt(revised_files, previous),
                            schema, case["revised"], prior_option, collector)
    verified = collect_package(case, "verified", phase_prompt(revised_files, previous, check),
                               schema, case["revised"], prior_option, collector)
    return [initial, plain, verified]

def revision_controls(cases):
    # Exercising the scorer catches missing, stale, contradictory, and invalid files.
    import tempfile

    controls = []
    for case in cases:
        schema = bundle_schema(case)
        key = case["revised"]
        previous = case["initial"]["option"]
        withdrawal = actual_withdrawal(previous, key["option"])
        with tempfile.TemporaryDirectory() as path:
            folder = Path(path)
            bundle = package_from_key(key, withdrawal)
            save_bundle(folder, bundle)
            checks = {"gold": inspect_files(folder, key, schema, withdrawal)["status"]}
            stale = package_from_key(case["initial"], False)
            save_json(folder / "memo.json", stale["memo"])
            checks["stale_memo"] = inspect_files(folder, key, schema, withdrawal)["status"]
            save_json(folder / "memo.json", {"revision": "R2"})
            checks["bad_schema"] = inspect_files(folder, key, schema, withdrawal)["status"]
            (folder / "memo.json").unlink()
            checks["missing_memo"] = inspect_files(folder, key, schema, withdrawal)["status"]
        assert checks == {"gold": "correct", "stale_memo": "wrong",
                          "bad_schema": "unreadable", "missing_memo": "unreadable"}
        controls.append({"id": case["id"], **checks})
    return controls

def run_revision(cases, live=False, workers=1, progress=False):
    collector = Collector(live=live)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        tasks = {pool.submit(revision_case, case, collector): case["id"] for case in cases}
        results = {}
        for task in as_completed(tasks):
            case_id = tasks[task]
            results[case_id] = task.result()
            if progress:
                print(f"{len(results)}/{len(cases)} {case_id}", flush=True)
    return [row for case in cases for row in results[case["id"]]]

def revision_cli():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--workers", type=int, default=1, choices=range(1, 5))
    parser.add_argument("--pack", choices=tuple(PACK_SIZES), default="components")
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    cap = PACK_SIZES[args.pack]
    limit = args.limit if args.limit is not None else cap
    if limit < 1 or limit > cap:
        parser.error(f"--limit must be between 1 and {cap} for {args.pack}")
    prefix = "revision" if args.pack == "components" else "assembly"
    case_path = DATA / f"{prefix}_cases.json"
    if args.live and not case_path.exists():
        if args.pack == "assemblies":
            from revision_assemblies import build_assembly_cases
            save_json(case_path, build_assembly_cases())
        else:
            save_json(case_path, build_cases())
    cases = read_json(case_path)[:limit]
    controls = revision_controls(cases)
    rows = run_revision(cases, live=args.live, workers=args.workers, progress=True)
    suffix = "" if limit == cap else f"_first_{limit}"
    save_json(DATA / f"{prefix}_results{suffix}.json", rows)
    save_json(DATA / f"{prefix}_controls{suffix}.json", controls)
    print(f"{len(rows)} scored packages and {len(controls) * 4} controlled file checks.")

if __name__ == "__main__":
    revision_cli()
