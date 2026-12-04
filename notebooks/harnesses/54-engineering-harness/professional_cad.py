"""Test a harness where the model identifies governing records and code owns the CAD issue."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from cad import (
    DATA, cad_prompt, cad_schema, grade_cad, materialize_cad_result,
    read_cad_bundle, read_json, save_json, write_cad_bundle,
)
from codex_cad import CODEX_MODELS, CodexCollector
from revision import ID, object_schema, package_errors
from small_cad import candidate_bundle

PACK_FILE = DATA / "professional_cad_cases.json"
INTAKE_SCHEMA = object_schema(**dict.fromkeys(("release", "plan", "method", "catalog"), ID))
N_PROFESSIONAL = 4
STAGE = "professional-cad-intake-v1"

def authority_prompt(direct_prompt):
    return (
        "Identify the governing records for this change order. "
        "Return exact identifiers or filenames for release, plan, method, and catalog. "
        "Read the approval and supersession messages carefully. "
        "A record can remain effective even if a later draft exists. "
        "The deterministic compiler will calculate the design, so submit only the four record selections."
        "\n\n"
        + direct_prompt.split("\n\n", 1)[1]
    )

def compile_intake(case_id, public_files, selection, solve):
    transmittal = public_files.get(selection["release"], "").splitlines()
    expected_header = f"Tabletop transmittal | {case_id} | R2"
    if (len(transmittal) < 2 or transmittal[0].strip() != expected_header
            or not transmittal[1].startswith("Approved / ")):
        raise ValueError("Select an explicitly approved R2 transmittal for this project.")
    return solve(case_id, public_files, selection)

def initial_package(case):
    directory = DATA / "professional_cad_runs" / case["id"] / "issued"
    write_cad_bundle(directory, candidate_bundle(case["initial"]), case["plan_unit"])
    prior = read_cad_bundle(directory, case["plan_unit"])
    return prior, prior["calculation"]["option"]

def run_professional_pair(case, prior, prior_option, name, collector, solve):
    schema = cad_schema(case)
    files = case["initial_files"] | case["revision_files"]
    prompt = cad_prompt(files, prior)
    path = DATA / "professional_cad_runs" / case["id"] / name
    key = case["revised"]
    direct = collector.call(case, STAGE + "-direct", prompt, schema=schema)
    direct_result = materialize_cad_result(case, "direct", direct, key, schema, prior_option, path / "direct")
    intake = collector.call(case, STAGE + "-intake", authority_prompt(prompt), schema=INTAKE_SCHEMA)
    selection = (intake["response"] or {}).get("structured_output") if not intake["error"] else None
    errors = package_errors(selection, INTAKE_SCHEMA)
    target = path / "solver_owned"
    artifact_dir = None
    if errors:
        assisted = {"status": "unreadable", "failed": errors}
    else:
        save_json(target / "intake.json", selection)
        try:
            proposal = compile_intake(case["id"], files, selection, solve)
        except (KeyError, ValueError) as error:
            assisted = {"status": "wrong", "failed": [f"release gate: {error}"]}
        else:
            write_cad_bundle(target, candidate_bundle(proposal, prior_option), case["plan_unit"])
            assisted = grade_cad(target, key, schema, prior_option, case["plan_unit"])
            artifact_dir = target.as_posix()
    records = (
        {**direct_result, "source_selection_correct": (
            read_json(Path(direct_result["artifact_dir"]) / "calculation.json")["sources"] == key["sources"]
            if direct_result["artifact_dir"] else None)},
        {"id": case["id"], "arm": "solver_owned", "cache_key": intake["key"],
         "error": intake["error"], "elapsed_s": intake["elapsed_s"], "artifact_dir": artifact_dir,
         "source_selection_correct": selection == key["sources"] if selection else None, **assisted},
    )
    return [{**row, "model": collector.model, "model_label": name} for row in records]

def load_professional_cases(live):
    if live and not PACK_FILE.exists():
        from professional_cases import build_professional_cases
        save_json(PACK_FILE, build_professional_cases())
    return read_json(PACK_FILE)

def controls(cases, solve):
    observed = []
    for case in cases:
        files = case["initial_files"] | case["revision_files"]
        approved = case["revised"]
        rebuilt = compile_intake(case["id"], files, approved["sources"], solve)
        assert rebuilt == approved, case["id"]
        path = DATA / "professional_cad_runs" / case["id"] / "reference_compiler"
        prior = case["initial"]["option"]
        write_cad_bundle(path, candidate_bundle(rebuilt, prior), case["plan_unit"])
        outcome = grade_cad(path, approved, cad_schema(case), prior, case["plan_unit"])
        assert outcome["status"] == "correct"
        observed.append({"id": case["id"], "artifact_dir": path.as_posix(), **outcome})
    return observed

def professional_cli():
    from professional_cases import solve_from_intake
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--workers", type=int, default=1, choices=range(1, 7))
    parser.add_argument("--limit", type=int, default=N_PROFESSIONAL, choices=range(1, N_PROFESSIONAL + 1))
    args = parser.parse_args()
    cases = load_professional_cases(args.live)[:args.limit]
    prior = {case["id"]: initial_package(case) for case in cases}
    controlled = controls(cases, solve_from_intake)
    collectors = {name: CodexCollector(live=args.live, model=model) for name, model in CODEX_MODELS.items()}
    def run(job):
        case, name = job
        rows = run_professional_pair(case, *prior[case["id"]], name, collectors[name], solve_from_intake)
        print(case["id"], name, *(row["status"] for row in rows), flush=True)
        return rows
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        rows = [row for pair in pool.map(run, [(case, name) for case in cases for name in collectors])
                for row in pair]
    suffix = "" if args.limit == N_PROFESSIONAL else f"_first_{args.limit}"
    save_json(DATA / f"professional_cad_results{suffix}.json", rows)
    save_json(DATA / f"professional_cad_controls{suffix}.json", controlled)
    print(f"{len(rows)} model cases and {len(controlled)} compiler controls graded.")

if __name__ == "__main__":
    professional_cli()
