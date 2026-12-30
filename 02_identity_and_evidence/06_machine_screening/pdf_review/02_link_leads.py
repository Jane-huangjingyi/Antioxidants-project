"""Create a review index from PDF leads. Never resolve identity or eligibility by name alone."""
import csv
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "00_project"))
from project_paths import ROOT, TAB_EVIDENCE, TAB_SELECTION

HERE = TAB_EVIDENCE / "audit/pdf_review"
# Only these explicit variants receive a single suggested comparison profile.
# Do not collapse derivatives, alternative stereoisomers or mixtures by substring.
SUGGEST = {
    "Ascorbic acid": ("L-Ascorbic acid", "CHECK_STEREOCHEMISTRY_AND_FORM"),
    "Chlorogenic acid (1)": ("Chlorogenic acid", "CHECK_STRUCTURE_AGAINST_FIGURE"),
    "Free curcumin (0 h)": ("Curcumin", "CHECK_FORM_AND_PAIRED_TIME"),
    "Free curcumin (24 h)": ("Curcumin", "CHECK_FORM_AND_PAIRED_TIME"),
    "Synthetic hydroxytyrosol": ("Hydroxytyrosol", "CHECK_MATERIAL"),
    "Free hydroxytyrosol": ("Hydroxytyrosol", "CHECK_MATERIAL"),
}


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def build():
    scope = {r["doi"]: r for r in read(HERE / "01_Local_PDF_Scope.csv")}
    profiles = {r["compound"].casefold(): r for r in read(TAB_SELECTION / "08_stability_ranking_with_values.csv")}
    assert len(profiles) == 193
    panel = {r["id"] for r in read(TAB_SELECTION / "panel_24_v1/01_class_panel.csv")}
    previous = read(ROOT / "02_identity_and_evidence/inputs/provenance/ORAC_Targeted_Observations_2026-11-23.csv")
    out = []
    for r in read(HERE / "02_ORAC_Extraction_Leads.csv"):
        label, d = r["compound_as_scoped"], r["doi"]
        name, match = SUGGEST.get(label, (label, "NAME_ONLY"))
        profile = profiles.get(name.casefold(), {})
        cid = profile.get("candidate_id", "")
        if not cid:
            match = "NO_UNAMBIGUOUS_NAME_LINK"
        reuse = [p for p in previous if p["doi"].lower() == d and p["candidate_id"] == cid
                 and p["raw_mean"] == r["reported_value"] and p["raw_error"] == r["reported_plus_minus"]]
        out.append(dict(
            extraction_priority=scope[d]["extraction_priority"], doi=d,
            pdf_page=r["pdf_page"], locator=r["locator"], compound_as_scoped=label,
            comparison_id=cid, comparison_profile=profile.get("compound", ""),
            link_basis=match, panel_24_comparison=("YES" if cid in panel else "NO") if cid else "",
            model_doi_for_profile=("YES" if d in profile["dois"].split(";") else "NO") if cid else "",
            prior_targeted_observation=("|".join(p["model_disposition"] for p in reuse)
                                        or "NO_EXACT_MATCH_IN_TARGETED_TABLE"),
            check_before_use=r["protocol_and_open_checks"], model_use=r["model_use"],
            human_review_status=r["human_review_status"], final_eligibility=r["final_eligibility"],
            change_applied=r["change_applied"]))
    assert len(out) == len({(r["doi"], r["compound_as_scoped"]) for r in out}) == 37
    assert all(r["model_use"] == "HOLD" and r["change_applied"] == "NO" for r in out)
    repeated = [r for r in out if r["prior_targeted_observation"].startswith("EXTERNAL_DIAGNOSTIC")]
    assert [(r["doi"],r["comparison_id"]) for r in repeated] == [("10.1016/j.enzmictec.2022.110111","AFF-0013")]
    out.sort(key=lambda r: (r["extraction_priority"], r["panel_24_comparison"] != "YES", r["doi"], r["compound_as_scoped"]))
    return out


if __name__ == "__main__":
    rows = build()
    with (HERE / "04_Lead_to_Profile_Review.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print("PDF comparison links", dict(Counter(r["link_basis"] for r in rows)))
