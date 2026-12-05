"""Equal-budget direct and solver-assisted CAD revisions with smaller models."""
import argparse
from concurrent.futures import ThreadPoolExecutor

from cad import (
    DATA, Collector, cad_prompt, cad_schema, grade_cad, materialize_cad_result,
    read_cad_bundle, read_json, save_json, write_cad_bundle,
)
from cad_cases import evaluate_cad
from cad_networks import evaluate_network
from codex_cad import CODEX_MODELS, CodexCollector

SMALL_MODELS = {
    "haiku55": "claude-haiku-5-5",
    "haiku45": "claude-haiku-4-5-20251001",
}
N_CASES = 9
SMALL_STAGE = "small-model-cad-v1"

def candidate_bundle(key, prior=None):
    choice = {field: key[field] for field in ("revision", "option")}
    reported = {**choice, **{field: key[field] for field in ("decision", "metrics")}}
    withdrawal = prior is not None and prior != key["option"]
    evidence = ", ".join(key["sources"].values())
    status = (f"Withdraw {prior} and issue {key['option']}." if withdrawal
              else f"Issue {key['option']}.")
    return {
        "drawing": {**choice, "routes": key["routes"], "keepouts": key["keepouts"]},
        "calculation": {**reported, "sources": key["sources"]},
        "memo": {**reported, "withdraw_previous_option": withdrawal,
                 "explanation": f"{status} Recomputed from the governing project sources: {evidence}."},
    }

def load_small_cases():
    return [case for prefix in ("cad", "cad_network")
            for case in read_json(DATA / f"{prefix}_cases.json")]

def prepare_small_case(case):
    schema = cad_schema(case)
    root = DATA / "small_cad_runs" / case["id"]
    initial = root / "issued"
    write_cad_bundle(initial, candidate_bundle(case["initial"]), case["plan_unit"])
    previous = read_cad_bundle(initial, case["plan_unit"])
    prior = previous["calculation"]["option"]
    public = case["initial_files"] | case["revision_files"]
    solve = evaluate_network if case["id"].startswith("cad-net-") else evaluate_cad
    checked = solve(case["id"], public)
    deterministic = root / "solver_only"
    write_cad_bundle(deterministic, candidate_bundle(checked, prior), case["plan_unit"])
    verdict = grade_cad(deterministic, case["revised"], schema, prior, case["plan_unit"])
    control = {"id": case["id"], "model": None, "arm": "solver_only",
               "artifact_dir": deterministic.as_posix(), **verdict}
    return schema, public, previous, prior, checked, control

def small_case(case, prepared, label, collector):
    schema, public, previous, prior, checked, _ = prepared
    root = DATA / "small_cad_runs" / case["id"] / label
    rows = []
    for arm, evidence in (("direct", None), ("harness", checked)):
        prompt = cad_prompt(public, previous, evidence)
        row = collector.call(case, f"{SMALL_STAGE}-{arm}", prompt, schema=schema)
        metadata = (row["response"] or {}).get("modelUsage", {})
        if not row["error"] and collector.model not in metadata:
            row = {**row, "error": "The CLI did not confirm the requested model"}
        grade = materialize_cad_result(case, arm, row, case["revised"], schema, prior, root / arm)
        rows.append({**grade, "model": collector.model, "model_label": label})
    return rows

def run_small(cases, models, live=False, workers=1):
    collectors = {label: (CodexCollector(live=live, model=CODEX_MODELS[label]) if label in CODEX_MODELS
                          else Collector(live=live, model=SMALL_MODELS[label])) for label in models}
    prepared = {case["id"]: prepare_small_case(case) for case in cases}
    def run(job):
        case, model = job
        results = small_case(case, prepared[case["id"]], model, collectors[model])
        print(case["id"], model, *(row["status"] for row in results), flush=True)
        return results
    jobs = [(case, model) for case in cases for model in models]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        rows = [row for pair in pool.map(run, jobs) for row in pair]
    return rows, [prepared[case["id"]][-1] for case in cases]

def small_cli():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--backend", choices=("anthropic", "openai"), default="anthropic")
    parser.add_argument("--models", nargs="+", choices=tuple(SMALL_MODELS | CODEX_MODELS))
    parser.add_argument("--workers", type=int, default=1, choices=range(1, 7))
    parser.add_argument("--limit", type=int, default=N_CASES, choices=range(1, N_CASES + 1))
    args = parser.parse_args()
    available = SMALL_MODELS if args.backend == "anthropic" else CODEX_MODELS
    models = list(dict.fromkeys(args.models or available))
    if not set(models) <= available.keys():
        parser.error("--models must use the chosen backend")
    cases = load_small_cases()[:args.limit]
    rows, control = run_small(cases, models, args.live, args.workers)
    prefix = "small_cad" if args.backend == "anthropic" else "codex_cad_chatgpt"
    suffix = "" if args.limit == N_CASES and models == list(available) else (
        f"_first_{args.limit}_{'_'.join(models)}")
    save_json(DATA / f"{prefix}_results{suffix}.json", rows)
    save_json(DATA / f"{prefix}_solver{suffix}.json", control)
    print(f"{len(rows)} model packages and {len(control)} no-model packages graded.")
    print("Incremental subscription spend unavailable.")

if __name__ == "__main__":
    small_cli()
