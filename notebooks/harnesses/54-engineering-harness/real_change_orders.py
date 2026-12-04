"""Replay paired, schema-constrained reconciliation of municipal change orders."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
import json
import re

from jsonschema import Draft202012Validator

from codex_cad import CODEX_MODELS, CodexCollector
from harness import DATA, read_json, save_json
from revision import object_schema

STAGE = "real-co-v090"
DIRECTORY = DATA / "real_change_orders"
ARMS = ("direct", "harness")
INTEGER = {"type": "integer"}
NULL_INT = {"type": ["integer", "null"]}
STRING = {"type": "string"}
TEXT = {"type": "string"}
BASIS = {"type": "string", "enum": ["working", "calendar", "unspecified"]}
STATUS = {"type": "string", "enum": ["signed", "conditional", "not_shown"]}
PRICE_FIELDS = ("prior_cents", "reported_delta_cents", "revised_cents")
CHECKS = {
    "unit_extension_gap_cents": "a discrepant posted row extension versus entered quantity change times rate",
    "baseline_work_days_gap": "two conflicting stated original working-day counts",
    "attachment_delta_gap_cents": "an apparently opposite signed current-order amount in an attachment-list line",
    "history_price_gap_cents": "the printed pre-order balance versus original price plus prior order adjustments",
    "payment_price_gap_cents": "the pay application's current-contract-price field versus the amount after the order",
}
COMMON = dict(days=NULL_INT, basis=BASIS, schedule_record=STRING,
              owner_status=STATUS, authority_record=STRING, scope=STRING)
REPORT = object_schema(
    **dict.fromkeys(PRICE_FIELDS, INTEGER), **COMMON, price_record=STRING,
    detail_delta_cents=INTEGER, detail_records={"type": "array", "items": STRING},
    rollforward_gap_cents=INTEGER, detail_tie_out_gap_cents=INTEGER,
    exceptions=object_schema(**dict.fromkeys(CHECKS, NULL_INT)),
)
TERMS = {"type": "array", "items": STRING}
COMPARISON = object_schema(left=TERMS, right=TERMS)
WORKSHEET = object_schema(
    **dict.fromkeys(PRICE_FIELDS, STRING), **COMMON, detail_terms=TERMS,
    comparisons=object_schema(**dict.fromkeys(CHECKS, COMPARISON)),
)
LINE = re.compile(r"^\[([a-z]+)\] (.+)$", re.MULTILINE)
TERM = re.compile(r"(-?)([a-z]+)([0-9]+|\*)")
MONEY = re.compile(r"(-?)\$([\d,]+\.\d\d)(?!\d)")
COUNT = re.compile(r"\b(\d+) working day", re.IGNORECASE)
RECORD_MARKER = "\n\nPACKET EXCERPTS\n"

TASK = """Review the indicated construction change order using only these excerpts. This is a packet review as of the displayed copy. Reconcile reported construction price and the change from the supporting cost records, read the current order's schedule, and identify the owner authorization visible in this packet. Treat statuses as evidence classifications, not legal conclusions. Use 'conditional' only if the order's authorization itself is stated as conditional (general reimbursement review does not count). Otherwise use 'signed' if this order shows owner authorization signed and 'not_shown' if owner execution is not evidenced in the excerpts. For authority evidence, cite the record with the owner signature block unless an explicit condition controls, in which case cite the condition. Current-order days mean the stated numerical change for substantial completion or for the construction contract. A blank field is null, even if before and after dates match. Read the day basis independently from the change field, and use 'unspecified' when the form does not give working versus calendar days. Cite a record that explicitly gives the schedule terms. Cite the principal form price block for the reported totals, rather than a signature-page recap or staff summary.

Keep the reported pre-order construction contract price, current order delta and price incorporating this order as displayed by the principal form. Preserve its values even if a calculation differs. Exclude separate design fees, grant budgets, other projects and previous orders from this-order cost. Independent detail net should come from all current-order extensions, or, when cost support is a payment worksheet, the change from bid to completed value using the worksheet with the most detailed cost evidence available in the supplied excerpts. Avoid counting a subtotal twice. Briefly describe the actual engineering scope.

Also check these possible discrepancies if the excerpts support the comparison. Use absolute gaps. If a relevant discrepancy is absent or unsupported use null in the final report. Differences in document snapshots and apparent sign conflicts are recorded as differences, without inferring which source is legally controlling.
""" + "\n".join(f"- {key}: {description}." for key, description in CHECKS.items())

DIRECT = """Return the completed review. Express money as signed integer US cents and differences as absolute integer cents (a days gap is an integer in days). The rollforward gap is absolute(revised minus (prior plus reported delta)); the detail tie-out gap is absolute(detail net minus reported delta). Use zero for either if it ties. Cite the page record IDs at the top of each excerpt (such as A1), not the lowercase operand labels. Give one or more detail record IDs."""

ASSISTED = """Fill in an evidence worksheet. The runner will read literal monetary values from the identified lines and do the arithmetic. Use a lowercase line ID plus a zero-based index of the dollar amounts printed on that line. For example x0 is the first dollar amount on [x]; -x0 means subtract that amount, whose source sign is retained. x* sums all amounts on [x]. Use one positive (as printed, no preceding subtraction operator) literal per price field. Give a list of terms to build the independent detail net. Refer to price data only by terms; the runner sums and subtracts and can compare displayed quantities. For baseline_work_days_gap the terms index only digits immediately followed by 'working day(s)' (zero-based, such as y0). For unit_extension_gap_cents use the discrepant row's unit rate on the left and posted extension on the right, with their source signs. The runner takes the source row's before/after quantity difference times the left unit rate. For any other supported discrepancy provide comparable sides as lists of terms. If a comparison is unsupported, both sides should be empty arrays. For the schedule and authority fields use the same review rules and cite page record IDs in the excerpt headings."""

def render_packet(case):
    return case["title"] + "\n\n" + "\n\n".join(
        f"{rec['id']} | PDF pages {rec['pages']} | {rec['heading']}\n{rec['text']}"
        for rec in case["records"]
    )

def form_prompt(case, arm):
    return TASK + "\n\n" + (DIRECT if arm == "direct" else ASSISTED) + RECORD_MARKER + render_packet(case)

def index_lines(case):
    lines = {}
    for rec in case["records"]:
        for label, line in LINE.findall(rec["text"]):
            if label in lines:
                raise ValueError(f"Duplicate evidence line {label}")
            lines[label] = rec["id"], line
    return lines

def read_terms(lines, terms, days=False):
    total = 0
    records = set()
    for term in terms:
        match = TERM.fullmatch(term)
        if not match:
            raise ValueError(f"Invalid evidence term {term!r}")
        minus, label, index = match.groups()
        if label not in lines:
            raise ValueError(f"Unknown evidence line {label!r}")
        record, line = lines[label]
        if days:
            values = [int(value) for value in COUNT.findall(line)]
        else:
            values = [int(Decimal(amount.replace(",", "")) * 100) * (-1 if sign else 1)
                      for sign, amount in MONEY.findall(line)]
        if not values or (index != "*" and int(index) >= len(values)):
            raise ValueError(f"Evidence term has no matching value: {term}")
        amount = sum(values) if index == "*" else values[int(index)]
        total += -amount if minus else amount
        records.add(record)
    return total, sorted(records)

def check_gap(lines, key, sides):
    left, right = sides["left"], sides["right"]
    if not left and not right:
        return None
    if not left or not right:
        raise ValueError(f"{key} needs both sides")
    day_counts = key == "baseline_work_days_gap"
    a, _ = read_terms(lines, left, days=day_counts)
    b, _ = read_terms(lines, right, days=day_counts)
    if key == "unit_extension_gap_cents":
        unit = TERM.fullmatch(left[0])
        extension = TERM.fullmatch(right[0])
        if len(left) != 1 or len(right) != 1 or unit.groups() != ("", extension[2], "0") or extension.groups() != ("", unit[2], "1"):
            raise ValueError("Unit checks must reference one row's rate and extension.")
        _, line = lines[unit[2]]
        match = re.search(r"\b(\d+(?:\.\d+)?) to (\d+(?:\.\d+)?)\s+[A-Z]+,\s+unit", line)
        if not match:
            raise ValueError("No original and final quantities on that rate row.")
        before, after = map(Decimal, match.groups())
        a = int((a * (after - before)).quantize(Decimal(1)))
    return abs(a - b) or None

def compile_worksheet(case, sheet):
    lines = index_lines(case)
    fields = {}
    source_ids = set()
    for field in PRICE_FIELDS:
        term = sheet[field]
        if term.startswith("-") or term.endswith("*"):
            raise ValueError(f"{field} needs a single printed value")
        fields[field], records = read_terms(lines, [term])
        source_ids.update(records)
    if len(source_ids) != 1:
        raise ValueError("The three reported price figures must come from one record")
    if not sheet["detail_terms"]:
        raise ValueError("The detail side needs evidence")
    detail, records = read_terms(lines, sheet["detail_terms"])
    if records == sorted(source_ids):
        raise ValueError("The price record cannot independently corroborate itself")
    exceptions = {key: check_gap(lines, key, sides) for key, sides in sheet["comparisons"].items()}
    known_ids = {rec["id"] for rec in case["records"]}
    if any(sheet[field] not in known_ids for field in ("authority_record", "schedule_record")):
        raise ValueError("Schedule and authority citations must be packet record IDs")
    if sheet["days"] is not None:
        record = next(rec for rec in case["records"] if rec["id"] == sheet["schedule_record"])
        if not re.search(rf"(?<![\d/-]){sheet['days']} (?:calendar |working )?days?\b", record["text"]):
            raise ValueError("The selected schedule record does not state that day count")
    return {
        **fields, **{name: sheet[name] for name in COMMON}, "price_record": next(iter(source_ids)),
        "detail_delta_cents": detail, "detail_records": records,
        "rollforward_gap_cents": abs(fields["revised_cents"] - fields["prior_cents"] - fields["reported_delta_cents"]),
        "detail_tie_out_gap_cents": abs(detail - fields["reported_delta_cents"]), "exceptions": exceptions,
    }

def schema_errors(schema, obj):
    return [error.message for error in Draft202012Validator(schema).iter_errors(obj)]

def score(report, expected):
    if report is None:
        return []
    errors = [field for field, value in expected.items() if field not in ("exceptions", "schedule_record") and report[field] != value]
    if report["schedule_record"] not in expected["schedule_record"]:
        errors.append("schedule_record")
    return errors + [
        f"exceptions.{key}" for key, value in expected["exceptions"].items()
        if report["exceptions"][key] != value
    ]

def evaluate(case, model, arm, reply, expected):
    obj = (reply["response"] or {}).get("structured_output")
    errors = [reply["error"]] if reply["error"] else schema_errors(REPORT if arm == "direct" else WORKSHEET, obj)
    result = {
        "id": case["id"], "model": model, "arm": arm, "cache_key": reply["key"],
        "elapsed_s": reply["elapsed_s"], "status": "unreadable", "diagnostics": errors,
        "field_errors": [], "report": None,
    }
    if errors:
        return result
    try:
        report = obj if arm == "direct" else compile_worksheet(case, obj)
    except ValueError as error:
        return {**result, "status": "blocked", "diagnostics": [str(error)]}
    if errors := schema_errors(REPORT, report):
        return {**result, "status": "blocked", "diagnostics": errors}
    missing = score(report, expected)
    return {**result, "status": ("wrong" if missing else "pass"), "field_errors": missing,
            "report": report}

def summarized_results(rows):
    return [
        {"model": model, "arm": arm, "n": len(subset),
         **{kind: counts[kind] for kind in ("pass", "wrong", "unreadable", "blocked")}}
        for model in CODEX_MODELS for arm in ARMS
        for subset in [[row for row in rows if (row["model"], row["arm"]) == (model, arm)]]
        for counts in [Counter(row["status"] for row in subset)]
    ]

def run(live=False, workers=1):
    cases = read_json(DIRECTORY / "cases.json")
    reference = read_json(DIRECTORY / "reference.json")
    collectors = {model: CodexCollector(live=live, model=slug) for model, slug in CODEX_MODELS.items()}

    def one(job):
        case, model, arm = job
        reply = collectors[model].call(case, f"{STAGE}/{arm}", form_prompt(case, arm),
                                       schema=REPORT if arm == "direct" else WORKSHEET)
        result = evaluate(case, model, arm, reply, reference[case["id"]])
        print(model, arm, case["id"], result["status"],
              result["field_errors"] or result["diagnostics"], flush=True)
        return result

    jobs = [(case, model, arm) for case in cases for model in CODEX_MODELS for arm in ARMS]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(one, jobs))
    results = summarized_results(rows)
    save_json(DIRECTORY / "results.json", {"stage": STAGE, "summary": results, "rows": rows})
    print(json.dumps(results, indent=2), flush=True)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Allow fresh Codex CLI calls for cache misses.")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    run(args.live, args.workers)
