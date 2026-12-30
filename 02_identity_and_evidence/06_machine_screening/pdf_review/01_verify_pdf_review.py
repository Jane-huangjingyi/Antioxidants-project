"""Audit the fixed Stage 2 local-PDF snapshot. Never alter an eligibility decision."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
from pathlib import Path
import re
import unicodedata

ROOT = Path(__file__).resolve().parents[3]
TABLES = ROOT / "06_manuscript/result/table/evidence/audit/pdf_review"
MARKER = re.compile(r"\borac|oxygen radical absorbance", re.I)
STATUS = {"human_review_status": "NOT_REVIEWED", "final_eligibility": "PENDING",
          "change_applied": "NO"}
PENDING = {"PENDING_NEW_SCOPE", "EXISTING_ACCESS_OR_SCOPE_QUEUE"}
PRIOR = {"SCOPED_REVIEW_THIS_BATCH", "REUSE_RECORDED_SCOPE"}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        yield from csv.DictReader(handle)


def verify_tables():
    scope = list(read(TABLES / "01_Local_PDF_Scope.csv"))
    leads = list(read(TABLES / "02_ORAC_Extraction_Leads.csv"))
    by_doi = {r["doi"]: r for r in scope}
    require(len(scope) == len(by_doi) == 111, "Snapshot requires 111 unique queue DOIs")
    require(len({r["pdf_sha256"] for r in scope}) == 111, "Duplicate PDF bytes")
    require(len({r["pdf_doi"] for r in scope}) == 111, "Unexpected PDF DOI multiplicity")
    for row in scope + leads:
        require(all(row[k] == v for k, v in STATUS.items()), "Decision status changed")
    require(len(leads) == len({(r["doi"], r["compound_as_scoped"]) for r in leads}) == 37,
            "Unexpected lead count or repeated material label within a report")
    by_report = defaultdict(list)
    for r in leads:
        d = r["doi"]
        require(d in by_doi and by_doi[d]["identity_check"] == "MATCH", f"Unmatched lead {d}")
        require(r["model_use"] == "HOLD" and r["reported_unit"] and r["locator"],
                f"Missing hold, unit or locator {d}")
        require(r["pdf_page"] in by_doi[d]["orac_marker_pages"].split("|"), f"Locator {d}")
        require(bool(re.fullmatch(r"\d+(?:\.\d+)?", r["reported_value"])), f"Value {d}")
        require(r["error_type"] in {"SD", "SEM", "UNRESOLVED", "NO_NUMERICAL_ERROR"},
                f"Error label {d}")
        require(bool(r["reported_plus_minus"]) == (r["error_type"] != "NO_NUMERICAL_ERROR"),
                f"Spread {d}")
        by_report[d].append(r)
    require(len(by_report) == 21, "Unexpected number of DOI reports with candidate numbers")
    for r in scope:
        d = r["doi"]
        require(re.fullmatch("[0-9a-f]{64}", r["pdf_sha256"]), f"Digest {d}")
        require(0 < int(r["anchor_pdf_page"]) <= int(r["pdf_pages"]), f"Page {d}")
        require(r["anchor_pdf_page"] in r["orac_marker_pages"].split("|"), f"Anchor {d}")
        require(r["queue_review_status"] in PRIOR | PENDING, f"Queue status {d}")
        require(r["readability"] == "TEXT_ON_ALL_PAGES", f"Readability {d}")
        require(int(r["lead_rows"]) == len(by_report.get(d, [])), f"Lead count {d}")
        require(d == r["pdf_doi"] and r["identity_check"] == "MATCH", f"Identity {d}")
        require(r["verified_key"] in {"DOI", "PMID"}, f"Filename key {d}")
        if r["alternate_key_status"] == "IDENTICAL_BYTES":
            require(r["alternate_pdf_sha256"] == r["pdf_sha256"] and r["alternate_pdf_doi"] == d,
                    f"Identical file {d}")
        elif r["alternate_key_status"] == "FIRST_PAGE_DOI_MISMATCH":
            require(r["alternate_pdf_doi"] in by_doi and r["alternate_pdf_doi"] != d
                    and re.fullmatch("[0-9a-f]{64}", r["alternate_pdf_sha256"]), f"Conflict {d}")
        else:
            require(r["alternate_key_status"] == "NONE" and not r["alternate_pdf_doi"]
                    and not r["alternate_pdf_sha256"], f"Unexpected alternate {d}")
        if r["queue_review_status"] in PRIOR:
            category = "PRIOR_SCOPE"
        elif r["scope_route"] == "QUANTITATIVE":
            require(d in by_report, f"Missing numeric lead {d}")
            category = "NUMERIC_PRIORITY"
        elif d in by_report:
            category = "NUMERIC_WITH_HOLD"
        elif r["scope_route"] in {"FORMULATION", "FIGURE_HOLD"}:
            category = "FIGURE_OR_CONTROL_PENDING"
        else:
            category = "OTHER_MATERIAL_OR_ENDPOINT"
        require(r["extraction_priority"] == category, f"Routing {d}")
    groups = Counter(r["extraction_priority"] for r in scope)
    require(groups == {"OTHER_MATERIAL_OR_ENDPOINT": 72, "FIGURE_OR_CONTROL_PENDING": 6,
                       "NUMERIC_PRIORITY": 5, "NUMERIC_WITH_HOLD": 16,
                       "PRIOR_SCOPE": 12}, "Scope totals changed")
    print("Public ledger PASS | 111 queue DOIs | 111 DOI matches | 37 leads from 21 reports")
    print(dict(groups))
    return by_doi, by_report


def one_directory(pattern):
    hits = [path for path in (ROOT / "download_raw").glob(pattern) if path.is_dir()]
    require(len(hits) == 1, f"Specify one private directory for {pattern}")
    return hits[0]


def numeric_match(text, lead):
    # Some PDF fonts encode the plus/minus sign as a control character.
    pattern = r"(?<![\d.])" + re.escape(lead["reported_value"])
    if lead["reported_plus_minus"]:
        pattern += r"\s*[\x06±]\s*" + re.escape(lead["reported_plus_minus"])
    return re.search(pattern + r"(?!\d)", text.replace(",", "")) is not None


def verify_sources(by_doi, by_report, queue, directory):
    import pymupdf

    queue = queue or one_directory("07*/stage2_machine_screening")
    directory = directory or one_directory("01*")
    batches = list(read(queue / "ORAC_Fulltext_Batches.csv"))
    require(len(batches) == 567, "Expected the 567-report queue snapshot")
    pmids = {r["article_key"]: r["pmid"] for r in read(queue / "Report_Screening.csv")}
    filenames = defaultdict(set)
    for row in batches:
        doi = row["doi"].strip().lower()
        pmid = pmids.get(row["article_key"], "")
        if doi:
            filenames[doi.replace("/", "")].add(doi)
        if pmid:
            filenames[pmid].add(doi)
        if doi in by_doi:
            require(row["review_status"] == by_doi[doi]["queue_review_status"] and
                    pmid == by_doi[doi]["pmid"], f"Queue changed {doi}")

    seen, alternates = set(), set()
    pages_checked = markers_checked = text_numbers = image_only = 0
    for path in sorted(directory.glob("*.pdf")):
        matches = filenames.get(path.stem.lower())
        if not matches:
            continue
        require(len(matches) == 1, "Ambiguous filename key")
        d = next(iter(matches))
        require(d in by_doi, f"Different snapshot for {d}")
        row = by_doi[d]
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        key = "PMID" if path.stem == row["pmid"] else "DOI"
        if key != row["verified_key"]:
            require(d not in alternates and digest == row["alternate_pdf_sha256"],
                    f"Alternate SHA-256 {d}")
            alternates.add(d)
            with pymupdf.open(path) as doc:
                first = re.sub(r"\s+", "", unicodedata.normalize("NFKC", doc[0].get_text())
                               .replace("\xad", "").lower())
            require(row["alternate_pdf_doi"] in first and
                    (d in first) == (row["alternate_key_status"] == "IDENTICAL_BYTES"),
                    f"Alternate DOI {d}")
            continue
        require(d not in seen and digest == row["pdf_sha256"], f"SHA-256 or duplicate {d}")
        seen.add(d)
        with pymupdf.open(path) as doc:
            text = [re.sub(r"\s+", " ", unicodedata.normalize("NFKC", p.get_text())
                           .replace("\xad", "")).strip() for p in doc]
        pages_checked += len(text)
        require(len(text) == int(row["pdf_pages"]) and all(text), f"PDF text {d}")
        first = re.sub(r"\s+", "", text[0].lower())
        for key in {d, row["pdf_doi"]}:
            found = bool(re.search(re.escape(key) + r"(?![0-9])", first))
            require(found == (key == row["pdf_doi"]), f"First-page DOI check {d}")
        markers = [str(j) for j, page in enumerate(text, 1) if MARKER.search(page)]
        markers_checked += len(markers)
        require("|".join(markers) == row["orac_marker_pages"], f"ORAC markers {d}")
        for lead in by_report.get(d, []):
            if numeric_match(text[int(lead["pdf_page"]) - 1], lead):
                text_numbers += 1
            else:
                require(lead["check_mode"] == "PAGE_IMAGE" and d == "10.1021/acs.jmedchem.0c01940",
                        f"Check source table {d} {lead['compound_as_scoped']}")
                image_only += 1
    require(seen == set(by_doi), "Some PDFs did not match the queue")
    require(alternates == {d for d, r in by_doi.items() if r["alternate_key_status"] != "NONE"}
            and len(alternates) == 2, "Alternate paths changed")
    print("113 paths | 1 byte-identical alternate | 1 misnamed alternate held")
    print(f"Private replay PASS | {pages_checked} PDF pages | {markers_checked} marker pages")
    print(f"Numeric strings on cited pages {text_numbers} | image-only table cells {image_only}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local", action="store_true", help="Reopen local PDFs and private queue")
    parser.add_argument("--queue", type=Path, help="Directory containing both queue CSV files")
    parser.add_argument("--pdfs", type=Path, help="Local PDF directory")
    args = parser.parse_args()
    by_doi, by_report = verify_tables()
    if args.local:
        verify_sources(by_doi, by_report, args.queue, args.pdfs)


if __name__ == "__main__":
    main()
