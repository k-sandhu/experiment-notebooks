"""Compare direct CAD issuance with source validation and solver-owned output."""
import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from pathlib import Path

from cad import (DATA, cad_prompt, cad_schema, grade_cad, materialize_cad_result, read_cad_bundle,
                 read_json, save_json, write_cad_bundle)
from codex_cad import CODEX_MODELS, CodexCollector
from coupled_cases import ROLES, build_coupled_cases, coupled_solution, csv_rows, csv_text, digest
from professional_cad import INTAKE_SCHEMA, authority_prompt
from revision import package_errors
from small_cad import candidate_bundle

STAGE = "coupled-cad-v080"
CASE_PATH = DATA / "coupled_cad_cases.json"
RUN_DIR = DATA / "coupled_cad_runs"
N_CASES = 4

def authorized_names(authority):
    return {role: authority["records"][role]["name"] for role in ROLES}

def compile_approved(case_id, files, proposed, authority):
    if authority["project"] != case_id or authority["revision"] != "R2":
        raise ValueError("Issuer snapshot is for a different project or revision.")
    if json.loads(files["issuer-register.json"]) != authority:
        raise ValueError("Packet register differs from the issuer snapshot.")
    for role in ROLES:
        expected = authority["records"][role]
        if proposed[role] != expected["name"]:
            raise ValueError(f"{role} falls outside the approved scope.")
        if digest(files[proposed[role]]) != expected["sha256"]:
            raise ValueError(f"{role} content differs from the approved snapshot.")
    release = json.loads(files[proposed["release"]])
    if (release["project"], release["revision"], release["status"]) != (case_id, "R2", "approved"):
        raise ValueError("Selected release is not the approved project issue.")
    return coupled_solution(files, proposed)

def original_issue(case):
    folder = RUN_DIR / case["id"] / "issued"
    write_cad_bundle(folder, candidate_bundle(case["initial"]), case["plan_unit"])
    return read_cad_bundle(folder, case["plan_unit"])

def sandbox_checks(case):
    files = case["initial_files"] | case["revision_files"]
    authority = case["authority"]
    approved = authorized_names(authority)
    baseline = compile_approved(case["id"], files, approved, authority)
    assert baseline == case["revised"]
    older = case["initial"]["sources"]
    newer_plan = next(name for name in files if name.endswith("-plan-3.csv"))
    fake = deepcopy(authority)
    fake["records"]["plan"] = {"name": newer_plan, "sha256": digest(files[newer_plan])}
    samples = (
        ("stale_plan", files, {**approved, "plan": older["plan"]}),
        ("draft_plan", files, {**approved, "plan": newer_plan}),
        ("role_swap", files, {**approved, "plan": approved["catalog"], "catalog": approved["plan"]}),
        ("same_name_content_edit", {**files, approved["plan"]: files[approved["plan"]] + "\n"}, approved),
        ("changed_packet_register", {**files, "issuer-register.json": json.dumps(fake)},
         {**approved, "plan": newer_plan}),
    )
    outcomes = []
    for name, modified, picks in samples:
        try:
            compile_approved(case["id"], modified, picks, authority)
        except ValueError as error:
            outcomes.append({"trial": name, "blocked": True, "reason": str(error)})
        else:
            raise AssertionError(f"{case['id']} unexpectedly compiled {name}")

    # A new issuer-approved copy can constrain engineering more tightly. This
    # separately tests planning feasibility rather than attachment authorization.
    no_upgrade = dict(files)
    catalog = csv_rows(files[approved["catalog"]])
    changes = [{**row, "upgrade_gain": 0} for row in catalog]
    no_upgrade[approved["catalog"]] = csv_text(tuple(catalog[0]),
                                              [tuple(row.values()) for row in changes])
    try:
        counterfactual = coupled_solution(no_upgrade, approved)
    except ValueError:
        alternative = None
    else:
        alternative = counterfactual["metrics"]["installed_cost"]
    assert baseline["metrics"]["upgraded_edges"] == 1
    assert alternative is None or alternative > baseline["metrics"]["installed_cost"]
    return baseline, outcomes, alternative

def checks(case):
    baseline, gate, no_upgrade_cost = sandbox_checks(case)
    path = RUN_DIR / case["id"] / "issuer_only"
    write_cad_bundle(path, candidate_bundle(baseline, case["initial"]["option"]), case["plan_unit"])
    verdict = grade_cad(path, case["revised"], cad_schema(case), case["initial"]["option"], case["plan_unit"])
    assert verdict["status"] == "correct"
    return {"id": case["id"], **verdict, "artifact_dir": path.as_posix(),
            "blocked_controls": gate, "cost_without_upgrade": no_upgrade_cost}

def evaluate_pair(case, name, collector, previous):
    schema = cad_schema(case)
    files = case["initial_files"] | case["revision_files"]
    question = cad_prompt(files, previous)
    prior = previous["calculation"]["option"]
    expected = case["revised"]
    directory = RUN_DIR / case["id"] / name
    raw = collector.call(case, STAGE + "-direct", question, schema=schema)
    direct = materialize_cad_result(case, "direct", raw, expected, schema, prior, directory / "direct")
    direct["source_selection_correct"] = (
        read_json(Path(direct["artifact_dir"]) / "calculation.json")["sources"] == expected["sources"]
        if direct["artifact_dir"] else None
    )
    reply = collector.call(case, STAGE + "-bound-intake", authority_prompt(question), schema=INTAKE_SCHEMA)
    selection = (reply["response"] or {}).get("structured_output") if not reply["error"] else None
    schema_errors = package_errors(selection, INTAKE_SCHEMA)
    path = directory / "scope_bound"
    artifact = None
    if schema_errors:
        result = {"status": "unreadable", "failed": schema_errors}
    else:
        save_json(path / "intake.json", selection)
        try:
            proposal = compile_approved(case["id"], files, selection, case["authority"])
        except (ValueError, KeyError) as error:
            result = {"status": "wrong", "failed": [str(error)]}
        else:
            write_cad_bundle(path, candidate_bundle(proposal, prior), case["plan_unit"])
            result = grade_cad(path, expected, schema, prior, case["plan_unit"])
            artifact = path.as_posix()
    intake = {"id": case["id"], "arm": "scope_bound", "cache_key": reply["key"],
              "artifact_dir": artifact, "elapsed_s": reply["elapsed_s"], "error": reply["error"],
              "source_selection_correct": selection == expected["sources"] if selection else None,
              **result}
    return [{**r, "model": collector.model, "model_label": name} for r in (direct, intake)]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--workers", type=int, choices=range(1, 7), default=1)
    args = parser.parse_args()
    if args.live and not CASE_PATH.exists():
        save_json(CASE_PATH, build_coupled_cases())
    cases = read_json(CASE_PATH)[:N_CASES]
    controls = [checks(case) for case in cases]
    issued = {case["id"]: original_issue(case) for case in cases}
    collectors = {name: CodexCollector(live=args.live, model=model) for name, model in CODEX_MODELS.items()}
    def run(job):
        case, name = job
        pair = evaluate_pair(case, name, collectors[name], issued[case["id"]])
        print(case["id"], name, *(row["status"] for row in pair), flush=True)
        return pair
    jobs = [(case, name) for case in cases for name in collectors]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        results = [row for pair in pool.map(run, jobs) for row in pair]
    save_json(DATA / "coupled_cad_results.json", results)
    save_json(DATA / "coupled_cad_controls.json", controls)
    print(f"Graded {len(results)} model invocations and {len(controls)} issuer-only packages.")

if __name__ == "__main__":
    main()
