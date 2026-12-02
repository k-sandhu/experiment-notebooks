"""Replay approved, draft and older transmittals through the issue compiler."""
from harness import DATA, read_json, save_json
from professional_cases import solve_from_intake

def gate_checks(cases, compile_release=solve_from_intake):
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
        }
        for kind, intake in cases_to_try.items():
            try:
                proposal = compile_release(case["id"], public, intake)
            except (KeyError, ValueError) as error:
                results.append({"id": case["id"], "selection": kind, "compiled": False,
                                "reason": str(error)})
            else:
                results.append({"id": case["id"], "selection": kind, "compiled": True,
                                "source_selection_correct": proposal["sources"] == approved})
    return results

if __name__ == "__main__":
    rows = gate_checks(read_json(DATA / "professional_cad_cases.json"))
    save_json(DATA / "release_gate_v070.json", rows)
    print("Qualified %s of %s inputs for compilation." % (sum(row["compiled"] for row in rows), len(rows)))
