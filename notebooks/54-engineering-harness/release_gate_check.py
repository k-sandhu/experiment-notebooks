"""Replay approved, draft and older transmittals through the issue compiler."""
from harness import DATA, read_json, save_json
from professional_cases import solve_from_intake
from professional_cad import compile_intake

def gate_checks(cases):
    results = []
    for case in cases:
        public = case["initial_files"] | case["revision_files"]
        approved = case["revised"]["sources"]
        draft = next(name for name, body in public.items()
                     if body.startswith("Tabletop transmittal") and "\nDRAFT " in body)
        cases_to_try = {
            "approved": approved,
            "draft": {**approved, "release": draft},
            "outdated": {**approved, "release": case["initial"]["sources"]["release"]},
            "stale_plan": {**approved, "plan": case["initial"]["sources"]["plan"]},
        }
        for kind, intake in cases_to_try.items():
            try:
                proposal = compile_intake(case["id"], public, intake, solve_from_intake)
            except (KeyError, ValueError) as error:
                results.append({"id": case["id"], "selection": kind, "compiled": False,
                                "reason": str(error)})
            else:
                results.append({"id": case["id"], "selection": kind, "compiled": True,
                                "source_selection_correct": proposal["sources"] == approved})
    return results

if __name__ == "__main__":
    rows = gate_checks(read_json(DATA / "professional_cad_cases.json"))
    standard = [row for row in rows if row["selection"] != "stale_plan"]
    assert all(row["compiled"] == (row["selection"] == "approved") for row in standard)
    save_json(DATA / "release_gate_v071.json", rows)
    for selection in ("approved", "draft", "outdated", "stale_plan"):
        group = [row for row in rows if row["selection"] == selection]
        print(f"{selection}: {sum(row['compiled'] for row in group)}/{len(group)} compiled")
