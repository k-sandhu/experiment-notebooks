"""Generate original challenge packets with signed row releases and installed costs."""
import random

from fixtures import DISPLAY, FAMILIES, SOURCE_UNIT, csv_text, quantities
from harness import DATA, save_json

N_PER_FAMILY = 3
SEED = 5402
LABELS = ["JK-24", "VS-91", "KD-16", "HM-53", "QX-70"]

def build_challenge():
    rng = random.Random(SEED)
    cases, keys = {}, {}
    for family_index, (family, (_, formula, unit, _, fields)) in enumerate(FAMILIES.items()):
        for scenario in range(N_PER_FAMILY):
            case_id = f"challenge-{family}-{scenario + 1:02}"
            sample = 6 + scenario
            current, demand = quantities(family, sample, True, 2)
            prior, _ = quantities(family, sample, True, 1)
            missing_fields = [fields[-1]] if scenario == 2 else []
            rows, release_rows, sources = [], [], {}
            for index, field in enumerate(fields):
                governing_id = f"ROW-{rng.randrange(100000, 500000)}"
                ignored_id = f"ROW-{rng.randrange(500000, 900000)}"
                approved_revision = "R2" if index % 2 == 0 else "R3"
                source_unit = SOURCE_UNIT[field]
                display_unit, factor = DISPLAY.get(source_unit, (source_unit, 1))
                display_value = current[index] * factor
                status = "pending" if field in missing_fields else "signed"
                release_rows.append((field, governing_id, status))
                rows.append((ignored_id, "R3", field, f"{prior[index] * 0.9:.10g}", source_unit))
                if status == "signed":
                    sources[field] = governing_id
                    rows.append((governing_id, approved_revision, field, f"{display_value:.10g}", display_unit))

            required = demand * 1.10
            # The cheapest choice is undersized. Among eligible capacity choices, an
            # apparently cheaper purchase can have a higher installed cost.
            profiles = [(0.9995, 26, 1), (1.0015, 31, 11), (1.019, 40, 1),
                        (1.16, 40, 15), (1.22, 29, 14)]
            rng.shuffle(rows)
            rng.shuffle(release_rows)
            names = rng.sample(LABELS, len(LABELS))
            options = [(name, round(required * factor, 10), price, install)
                       for name, (factor, price, install) in zip(names, profiles)]
            if scenario == 1 and family_index % 2:
                options = [(name, round(required * (0.95 - i / 100), 10), price, install)
                           for i, (name, _, price, install) in enumerate(options)]
            budget = 39 if scenario == 1 and family_index % 2 == 0 else 44
            expected_option = names[2] if scenario == 0 else None
            rejected_option = names[1] if scenario == 0 else names[0]
            rng.shuffle(options)
            decision = ["select_option", "no_feasible_option", "request_input"][scenario]
            fault = (["stale_source", "unsupported_option", "invented_input"][scenario]
                     if (family_index + scenario) % 2 == 0 else None)
            brief = (
                f"Fictional classroom exercise {case_id}. {formula}\n"
                "Report the overall submission revision given in revision.txt. Each input is governed "
                "by the exact row ID in release.csv with status signed. An R2 row can still govern a quantity under "
                "submission revision R3. Never substitute an unsigned row. Use each row's displayed units.\n"
                f"Minimum capacity equals unrounded demand times 1.10 in {unit}. "
                f"Installed price equals purchase plus installation, and the limit is {budget} credits inclusive. "
                "Select the cheapest option that meets both limits. If no option meets both, report "
                "no_feasible_option, retain the calculation and use a null option. If a governing "
                "input is pending, name the missing quantity and leave the calculation and option blank. "
                "The memo must carry the decision, revision, demand, and option from the calculation."
            )
            cases[case_id] = {"id": case_id, "family": family, "split": "challenge", "budget": budget,
                              "files": {
                                  "brief.txt": brief,
                                  "inputs.csv": csv_text(("row_id", "revision", "quantity", "value", "unit"), rows),
                                  "options.csv": csv_text(("option", f"capacity_{unit}", "purchase", "installation"), options),
                                  "revision.txt": "Submission revision: R3. See the signed row release register.",
                                  "release.csv": csv_text(("quantity", "row_id", "status"), release_rows),
                              }}
            keys[case_id] = {"revision": "R3", "sources": sources, "missing": missing_fields, "unit": unit,
                             "demand": demand, "required": required, "budget": budget,
                             "options": [(name, cap, purchase + installation)
                                         for name, cap, purchase, installation in options],
                             "expected_option": expected_option, "expected_decision": decision,
                             "seeded_fault": fault, "rejected_option": rejected_option}
    return cases, keys

if __name__ == "__main__":
    cases, keys = build_challenge()
    save_json(DATA / "challenge_cases.json", cases)
    save_json(DATA / "challenge_keys.json", keys)
