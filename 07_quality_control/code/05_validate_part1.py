"""Read-only cross-checks for the distributed first-round article and source audits."""
from collections import Counter
from pathlib import Path
import csv
import json
import re
import runpy
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile

if not __debug__:
    raise RuntimeError("Run validation with Python assertions enabled.")
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "00_project"))
from project_paths import ROOT, DOC, FIG_MAIN, MODEL, TAB_SELECTION, TAB_EVIDENCE, TAB_MAIN

AUDIT = TAB_EVIDENCE / "audit"
PDF = AUDIT / "pdf_review"
PDF_CODE = ROOT / "02_identity_and_evidence/06_machine_screening/pdf_review"


def read(p):
    with p.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def data(p):
    return json.loads(p.read_text(encoding="utf-8"))


def check_retrieval():
    screen = data(AUDIT / "Screening_QC.json")
    batch = data(AUDIT / "Fulltext_Batch_Summary.json")
    audit = data(AUDIT / "Screening_Recall_Audit.json")
    assert screen["provisional_intake_union"] == 76383 == screen["title_only"] + screen["abstract_checked"]
    assert sum(screen["machine_dispositions"].values()) == 76383
    assert screen["machine_dispositions"]["HIGH_PRIORITY_ORAC_FULLTEXT"] == batch["priority_reports"] == 567
    assert sum(batch["pending_routes"].values()) == 467
    assert audit["screen_version"] == screen["version"]
    assert audit["archive_comparison"]["priority_queue_and_batches_unchanged"]
    assert audit["archive_comparison"]["disposition_changes"] == 0
    assert audit["automatic_exclusions"] == audit["new_model_inclusions"] == 0
    assert not audit["final_systematic_inclusion_completed"]
    assert audit["machine_sample"]["rows"] == 175 and audit["machine_sample"]["human_decisions"] == 0
    gap = audit["original_title_only"]
    assert gap["remaining_without_accepted_abstract"] + gap["cached_abstracts_rescreened"] == screen["title_only"]
    assert audit["supplemental_review"]["queued"] == sum(audit["supplemental_review"]["by_signal"].values()) == 1168
    controls = read(AUDIT / "Model_DOI_Recall_Audit.csv")
    assert all(r["human_review_status"] == "NOT_REVIEWED" and r["change_applied"] == "NO" for r in controls)
    assert Counter(r["audit_route"] for r in controls) == audit["model_controls"]["audit_routes"]
    assert sum("2020-01-01" <= r["europe_pmc_first_publication"] <= "2026-11-17" for r in controls) == 9
    assert sum(r["audit_route"] == "PRIORITY_QUEUE" for r in controls) == 7
    runpy.run_path(str(PDF_CODE / "01_verify_pdf_review.py"))["verify_tables"]()
    earlier = ROOT / "03_candidate_selection/12_evidence_expansion"
    flagged = {r["doi"].lower() for r in read(earlier / "queue_oa_extraction_2026-11-27.csv") if r["oa"] == "NO"}
    matched = {r["doi"] for r in read(PDF / "01_Local_PDF_Scope.csv")}
    assert len(flagged & matched) == 110
    assert flagged - matched == {"10.1038/s41598-026-55780-7"}
    assert matched - flagged == {"10.1016/j.foodchem.2025.146338"}
    prior = read(ROOT / "02_identity_and_evidence/03_date_scoped_review/results/Original_ORAC_Source_Progress.csv")
    assert any(r["doi"] in flagged - matched and r["PMCID"] == "PMC13354551" and
               r["capacity_disposition"] == "BIOLOGICAL_MATRIX_CORRELATION_NO_LABEL" for r in prior)
    downloaded = {r["doi"].lower() for r in read(earlier / "capacity_downloads_verified_2026-11-27.csv")}
    assert len(downloaded) == 40 and downloaded <= matched
    links = runpy.run_path(str(PDF_CODE / "02_link_leads.py"))["build"]()
    assert links == read(PDF / "04_Lead_to_Profile_Review.csv")
    panel = [r for r in links if r["panel_24_comparison"] == "YES"]
    assert len(panel) == 9 and len({r["comparison_id"] for r in panel}) == 5
    return {r["doi"]: int(r["model_observations"]) for r in controls}


def check_model(controls):
    runpy.run_path(str(ROOT / "03_candidate_selection/code/32_verify_stability_values.py"))["check"]()
    prior = read(TAB_SELECTION / "01_connected_model_input.csv")
    extra = [r for r in read(TAB_SELECTION / "02_harmonized_observations.csv") if r["usage"] == "CONDITIONAL"]
    assert len(prior) == 119 and len(extra) == 6
    assert Counter(r["doi"] for r in prior + extra) == controls
    assert sum(r.get("error_type", r.get("error_definition")) in {"SD", "SD_TRIPLICATE_EXPERIMENTS"}
               for r in prior + extra) == 62
    m = data(MODEL / "02_whole_doi_validation.json")["models"]["plus_2021_conditionally"]
    assert [m[k] for k in ("rows", "dois", "compounds", "scored", "same_prior_test_rows")] == [125, 14, 51, 105, 81]
    assert [round(m[k], 3) for k in ("rmse", "matched_baseline", "same_prior_test_rmse",
                                     "prior_rmse_on_same_rows")] == [0.735, 0.776, 0.518, 0.595]
    ranks = read(TAB_SELECTION / "08_stability_ranking_with_values.csv")
    order = read(TAB_SELECTION / "07_stability_priority_ranking.csv")
    assert [(r["candidate_id"], r["priority_rank"]) for r in ranks] == [(r["candidate_id"], r["priority_rank"]) for r in order]
    assert sum(r["n_doi"] == "1" for r in ranks) == 19
    return {r["candidate_id"] for r in ranks if r["status"] == "RETAIN_STABLE_WITHIN_10"}


def check_article(retained):
    matrix = TAB_EVIDENCE / "07_pathway_framework_matrix.csv"
    for source, filename in [(TAB_SELECTION / "04_figure1_candidate_ranks.csv", "Table_4_Candidate_Ranks_and_Stability.csv"),
                             (matrix, "Table_6_Pathway_Framework_Matrix.csv")]:
        assert source.read_bytes() == (TAB_MAIN / filename).read_bytes(), filename
    cells = read(matrix)
    assert {r["candidate_id"] for r in cells} == retained
    assert len(cells) == len({(r["candidate_id"], r["pathway_code"]) for r in cells}) == 240
    assert Counter(r["cell_state"] for r in cells if r["solid_included"] == "YES") == {"FUNCTIONAL":7, "BODY_READOUT":98}
    assert all(r["solid_included"] == "NO" for r in cells if r["integrity_flag"])
    held = [r for r in cells if r["solid_included"] == "NO" and r["cell_state"] in {"FUNCTIONAL", "BODY_READOUT"}]
    assert len(held) == 3 and all(r["integrity_flag"] == "FIG8A_CONCERN" for r in held)
    assert {(r["compound"], r["pathway_code"]) for r in held} == {("Hesperetin", k) for k in ("U1","U4","U6")}
    panels = ["figure1_A.flow_chart", "figure1_B.evidence_screening_and_ranking", "figure1_C.pathway_framework"]
    with ZipFile(DOC / "Manuscript_Part1_Nature_Communications.docx") as z:
        text = "".join(ET.fromstring(z.read("word/document.xml")).itertext())
        assert len([f for f in z.namelist() if f.startswith("word/media/")]) == 3
        for n, panel in enumerate(panels, 1):
            assert z.read(f"word/media/image{n}.png") == (FIG_MAIN / (panel + ".png")).read_bytes(), panel
            labels = " ".join(ET.parse(FIG_MAIN / (panel + ".svg")).getroot().itertext())
            assert len(labels.strip()) > 100
        assert "105 of 240 cells eligible" in labels and "3 on hold" in labels
        for phrase in ["76,383", "125 molar ORAC-FL observations", "37 numerical leads in 21 reports",
                       "99 identified", "0.735", "0.518", "105 met the evidence criteria", "7 cells with functional evidence"]:
            assert phrase in text, phrase
    for item in DOC.glob("*.md"):
        for target in re.findall(r"\]\(([^)]+)\)", item.read_text(encoding="utf-8-sig")):
            if not target.startswith(("#", "https://", "http://", "mailto:")):
                assert (item.parent / target.partition("#")[0]).exists(), (item.name, target)


if __name__ == "__main__":
    check_article(check_model(check_retrieval()))
    print("PASS | screening controls, local PDF ledgers, model, matrices, embedded figures and article links")
