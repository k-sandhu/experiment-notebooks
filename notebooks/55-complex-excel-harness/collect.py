"""Build a URL-only corpus of Excel workbook structures. Source files stay in memory."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from html.parser import HTMLParser
import io
import json
from pathlib import Path, PurePosixPath
import re
import tarfile
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

import requests

ROOT = Path(__file__).resolve().parent
V1 = "https://huggingface.co/datasets/KAKA22/SpreadsheetBench"
V2 = "https://huggingface.co/datasets/KAKA22/SpreadsheetBench-v2"
ARCHIVES = [
    ("forum", V1, "ab0b742b0fc95b946f212d80ac7771b5531272e4",
     "spreadsheetbench_912_v0.1.tar.gz", "CC BY-SA 4.0 (dataset card)"),
    ("business", V2, "5a2215ed4121945ab09d8723df2995602090b042",
     "spreadsheetbench-v2-09-10.zip", "MIT (dataset card)"),
]
# URL is the publisher landing page. Reuse tags describe the evidence checked here.
PAGES = [
    ("agriculture", "https://www.extension.iastate.edu/AGDm/decisiontools.html", "Iowa State publisher terms; links only"),
    ("agriculture", "https://www.extension.iastate.edu/AGDm/crops/html/a3-42.html", "Iowa State publisher terms; links only"),
    ("agriculture", "https://extension.umd.edu/programs/agriculture-food-systems/program-areas/farm-and-agribusiness-management/grain-marketing/crop-budgets", "UMD publisher terms; links only"),
    ("energy", "https://sam.nlr.gov/financial-models.html", "Laboratory publisher terms; links only"),
    ("energy", "https://atb.nrel.gov/electricity/2024/data", "Laboratory publisher terms; links only"),
    ("energy", "https://www.energy.gov/cmei/femp/articles/annual-energy-management-data-report", "US federal publisher; links only"),
    ("environment", "https://www.epa.gov/waste-reduction-model/individual-waste-reduction-model-tool", "US federal publisher; links only"),
    ("environment", "https://www.epa.gov/waste-reduction-model/versions-waste-reduction-model-warm", "US federal publisher; links only"),
    ("transport", "https://www.gov.uk/government/publications/tag-appraisal-worksheets-proformas", "UK Open Government Licence unless indicated"),
    ("transport", "https://www.gov.uk/guidance/transport-analysis-guidance", "UK Open Government Licence unless indicated"),
    ("healthcare", "https://www.gov.uk/government/publications/comprehensive-investment-appraisal-cia-model-and-guidance", "UK Open Government Licence unless indicated"),
    ("healthcare", "https://www.cms.gov/medicare/payment/prospective-payment-systems/acute-inpatient-pps/fy-2025-ipps-final-rule-home-page", "US federal publisher; links only"),
    ("economics", "https://www.ons.gov.uk/economy/nationalaccounts/supplyandusetables/datasets/inputoutputsupplyandusetablessummarytables/current", "UK Open Government Licence unless indicated"),
    ("workforce", "https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/employmentandemployeetypes/datasets/labourmarketstatistics/current", "UK Open Government Licence unless indicated"),
    ("banking", "https://www.fdic.gov/quarterly-banking-profile/past-quarterly-banking-profiles", "US federal publisher; links only"),
    ("workplace safety reporting", "https://www.hse.gov.uk/statistics/tables/index.htm", "UK Open Government Licence unless indicated"),
    ("environment", "https://www.epa.gov/climateleadership/ghg-emission-factors-hub", "US federal publisher; links only"),
    ("environment", "https://www.epa.gov/egrid/download-data", "US federal publisher; links only"),
    ("corporate valuation", "https://pages.stern.nyu.edu/adamodar/New_Home_Page/spreadsh.htm", "Author terms; links only"),
    ("corporate valuation", "https://pages.stern.nyu.edu/~adamodar/New_Home_Page/home.htm", "Author terms; links only"),
    ("analytics", "https://learn.microsoft.com/en-us/power-bi/create-reports/sample-datasets", "Microsoft and ObviEnce terms; links only"),
]
WORKBOOK = {".xlsx", ".xlsm", ".xltx", ".xltm"}
MAX_FILE = 32 * 1024**2
MAX_PARTS = 200 * 1024**2
M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
P = "{http://schemas.openxmlformats.org/package/2006/relationships}"
FORMULA_FLAGS = {
    "lookup": r"\b(?:VLOOKUP|HLOOKUP|XLOOKUP|MATCH|XMATCH|INDEX|LOOKUP)\s*\(",
    "conditional_aggregate": r"\b(?:SUMIF[S]?|COUNTIF[S]?|AVERAGEIF[S]?|SUMPRODUCT|AGGREGATE|SUBTOTAL)\s*\(",
    "branch": r"\b(?:IF|IFS|SWITCH|CHOOSE|IFERROR|IFNA)\s*\(",
    "dynamic_array": r"\b(?:FILTER|SORT|SORTBY|UNIQUE|SEQUENCE|RANDARRAY|VSTACK|HSTACK|MAP|REDUCE)\s*\(",
    "volatile": r"\b(?:OFFSET|INDIRECT|NOW|TODAY|RAND|RANDBETWEEN|CELL|INFO)\s*\(",
    "named_function": r"\b(?:LET|LAMBDA)\s*\(",
}
FORMULA_FLAGS = {key: re.compile(value, re.I) for key, value in FORMULA_FLAGS.items()}
SHEET_FLAGS = {
    "merges": "mergeCell", "conditional_format": "conditionalFormatting",
    "validation": "dataValidation", "freeze_or_split": "pane", "filter": "autoFilter",
    "sort_state": "sortState", "sheet_protection": "sheetProtection",
}
LAYOUT = {"merges", "conditional_format", "validation", "freeze_or_split", "filter",
          "sort_state", "hidden_rows", "hidden_columns", "outlines", "sheet_protection", "custom_styles"}
ADVANCED = {"cross_sheet", "external_links", "array_formula", "dynamic_array", "pivot",
            "query_or_connection", "data_model", "macros", "defined_name", "lookup",
            "conditional_aggregate", "table", "chart"}


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        href = dict(attrs).get("href")
        if tag == "a" and href:
            self.urls.append(href)


def fetch(url, limit):
    last_error = None
    for _ in range(3):
        try:
            with requests.get(url, stream=True, timeout=(12, 35)) as response:
                response.raise_for_status()
                buf = io.BytesIO()
                for chunk in response.iter_content(chunk_size=1024**2):
                    buf.write(chunk)
                    if buf.tell() > limit:
                        raise ValueError("download size limit")
                return buf.getvalue()
        except (requests.ConnectionError, requests.Timeout, requests.HTTPError) as exc:
            last_error = exc
            if isinstance(exc, requests.HTTPError) and exc.response.status_code < 500 and exc.response.status_code != 429:
                raise
    raise last_error


def profile(blob):
    with ZipFile(io.BytesIO(blob)) as z:
        files = set(z.namelist())
        if sum(f.file_size for f in z.infolist()) > MAX_PARTS:
            raise ValueError("expanded size limit")
        w = ET.fromstring(z.read("xl/workbook.xml"))
        links = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        paths = {x.get("Id"): x.get("Target") for x in links if x.tag == P + "Relationship"
                 and x.get("Type", "").endswith("/worksheet") and x.get("TargetMode") != "External"}
        flags = set()
        for key, prefix in {
            "external_links": ("xl/externallinks/external",),
            "table": ("xl/tables/table",), "pivot": ("xl/pivottables/pivottable",),
            "chart": ("xl/charts/chart", "xl/drawings/charts/chart",), "macros": ("xl/vbaproject.bin",),
            "query_or_connection": ("xl/connections.xml", "xl/querytables/"),
            "data_model": ("xl/model/",), "embedded_object": ("xl/embeddings/",),
        }.items():
            if any(name.lower().startswith(prefix) for name in files):
                flags.add(key)
        names = w.findall(f"{M}definedNames/{M}definedName")
        if any(not n.get("name", "").startswith("_xlnm.") for n in names):
            flags.add("defined_name")
        counts = Counter()
        styles = set()
        for s in w.findall(f"{M}sheets/{M}sheet"):
            target = paths.get(s.get(R + "id"))
            if target is None:
                continue
            counts["worksheets"] += 1
            if s.get("state", "visible") != "visible":
                flags.add("hidden_worksheet")
            part = target.lstrip("/") if target.startswith("/") else "xl/" + target
            ws = ET.fromstring(z.read(part))
            for key, tag in SHEET_FLAGS.items():
                if next(ws.iter(M + tag), None) is not None:
                    flags.add(key)
            for tag, key in (("row", "hidden_rows"), ("col", "hidden_columns")):
                for element in ws.iter(M + tag):
                    if element.get("hidden") in {"1", "true"}:
                        flags.add(key)
                    if int(element.get("outlineLevel", "0")) > 0:
                        flags.add("outlines")
            for cell in ws.iter(M + "c"):
                form = cell.find(M + "f")
                if form is None and not len(cell):
                    continue
                counts["cells"] += 1
                styles.add(cell.get("s", "0"))
                if form is None:
                    continue
                counts["formulas"] += 1
                if form.get("t") in {"array", "dataTable"}:
                    flags.add("array_formula" if form.get("t") == "array" else "what_if_table")
                formula = re.sub(r'"(?:[^"]|"")*"', "", form.text or "")
                if "!" in formula:
                    counts["bang_formulas"] += 1
                if "[" in formula and "]" in formula and "!" not in formula and "table" in flags:
                    flags.add("possible_structured_reference")
                for key, pattern in FORMULA_FLAGS.items():
                    if key not in flags and pattern.search(formula):
                        flags.add(key)
        if counts["bang_formulas"] and counts["worksheets"] > 1:
            flags.add("cross_sheet")
        if len(styles) >= 5:
            flags.add("custom_styles")
        sheets, formulas, cells = (counts[key] for key in ("worksheets", "formulas", "cells"))
        if sheets < 1:
            raise ValueError("no worksheets")
        return {"worksheets": sheets, "formulas": formulas, "cells": cells, "styles": len(styles),
                "features": sorted(flags), "qualifies": complex_enough(sheets, formulas, cells, flags)}


def complex_enough(sheets, formulas, cells, flags):
    """Qualification is a corpus inclusion rule, not an estimate of edit difficulty."""
    return (
        bool(flags & ADVANCED)
        or (sheets >= 3 and cells >= 50)
        or (formulas >= 25 and bool(flags & LAYOUT))
        or (cells >= 30 and len(flags & (LAYOUT - {"custom_styles"})) >= 2)
    )


def read_candidate(blob, row):
    fp = profile(blob)
    return row | fp | {"sha256": sha256(blob).hexdigest(), "bytes": len(blob)}


def identity(source, member):
    path = PurePosixPath(member)
    if path.suffix.lower() not in WORKBOOK or any(p.startswith(".") or p == "__MACOSX" for p in path.parts):
        return None
    if source == "forum":
        match = re.fullmatch(r"(\d+)_(.+)_input", path.stem, re.I)
        if match and match[2] == path.parent.name:
            return f"forum/{match[2]}", int(match[1]), "Excel forum tasks"
        return None
    stem = path.stem.lower()
    if any(marker in stem for marker in ("answer", "golden", "output", "baseline", "solution")):
        return None
    pattern = re.search(r"(financial.model|debugging|visualization|template)", member, re.I)
    if not pattern:
        return None
    use_case = pattern[1].replace("_", " ").title()
    return f"business/{path.parent.as_posix()}", 0, use_case


def profile_archive(spec):
    source, page, rev, filename, license_note = spec
    url = f"{page}/resolve/{rev}/{filename}"
    blob = fetch(url, 210 * 1024**2)
    rows, errors = [], Counter()

    def add(member, contents):
        key = identity(source, member)
        if key is None:
            return
        family, order, use_case = key
        try:
            rows.append(read_candidate(contents(), {
                "source": source, "publisher_url": page, "url": url, "member": member,
                "family": family, "variant": order, "use_case": use_case,
                "industry": "mixed or unknown" if source == "forum" else "business and finance",
                "license_note": license_note,
            }))
        except (ValueError, BadZipFile, ET.ParseError, KeyError, RuntimeError) as exc:
            errors[type(exc).__name__] += 1

    if filename.endswith(".zip"):
        with ZipFile(io.BytesIO(blob)) as z:
            for f in z.infolist():
                if f.file_size <= MAX_FILE:
                    add(f.filename, lambda: z.read(f))
    else:
        with tarfile.open(fileobj=io.BytesIO(blob), mode="r|gz") as a:
            for f in a:
                if f.isfile() and f.size <= MAX_FILE:
                    add(f.name, lambda: a.extractfile(f).read())
    print(source, len(rows), sum(r["qualifies"] for r in rows), len({r["family"] for r in rows}), flush=True)
    return rows, {"archive_sha256": sha256(blob).hexdigest(), "unreadable": dict(errors)}


def publisher_links(spec):
    industry, page, license_note = spec
    parser = Links()
    parser.feed(fetch(page, 5 * 1024**2).decode("utf-8", errors="replace"))
    for link in sorted({urljoin(page, link).split("#")[0] for link in parser.urls}):
        path = urlsplit(link).path
        suffix = PurePosixPath(path).suffix.lower()
        if suffix not in WORKBOOK:
            continue
        yield {
            "source": "publisher", "publisher_url": page, "url": link, "member": None,
            "family": link, "variant": 0, "use_case": "Publisher model or statistical workbook",
            "industry": industry, "license_note": license_note,
        }


def source_receipt(row):
    try:
        return read_candidate(fetch(row["url"], MAX_FILE), row), None
    except (requests.RequestException, ValueError, BadZipFile, ET.ParseError, KeyError, RuntimeError) as exc:
        return None, row | {"error": type(exc).__name__}


def collect(target):
    with ThreadPoolExecutor(max_workers=2) as pool:
        archives = [pool.submit(profile_archive, spec) for spec in ARCHIVES]
        links, pages_failed = {}, []
        for spec in PAGES:
            try:
                for item in publisher_links(spec):
                    links.setdefault(item["url"], item)
            except (requests.RequestException, ValueError) as exc:
                pages_failed.append({"url": spec[1], "error": type(exc).__name__})
        with ThreadPoolExecutor(max_workers=12) as readers:
            receipts = list(readers.map(source_receipt, links.values()))
        results = [future.result() for future in archives]
    rows = [r for batch, _ in results for r in batch] + [row for row, _ in receipts if row]
    audit = {spec[0]: result[1] for spec, result in zip(ARCHIVES, results)}
    audit["publisher_failures"] = [err for _, err in receipts if err]
    audit["pages_failed"] = pages_failed
    audit["candidates"] = dict(Counter(r["source"] for r in rows))
    families = defaultdict(list)
    for row in rows:
        if row["qualifies"]:
            families[row["family"]].append(row)
    first, rest = [], []
    seen = set()
    order = {"publisher": 0, "business": 1, "forum": 2}
    for family, candidates in sorted(families.items(), key=lambda item: (order[item[1][0]["source"]], item[0])):
        unique = []
        for row in sorted(candidates, key=lambda row: (row["variant"], row["member"] or "", row["url"])):
            if row["sha256"] in seen:
                continue
            seen.add(row["sha256"])
            unique.append(row)
        if unique:
            first.append(unique[0])
            rest.extend(unique[1:])
    if len(first) < target:
        rest.sort(key=lambda row: sha256(f"{row['family']}|{row['member']}".encode()).hexdigest())
    selected = (first + rest)[:target]
    selected = [row | {"id": f"PUB-{i:04}", "primary_family_example": i <= len(first)}
                for i, row in enumerate(selected, 1)]
    audit["qualified_families"] = dict(Counter(r["source"] for r in first))
    audit["selected"] = dict(Counter(r["source"] for r in selected))
    audit["target"] = target
    audit["selection"] = "One qualifying byte-distinct example per family first, then reproducibly ordered variants."
    return selected, audit


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=int, default=1200)
    args = parser.parse_args()
    rows, audit = collect(args.target)
    (ROOT / "data/source_manifest.jsonl").write_text(
        "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows), encoding="utf-8")
    (ROOT / "data/collection_receipt.json").write_text(
        json.dumps(audit, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(audit["candidates"], audit["qualified_families"], audit["selected"], flush=True)
    if len(rows) < args.target:
        raise SystemExit("Requested corpus size was not reached")
