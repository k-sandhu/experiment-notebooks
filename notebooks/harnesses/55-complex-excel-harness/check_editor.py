"""Test the structured editor and scorer with known edits and controlled mistakes."""
from argparse import ArgumentParser
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from openpyxl import load_workbook

from edit_workbook import apply_plan, describe
from generate import ROOT, TASKS, op, pick_profiles, put_json, score, workbook_spec, SEED

XML = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def plan_for(book, edit):
    old = load_workbook(book)[edit["sheet"]][edit["address"]].value
    return {"sheet": edit["sheet"], "address": edit["address"], "before": old,
            "after": edit["value"], "kind": "formula" if edit["formula"] else "number"}


def without_review_chart(original, changed):
    with ZipFile(original) as src, ZipFile(changed, "w") as target:
        for member in src.infolist():
            buf = src.read(member)
            if member.filename == "xl/worksheets/sheet1.xml":
                sheet = ET.fromstring(buf)
                drawing = sheet.find(XML + "drawing")
                if drawing is None:
                    raise ValueError("Control requires a source chart")
                sheet.remove(drawing)
                buf = ET.tostring(sheet, encoding="utf-8")
            elif member.filename == "xl/worksheets/_rels/sheet1.xml.rels":
                relationships = ET.fromstring(buf)
                for relation in list(relationships):
                    if relation.get("Type", "").endswith("/drawing"):
                        relationships.remove(relation)
                buf = ET.tostring(relationships, encoding="utf-8")
            target.writestr(member, buf)


def run(folder):
    items = [workbook_spec(i, tier, src, SEED) for i, (tier, src) in
             enumerate(pick_profiles(ROOT / "data/source_manifest.jsonl", 100, SEED), 1)]
    picked = [next(item for item in items if item["task"] == t) for t in TASKS]
    first_formula = next(item for item in picked if item["task"] == "repair")
    chart_case = next(item for item in items if "chart" in item["required"])
    receipts = []

    def file(item, kind):
        return folder / kind / (item["id"] + ".xlsx")

    def evaluate(label, path, item, expected):
        row = score(path, file(item, "inputs"), item)
        receipts.append({"control": label, "expected": expected, **row})
        assert row["result"] == expected, row
        return row

    with TemporaryDirectory() as tmp:
        target = Path(tmp)
        for item in picked:
            source = file(item, "inputs")
            edit = item["edit"]
            # Verify the real inspect path before applying the known operation.
            overview = describe(source)
            assert edit["sheet"] in {s["sheet"] for s in overview}
            cell = describe(source, edit["sheet"], edit["address"])[0]
            plan = plan_for(source, edit)
            assert cell["address"] == edit["address"]
            candidate = target / (item["id"] + ".xlsx")
            apply_plan(source, candidate, plan)
            evaluate("typed " + item["task"], candidate, item, "pass")

        evaluate("starting workbook without the requested edit", file(picked[0], "inputs"), picked[0], "wrong")
        f = first_formula
        stored_answer = file(f, "answers")
        candidate = target / "constant.xlsx"
        formula = op(f["edit"]["sheet"], f["edit"]["address"], "=" + str(f["expected_answer"][3]), True)
        apply_plan(stored_answer, candidate, plan_for(stored_answer, formula))
        row = evaluate("formula with today's answer hardcoded", candidate, f, "wrong")
        assert any("valid zero override" in reason for reason in row["failures"]), row

        missing_chart = target / "chart-deleted.xlsx"
        without_review_chart(file(chart_case, "answers"), missing_chart)
        row = evaluate("correct edit with chart removed", missing_chart, chart_case, "wrong")
        assert any("worksheet features changed" in reason for reason in row["failures"]), row

        broken = target / "unreadable.xlsx"
        broken.write_text("not an Excel file", encoding="utf-8")
        evaluate("unreadable workbook", broken, picked[0], "unreadable")
    return receipts


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--write-results", action="store_true")
    a = p.parse_args()
    rows = run(a.out)
    if a.write_results:
        put_json(ROOT / "data/scorer_controls.json", rows)
    print(json.dumps(rows, indent=2))
