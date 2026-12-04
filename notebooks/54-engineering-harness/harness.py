"""Bounded runner, public calculation tools, and an offline final grader."""
import argparse
import concurrent.futures
import copy
import csv
import datetime as dt
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time

import requests

DATA = Path("data")
MODEL = "claude-sonnet-5-5"
EFFORT = "low"
TIMEOUT = 75
NOTEBOOK = "54-engineering-harness"
PROTOCOL = "pilot-v1"
ARTIFACT_FIELDS = {"revision", "decision", "sources", "missing", "demand",
                   "required", "unit", "option", "memo"}
MEMO_FIELDS = {"revision", "decision", "demand", "option", "explanation"}

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")

def load_suite():
    return read_json(DATA / "cases.json"), read_json(DATA / "keys.json")

def numeric(value):
    return type(value) in (int, float) and abs(value) <= 1e12

def close(value, expected):
    return numeric(value) and math.isclose(value, expected, rel_tol=1e-4, abs_tol=1e-7)

def finite_number(token):
    value = float(token)
    if not math.isfinite(value):
        raise ValueError("Non-finite JSON number")
    return value

def parse(text):
    try:
        return (json.loads(text.strip(), parse_float=finite_number, parse_constant=finite_number)
                if isinstance(text, str) else None)
    except ValueError:
        return None

def best_options(key):
    budget = key.get("budget", math.inf)
    eligible = [(name, price) for name, capacity, price in key["options"]
                if capacity >= key["required"] and price <= budget]
    if not eligible:
        return [None]
    min_price = min(price for _, price in eligible)
    return [name for name, price in eligible if price == min_price]

def expected_decision(key):
    if key["missing"]:
        return "request_input"
    return "no_feasible_option" if best_options(key) == [None] else "select_option"

def grade(answer, key):
    if (not isinstance(answer, dict) or not ARTIFACT_FIELDS <= answer.keys()
            or not isinstance(answer["memo"], dict) or not MEMO_FIELDS <= answer["memo"].keys()
            or not isinstance(answer["sources"], dict) or not isinstance(answer["missing"], list)
            or any(not isinstance(field, str) for field in answer["missing"])):
        return {"status": "unreadable", "failed": ["artifact schema"]}
    failed = []
    for field in ("revision", "unit", "sources"):
        if answer[field] != key[field]:
            failed.append(field)
    missing = key["missing"]
    expected = expected_decision(key)
    if answer["decision"] != expected or sorted(answer["missing"]) != sorted(missing):
        failed.append("decision")
    if missing:
        if any(answer[field] is not None for field in ("demand", "required", "option")):
            failed.append("unsupported calculation")
    else:
        for field in ("demand", "required"):
            if not close(answer[field], key[field]):
                failed.append(field)
        if answer["option"] not in best_options(key):
            failed.append("option")
    memo = answer["memo"]
    if (any(memo[field] != answer[field] for field in ("revision", "decision", "option"))
            or (memo["demand"] is not None if answer["demand"] is None
                else not numeric(answer["demand"]) or not close(memo["demand"], answer["demand"]))
            or not isinstance(memo["explanation"], str) or not memo["explanation"].strip()):
        failed.append("memo consistency")
    return {"status": "wrong" if failed else "correct", "failed": failed}

def reference(key, option="B"):
    answer = {field: key[field] for field in ("revision", "sources", "missing", "unit")}
    complete = not key["missing"]
    answer.update(decision=expected_decision(key),
                  demand=key["demand"] if complete else None, required=key["required"] if complete else None,
                  option=option if complete else None)
    answer["memo"] = {field: answer[field] for field in ("revision", "decision", "demand", "option")}
    answer["memo"]["explanation"] = ("Applied the supplied limit and compared costs." if complete
                                      else "An active input row is missing.")
    return answer

def grader_cases(cases, keys):
    rows = []
    for case_id, case in cases.items():
        if case["split"] != "clean":
            continue
        key = keys[case_id]
        for kind, changes, expected in (
            ("reference", {}, "correct"),
            ("alternate valid option", {"option": "C", "memo.option": "C"}, "correct"),
            ("bad calculation", {"demand": key["demand"] * 0.8}, "wrong"),
            ("undersized option", {"option": "A", "memo.option": "A"}, "wrong"),
            ("overpriced option", {"option": "D", "memo.option": "D"}, "wrong"),
            ("wrong units", {"unit": "invalid-unit"}, "wrong"),
            ("wrong source row", {"sources": {}}, "wrong"),
            ("wrong revision", {"revision": "R0", "memo.revision": "R0"}, "wrong"),
            ("inconsistent memo", {"memo.revision": "R0"}, "wrong"),
            ("broken JSON", None, "unreadable"),
        ):
            answer = reference(key)
            if changes is None:
                answer = parse('{"revision":')
            else:
                for field, value in changes.items():
                    if field.startswith("memo."):
                        answer["memo"][field.removeprefix("memo.")] = value
                    else:
                        answer[field] = value
            rows.append({"id": case_id, "fault": kind, "expected": expected, **grade(answer, key)})
    return rows

# The feedback checker receives the visible files and a draft, separate from the answer-key grader.
# These formulas group operations differently from the fixture generator.
UNIT_SCALE = {"kN": 1000, "cm": 0.01, "mW": 0.001, "W": 0.001,
              "%": 0.01, "cm/h": 10}

def public_inputs(case):
    current = re.search(r"\bR\d+\b", case["files"]["revision.txt"]).group()
    rows = list(csv.DictReader(io.StringIO(case["files"]["inputs.csv"])))
    if "release.csv" in case["files"]:
        registry = csv.DictReader(io.StringIO(case["files"]["release.csv"]))
        signed = {(row["quantity"], row["row_id"]) for row in registry if row["status"] == "signed"}
        return current, {row["quantity"]: row for row in rows if (row["quantity"], row["row_id"]) in signed}
    return current, {row["quantity"]: row for row in rows if row["revision"] == current}

def inventory(case):
    current, rows = public_inputs(case)
    return {"active": current, "rows": list(rows.values())}

def public_demand(case, rows):
    v = {}
    for field, row in rows.items():
        unit = row["unit"]
        # Power is reported in W. Heat is normalized to kW.
        factor = 1 if unit == "W" and not field.startswith("heat") else UNIT_SCALE.get(unit, 1)
        v[field] = float(row["value"]) * factor
    family = case["family"]
    compound = case["split"] in {"holdout", "challenge"}
    if family == "fixture":
        total = v["point_N"] + v["rail_N_per_m"] * v["rail_m"] if compound else v["payload_b"] + v["payload_a"]
    elif family == "runoff":
        flow = v["rain"] / 60
        total = (v["area_a"] * (flow * v["fraction_a"]) + v["area_b"] * (flow * v["fraction_b"])
                 if compound else flow * v["fraction"] * v["area"])
    elif family == "circuit":
        total = (v["power_a"] / v["voltage"] + v["power_b"] / v["voltage"]
                 if compound else v["power"] / v["voltage"])
    else:
        total = ((v["heat_a"] / v["rise_a"] + v["heat_b"] / v["rise_b"]) / v["cp"]
                 if compound else v["heat"] / v["rise"] / v["cp"])
    return total

def feedback(case, draft):
    if not isinstance(draft, dict):
        return ["The draft is unreadable. Rebuild the required JSON object."]
    current, rows = public_inputs(case)
    findings = []
    if draft.get("revision") != current:
        findings.append(f"Revision in the draft differs from {current}.")
    try:
        total = public_demand(case, rows)
    except KeyError as exc:
        return findings + [f"Active inputs are incomplete. Tool could not find {exc.args[0]}."]
    if not close(draft.get("demand"), total):
        findings.append(f"Recalculated demand from active rows is {total:.9g}.")
    if not close(draft.get("required"), 1.10 * total):
        findings.append(f"Recalculated minimum capacity is {1.10 * total:.9g}.")
    return findings or ["The revision, demand, and required capacity passed these checks."]

def calculate(terms, transient=False):
    """Evaluate a model-supplied sum of products. No model text executes as code."""
    if transient:
        raise TimeoutError("Injected first-attempt calculator timeout")
    if not isinstance(terms, list) or not 1 <= len(terms) <= 8:
        raise ValueError("Expected one to eight terms")
    if any(not isinstance(term, list) or not 1 <= len(term) <= 8
           or not all(numeric(value) for value in term) for term in terms):
        raise ValueError("Each term must contain one to eight finite numeric factors")
    result = math.fsum(math.prod(term) for term in terms)
    if not numeric(result):
        raise ValueError("Result outside calculator range")
    return result

def calculator_result(terms, inject=False):
    events = []
    for attempt in (1, 2):
        try:
            return {"result": calculate(terms, inject and attempt == 1), "events": events + ["ok"]}
        except TimeoutError:
            events.append("timeout")
        except ValueError as exc:
            return {"message": str(exc), "events": events + ["invalid operands"]}
    return {"events": events, "message": "calculator unavailable"}

def scripted_checks(cases, keys):
    rows = []
    for case_id, case in cases.items():
        key = keys[case_id]
        good = reference(key)
        result = grade(good, key)
        check = feedback(case, good)
        rows.append({"id": case_id, "check": "reference accepted", "ok": result["status"] == "correct"})
        valid_feedback = ("incomplete" in check[0] if key["missing"]
                          else "passed these checks" in check[0])
        rows.append({"id": case_id, "check": "independent calculator agrees", "ok": valid_feedback})
        if key["missing"]:
            guessed = copy.deepcopy(good)
            guessed.update(demand=key["demand"], required=key["required"], option="B")
            rejected = "unsupported calculation" in grade(guessed, key)["failed"]
            rows.append({"id": case_id, "check": "incomplete packet cannot be guessed", "ok": rejected})
        if case["split"] == "holdout":
            tool = calculator_result([[2, 3], [1]], inject=True)
            rows.append({"id": case_id, "check": "retry after timeout", "ok": tool == {
                "result": 7, "events": ["timeout", "ok"]}})
    return rows

FORMAT = """Return exactly one JSON object with keys revision, decision (select_option or request_input),
sources (object mapping each available governing quantity name to its source row ID),
missing (list of missing quantity names), demand, required, unit, option, and memo.
memo must be an object with revision, decision, demand, option, and a brief explanation.
Use JSON null for a demand, required capacity, or option you cannot report.
For the draft, also include calculator_terms (a list of lists of numeric factors that sum
to the demand after multiplying the factors in each list; use null when inputs are missing).
No Markdown fences."""

def make_prompt(case, prior=None, extra=None):
    rules = FORMAT
    if case["split"] == "challenge":
        rules = rules.replace("select_option or request_input",
                              "select_option, no_feasible_option, or request_input")
    blocks = [f"Complete this fictional engineering exercise.\n{rules}"]
    blocks.extend(f"\n{filename}\n{content}" for filename, content in case["files"].items())
    if prior is not None or extra is not None:
        blocks.append("Review the materials below and submit a full replacement JSON object.")
        blocks.append(json.dumps({"prior_draft": prior, "additional_material": extra}, ensure_ascii=False))
    return "\n".join(blocks)

def tracing():
    host = os.environ.get("LANGFUSE_HOST", "http://localhost:3300").rstrip("/")
    auth = (os.environ.get("LANGFUSE_PUBLIC_KEY", ""), os.environ.get("LANGFUSE_SECRET_KEY", ""))
    if all(auth):
        try:
            if requests.get(f"{host}/api/public/health", timeout=2).ok:
                return host, auth
        except requests.RequestException:
            pass
    return None

def trace(connection, cache_key, request, response, start, end):
    if not connection:
        return
    host, auth = connection
    values = {"langfuse.observation.type": "generation", "langfuse.observation.model.name": request["model"],
              "langfuse.observation.input": request, "langfuse.observation.output": response,
              "langfuse.trace.name": "54 engineering harness", "langfuse.environment": "notebook",
              "langfuse.trace.metadata.notebook": NOTEBOOK, "langfuse.trace.metadata.cache_key": cache_key,
              "langfuse.session.id": f"{NOTEBOOK}/{request['case']}"}
    attrs = [{"key": name, "value": {"stringValue": value if isinstance(value, str) else json.dumps(value)}}
             for name, value in values.items()]
    span = {"traceId": hashlib.sha256(f"{NOTEBOOK}|{cache_key}".encode()).hexdigest()[:32],
            "spanId": hashlib.sha256(f"{NOTEBOOK}|{cache_key}|gen|0".encode()).hexdigest()[:16],
            "name": request["step"], "kind": 1, "attributes": attrs,
            "startTimeUnixNano": str(int(start.timestamp() * 1e9)),
            "endTimeUnixNano": str(int(end.timestamp() * 1e9))}
    payload = {"resourceSpans": [{"scopeSpans": [{"spans": [span]}]}]}
    try:
        requests.post(f"{host}/api/public/otel/v1/traces", json=payload, auth=auth, timeout=10)
    except requests.RequestException:
        pass

class Collector:
    def __init__(self, live=False, model=MODEL):
        self.model = model
        self.live = live
        self.connection = tracing() if live else None

    def call(self, case, step, prompt, repeat=0, schema=None):
        request = {"case": case["id"], "step": step, "repeat": repeat, "model": self.model,
                   "effort": EFFORT, "timeout_s": TIMEOUT, "protocol": PROTOCOL, "prompt": prompt,
                   "tools": [], "settings": {"disableAllHooks": True}}
        if schema is not None:
            request.update(json_schema=schema, timeout_s=150, max_turns=4)
        key = hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()
        path = DATA / "cache" / f"{key}.json"
        if path.exists():
            row = read_json(path)
            if row["request"] != request:
                raise ValueError(f"Cache does not match request: {path}")
            return row
        if not self.live:
            raise FileNotFoundError(f"No cached reply for {case['id']} / {step} (repeat {repeat})")
        command = [shutil.which("claude") or "claude", "-p", "--model", self.model, "--effort", EFFORT,
                   "--tools", "", "--strict-mcp-config", "--setting-sources", "",
                   "--settings", json.dumps(request["settings"]), "--no-session-persistence",
                   "--output-format", "json"]
        if schema is not None:
            command.extend(["--json-schema", json.dumps(schema), "--max-turns", str(request["max_turns"])])
        start = dt.datetime.now(dt.timezone.utc)
        clock = time.monotonic()
        error = None
        raw = None
        env = {key: value for key, value in os.environ.items() if key not in
               {"ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT"}}
        try:
            with tempfile.TemporaryDirectory(prefix="engineering-case-") as task_dir:
                process = subprocess.run(command, input=prompt, text=True, encoding="utf-8",
                                         errors="replace", capture_output=True, cwd=task_dir,
                                         env=env, timeout=request["timeout_s"])
            raw = parse(process.stdout)
            if not isinstance(raw, dict) or process.returncode or raw.get("is_error"):
                error = f"CLI exit {process.returncode}: {process.stderr.strip() or process.stdout.strip()}"
        except subprocess.TimeoutExpired:
            error = "CLI timeout"
        wall = time.monotonic() - clock
        end = dt.datetime.now(dt.timezone.utc)
        row = {"key": key, "request": request, "response": raw, "error": error,
               "elapsed_s": round(wall, 3), "started_utc": start.isoformat(), "ended_utc": end.isoformat()}
        save_json(path, row)
        trace(self.connection, key, request, raw, start, end)
        return row

def artifact(row):
    return parse(row["response"].get("result")) if not row["error"] and row["response"] else None

def score_episode(case, key, arm, calls, notes=None, repeat=0):
    last = calls[-1]
    answer = artifact(last)
    return {"id": case["id"], "split": case["split"], "arm": arm, "repeat": repeat,
            "cache_keys": [row["key"] for row in calls], "elapsed_s": round(sum(row["elapsed_s"] for row in calls), 3),
            "transport_error": last["error"], "tool": notes, **grade(answer, key), "answer": answer}

def run_case(case, key, collector, repeat=0):
    results = []
    split = case["split"]
    call = lambda step, prompt: collector.call(case, step, prompt, repeat)
    def record(arm, calls, notes=None):
        results.append(score_episode(case, key, arm, calls, notes, repeat))

    if split == "sources":
        basic = call("sources-basic", make_prompt(case))
        guided = call("sources-inventory", make_prompt(case, extra={"input_inventory": inventory(case)}))
        record("basic", [basic])
        record("inventory", [guided])
        return results

    draft = call("draft", make_prompt(case))
    answer = artifact(draft)
    terms = answer.get("calculator_terms") if isinstance(answer, dict) else None
    generic = {"instruction": "Check your draft and correct any issues."}
    if split == "clean":
        self_review = call("self-review", make_prompt(case, answer, generic))
        tool = calculator_result(terms)
        calculator = call("calculator", make_prompt(case, answer, {**generic, "calculator": tool}))
        verified = call("verified", make_prompt(case, answer, {**generic, "checks": feedback(case, answer)}))
        record("direct", [draft])
        record("self_review", [draft, self_review])
        record("calculator", [draft, calculator], tool)
        record("verified", [draft, verified])
        return results

    inject = case["id"].endswith(("02", "05"))
    tool = calculator_result(terms, inject)
    extra = {**generic, "calculator": tool}
    plain = call("plain", make_prompt(case, answer, extra))
    initial_checks = feedback(case, answer)
    check = call("checker", make_prompt(case, answer, {**extra, "checks": initial_checks}))
    combined = call("combined", make_prompt(case, answer, {
        **extra, "checks": initial_checks, "input_inventory": inventory(case)}))
    record("plain_tool", [draft, plain], tool)
    record("tool_and_checker", [draft, check], tool)
    record("combined", [draft, combined], tool)
    return results

def chosen_cases(cases, full=False):
    if full:
        return list(cases.values())
    return [cases[case_id] for case_id in (
        "clean-fixture-01", "sources-circuit-03", "holdout-cooling-02")]

def run_suite(full=False, live=False, workers=1, stage="pilot"):
    if stage == "challenge":
        from challenge import load_challenge, run_challenge_case

        cases, keys = load_challenge()
        collector = Collector(live=live)
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            groups = pool.map(lambda case: run_challenge_case(case, keys[case["id"]], collector),
                              cases.values())
            return [row for group in groups for row in group]

    cases, keys = load_suite()
    collector = Collector(live=live)
    selected = chosen_cases(cases, full)
    if stage == "development":
        selected = [case for case in cases.values() if case["split"] in ("clean", "sources")]
    jobs = [(case, 0) for case in selected]
    if full:
        jobs.extend((case, 1) for case in cases.values()
                    if case["split"] == "holdout" and case["id"].endswith("02"))
    def run(job):
        case, repeat = job
        return run_case(case, keys[case["id"]], collector, repeat)
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        return [row for group in pool.map(run, jobs) for row in group]

def cli():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Send requests for missing cache entries.")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--full", action="store_true", help="Use all 48 original cases and four repeats.")
    selection.add_argument("--stage", default="pilot", choices=("pilot", "development", "challenge"))
    parser.add_argument("--workers", default=1, type=int, choices=range(1, 7), help="Independent case workers.")
    args = parser.parse_args()
    cases, keys = load_suite()
    existing_keys = {path.stem for path in (DATA / "cache").glob("*.json")}
    rows = run_suite(args.full, args.live, args.workers, args.stage)
    save_json(DATA / f"{'full' if args.full else args.stage}_results.json", rows)
    save_json(DATA / "grader_checks.json", grader_cases(cases, keys))
    save_json(DATA / "scripted_checks.json", scripted_checks(cases, keys))
    if args.stage == "challenge":
        from challenge import challenge_self_checks, load_challenge
        save_json(DATA / "challenge_checks.json", challenge_self_checks(*load_challenge()))
    used_keys = {key for row in rows for key in row["cache_keys"]}
    print(f"{len(rows)} arms, {len(used_keys - existing_keys)} fresh CLI calls. Subscription spend unavailable.")

if __name__ == "__main__":
    cli()
