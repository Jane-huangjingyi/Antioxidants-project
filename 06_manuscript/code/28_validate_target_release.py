"""Offline cross-file checks for the 2026-12-12 mechanism snapshot. Run after 27."""
import csv
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
RESULT = ROOT / "06_manuscript/result"
TABLE = RESULT / "table/evidence"
DOC = RESULT / "document/evidence"


def read(name):
    with (TABLE / (name + ".csv")).open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    assert rows and all(None not in row and None not in row.values() for row in rows), name
    return rows


def validate_references():
    m = json.loads((TABLE / "audit/Redox_Target_Pathway_Reference_Manifest.json").read_text(encoding="utf8"))
    for record in m["files"]:
        directory = ("12_target_update_2026-12-12" if record["file"].startswith("NCBI2Reactome")
                     else "09_GO_KEGG_reference_2026-12-08")
        path = ROOT / "download_raw" / directory / record["file"]
        with path.open("rb") as stream:
            assert hashlib.file_digest(stream, "sha256").hexdigest() == record["sha256"], path
    print("Pathway references verified", len(m["files"]))


def validate_sources():
    studies = read("Redox_Target_Evidence")
    audit = read("audit/Source_and_Eligibility_Checks")
    roles = read("Redox_Target_Gene_Evidence")
    by_id = {row["Evidence ID"]: row for row in studies}
    assert len(studies) == len(audit) == len(by_id) == 81
    assert len({row["doi"] for row in audit}) == 71
    assert set(by_id) == {r["evidence_id"] for r in audit} == {r["evidence_id"] for r in roles}
    assert len(roles) == len({(r["evidence_id"], r["tax_id"], r["symbol_or_label"], r["role"]) for r in roles}) == 219
    for row in audit + roles + read("audit/Structure_and_Ligand_Checks"):
        study = by_id[row["evidence_id"]]
        assert row["doi"].lower() == study["Primary DOI"].lower()
        assert row["compound"] == study["Compound"]
    assert sum(r["action"] == "HOLD" for r in audit) == 6
    assert all(r["grade"] == "F" for r in roles if r["role"] == "redox_dependency")
    screen = read("audit/Recent_Target_Search")
    assert len(screen) == 937 and len({r["identifier"] for r in screen}) == 887
    excluded = {r["doi"] for r in screen if r["screen"] == "Exclude retraction"}
    assert len(excluded) == 2 and excluded.isdisjoint({r["doi"] for r in audit})
    pairs = read("Pairwise_Mechanism_Evidence")
    comparisons = {r["code"]: r for r in read("audit/Pair_Experiment_Locators")}
    assert len(comparisons) == 11
    assert len(pairs) == len({frozenset((r["compound_1"], r["compound_2"])) for r in pairs}) == 55
    for row in pairs:
        assert row["assay_decision"] == "UNTESTED" and row["compound_1"] != row["compound_2"]
        refs = [comparisons[c] for c in row["experiment_ids"].split(";") if c]
        assert all({r["first"], r["second"]} == {row["compound_1"], row["compound_2"]} for r in refs)
        assert {r["doi"] for r in refs} == set(filter(None, row["pair_dois"].split(";")))
    assert sum(bool(r["experiment_ids"]) for r in pairs) == 7
    assert sum(bool(r["shared_dependency"]) for r in pairs) == 4
    print("Study identifiers, assay holds, gene roles and pairs verified")
    return {r["Figure A row"] for r in studies if r["Figure A row"]}


def validate_panels(rows):
    assert rows == {f"A{j:02d}" for j in range(1, 32)}
    crosswalk = (DOC / "Reaction_Network_Figure_Evidence.md").read_text(encoding="utf-8-sig")
    assert set(re.findall(r"^\| (A\d{2}) \|", crosswalk, re.M)) == rows
    for stem in ("antioxidant_reaction_network_combined", "reaction_network/antioxidant_target_evidence_map",
                 "antioxidant_go_kegg_target_pilot", "reaction_network/Pairwise_Interaction_Map"):
        svg = RESULT / "figure/previews" / (stem + ".svg")
        assert svg.with_suffix(".png").read_bytes().startswith(b"\x89PNG")
        labels = [e.text or "" for e in ET.parse(svg).iter() if e.tag.endswith("text")]
        assert labels and not any("\ufffd" in s for s in labels)
        if stem.endswith(("combined", "evidence_map")):
            assert all(labels.count(code) == 1 for code in rows)
    for p in [ROOT / "Latest_Results.md", *DOC.glob("Redox_Target*.md"), DOC / "Methods_and_References.md",
              DOC / "QC_Report.md", DOC / "Reaction_Network_Figure_Evidence.md", DOC / "Strong_Redox_Target_Evidence_Table.md"]:
        for target in re.findall(r"\]\(([^)]+)\)", p.read_text(encoding="utf-8-sig")):
            if not target.startswith(("http:", "https:", "#")):
                assert (p.parent / target.split("#")[0]).exists(), (p, target)
    print("Four PNG/SVG pairs, 31 source labels and local report links verified")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled")
    validate_references()
    validate_panels(validate_sources())
