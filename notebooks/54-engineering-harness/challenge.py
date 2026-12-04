"""Two matched reviews of an original challenge packet or deliberately flawed draft."""
import copy
import csv
import io

from harness import (
    DATA, artifact, calculator_result, close, feedback, grade, inventory, make_prompt,
    public_demand, public_inputs, read_json, reference, score_episode,
)

def load_challenge():
    return read_json(DATA / "challenge_cases.json"), read_json(DATA / "challenge_keys.json")

def challenge_checks(case, draft):
    findings = feedback(case, draft)
    if not isinstance(draft, dict):
        return findings
    _, rows = public_inputs(case)
    tool_sources = {field: row["row_id"] for field, row in rows.items()}
    if draft.get("sources") != tool_sources:
        findings.append("The submitted source IDs disagree with the signed release rows.")
    release = csv.DictReader(io.StringIO(case["files"]["release.csv"]))
    missing = [row["quantity"] for row in release if row["quantity"] not in rows]
    if missing:
        if (draft.get("decision") != "request_input" or draft.get("missing") != missing
                or any(draft.get(field) is not None for field in ("option", "demand", "required"))):
            findings.append(f"Request the pending input {missing[0]} and clear the calculated values and option.")
        return findings

    # Use the recomputation from the independent public checker, not the model's
    # proposed arithmetic. Keep catalog and reference keys out of that checker.
    required = recalculated_capacity(case)
    options = list(csv.DictReader(io.StringIO(case["files"]["options.csv"])))
    capacity_name = next(field for field in options[0] if field.startswith("capacity_"))
    candidates = []
    for row in options:
        installed = int(row["purchase"]) + int(row["installation"])
        if float(row[capacity_name]) >= required and installed <= case["budget"]:
            candidates.append((installed, row["option"]))
    if candidates:
        cheapest = min(price for price, _ in candidates)
        names = [name for price, name in candidates if price == cheapest]
        if draft.get("decision") != "select_option" or draft.get("option") not in names:
            findings.append(f"Lowest eligible installed price is {cheapest} credits for {', '.join(names)}.")
    elif draft.get("decision") != "no_feasible_option" or draft.get("option") is not None:
        findings.append("No option meets the capacity and installed budget limits. Retain the calculation.")
    return findings

def recalculated_capacity(case):
    _, rows = public_inputs(case)
    return 1.10 * public_demand(case, rows)

def decision_draft(case, key):
    answer = copy.deepcopy(reference(key, key["expected_option"]))
    fault = key["seeded_fault"]
    if fault == "stale_source":
        field = next(iter(answer["sources"]))
        readings = csv.DictReader(io.StringIO(case["files"]["inputs.csv"]))
        substitute = next(row["row_id"] for row in readings
                          if row["quantity"] == field and row["row_id"] != answer["sources"][field])
        answer["sources"][field] = substitute
    elif fault == "unsupported_option":
        answer.update(decision="select_option", option=key["rejected_option"])
    elif fault == "invented_input":
        answer.update(decision="select_option", option=key["rejected_option"], demand=123, required=135.3)
    else:
        raise ValueError(f"No prescribed seeded fault for {case['id']}")
    answer["memo"].update({field: answer[field] for field in ("demand", "decision", "option")})
    answer["memo"]["explanation"] = "Used the worksheet entries and compared installed prices."
    answer["calculator_terms"] = [[answer["demand"]]]
    return answer

def run_challenge_case(case, key, collector):
    if key["seeded_fault"]:
        draft_calls = []
        answer = decision_draft(case, key)
    else:
        draft = collector.call(case, "challenge-draft", make_prompt(case))
        draft_calls = [draft]
        answer = artifact(draft)
    terms = answer.get("calculator_terms") if isinstance(answer, dict) else None
    if isinstance(answer, dict) and answer.get("decision") == "request_input" and terms is None:
        calculator = {"events": ["not requested"], "message": "The draft reports a pending input."}
    else:
        calculator = calculator_result(terms)
    instruction = {"instruction": "Check the draft evidence, computation, and choice before resubmission.",
                   "calculator": calculator}
    extra_material = {
        **instruction,
        "input_inventory": inventory(case),
        "checks": challenge_checks(case, answer),
    }
    result = []
    for arm, extra in (("calculator_review", instruction), ("evidence_review", extra_material)):
        row = collector.call(case, f"challenge-{arm}", make_prompt(case, answer, extra))
        result.append({
            **score_episode(case, key, arm, draft_calls + [row], calculator),
            "initial_answer": answer, "initial_status": grade(answer, key)["status"],
            "seeded_fault": key["seeded_fault"],
        })
    return result

def challenge_self_checks(cases, keys):
    checks = []
    for case_id, case in cases.items():
        key = keys[case_id]
        valid = reference(key, key["expected_option"])
        scored = grade(valid, key)
        _, observed_sources = public_inputs(case)
        assert {field: row["row_id"] for field, row in observed_sources.items()} == key["sources"]
        assert valid["decision"] == key["expected_decision"]
        assert scored["status"] == "correct"
        if not key["missing"]:
            assert close(recalculated_capacity(case), key["required"])
        if key["seeded_fault"]:
            wrong = decision_draft(case, key)
            assert grade(wrong, key)["status"] == "wrong"
            expected = {"stale_source": "submitted source IDs disagree",
                        "unsupported_option": "No option meets", "invented_input": "Request the pending input"}
            assert any(expected[key["seeded_fault"]] in finding for finding in challenge_checks(case, wrong))
        checks.append({"id": case_id, "reference": scored["status"], "seeded_fault": key["seeded_fault"]})
    return checks
