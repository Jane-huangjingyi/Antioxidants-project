"""Render working manuscript results from the current literature analysis."""
import csv
import json
from collections import Counter
from pathlib import Path

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "00_project"))
from project_paths import DOC, MODEL, TAB_EVIDENCE, TAB_SELECTION

EVIDENCE = TAB_EVIDENCE / "audit"
OUTPUT = DOC / "02_results_working.md"


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    screen = read_json(EVIDENCE / "Screening_QC.json")
    queue = read_json(EVIDENCE / "Fulltext_Batch_Summary.json")
    validation = read_json(MODEL / "02_whole_doi_validation.json")["models"]
    rank_rows = rows(TAB_SELECTION / "04_figure1_candidate_ranks.csv")
    decisions = Counter(r["validation_review_status"] for r in rank_rows)
    retained = [r["compound"] for r in rank_rows if r["validation_review_status"] == "RETAIN_STABLE_WITHIN_10"]
    names = ", ".join(retained[:-1]) + " and " + retained[-1]
    by_id = {r["candidate_id"]: r for r in rank_rows}
    asc, ros = by_id["AFF-0104"], by_id["AFF-0084"]
    prior = validation["prior"]
    current = validation["plus_2021_conditionally"]
    sensitivity = validation["plus_both_sensitivity"]
    pending = sum(queue["pending_routes"].values())
    reviewed = queue["priority_reports"] - pending
    controls = rows(EVIDENCE / "Model_DOI_Recall_Audit.csv")
    in_window = [r for r in controls if "2020-01-01" <= r["europe_pmc_first_publication"] <= "2026-11-17"]
    assert all(r["original_route"] != "NO_DIRECT_DOI_MATCH" for r in in_window)
    assert all(r["europe_pmc_first_publication"] < "2020-01-01" for r in controls if r not in in_window)
    pdfs = rows(EVIDENCE / "pdf_review/01_Local_PDF_Scope.csv")
    extra = [r for r in pdfs if r["extraction_priority"] != "PRIOR_SCOPE"]
    leads = rows(EVIDENCE / "pdf_review/02_ORAC_Extraction_Leads.csv")
    lead_dois = {r["doi"] for r in leads}
    assert len({r["doi"] for r in pdfs}) == len(pdfs) and len(extra) <= pending
    assert lead_dois <= {r["doi"] for r in extra}
    assert all(r["model_use"] == "HOLD" for r in leads)
    in_queue = sum(r["original_route"] == "HIGH_PRIORITY_ORAC_FULLTEXT" for r in controls)
    n_window = sum(int(r["model_observations"]) for r in in_window)
    assert len(controls) == len({r["doi"] for r in controls}) == current["dois"]
    assert sum(int(r["model_observations"]) for r in controls) == current["rows"]
    ranked = [r for r in rank_rows if r["conditional_rank"]]
    one_source = sum(int(r["conditional_orac_doi_reports"]) == 1 for r in ranked)
    shifts = decisions["HOLD_RANK_SHIFT_OVER_10"]
    absent = decisions["HOLD_RANK_UNAVAILABLE_AFTER_DOI_DELETION"]
    matrix = rows(TAB_EVIDENCE / "07_pathway_framework_matrix.csv")
    eligible = [r for r in matrix if r["solid_included"] == "YES"]
    grades = Counter(r["cell_state"] for r in eligible)
    other = Counter("HOLD" if r["cell_state"] in {"BODY_READOUT","FUNCTIONAL"} else r["cell_state"]
                    for r in matrix if r["solid_included"] != "YES")
    held = {(r["compound"],r["pathway_code"]) for r in matrix
            if r["integrity_flag"] == "FIG8A_CONCERN" and r["solid_included"] == "NO"}
    assert held == {("Hesperetin", u) for u in ("U1", "U4", "U6")} and len(held) == other["HOLD"]
    checks = rows(MODEL / "panel_24_v1" / "deletion_sensitivity.csv")
    common = sum(r["impact"] == "Both retain" for r in checks)
    assert len(ranked) == current["compounds"] == len(checks) == len(retained) + shifts + absent
    assert {r["compound"] for r in matrix} == set(retained)
    assert len(matrix) == len(retained) * 20 and all(not r["integrity_flag"] for r in eligible)
    assert len(eligible) == grades["FUNCTIONAL"] + grades["BODY_READOUT"]
    assert len(matrix) == len(eligible) + sum(other.values())
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(
        f"""# Results

## Literature coverage and quantitative evidence

We linked {screen["candidate_covered"]} of {screen["candidate_profiles"]} candidate profiles to at least one report (Fig. 1A). Automated screening covered {screen["provisional_intake_union"]:,} provisional records, including {screen["abstract_checked"]:,} with titles and abstracts and {screen["title_only"]:,} with titles alone. At the [source-review checkpoint](../../table/evidence/audit/Fulltext_Batch_Summary.json), {reviewed} of {queue["priority_reports"]} priority ORAC records had a documented review scope and {pending} awaited one. A [subsequent PDF audit](../../table/evidence/audit/pdf_review/03_Local_PDF_Review_QC.md) matched {len(pdfs)} reports, including {len(pdfs)-len(extra)} already scoped. Machine-assisted inspection of the other {len(extra)} identified {len(leads)} numerical leads in {len(lead_dois)} reports. All leads remained outside the fit pending verification. The [profile-level counts](../../table/evidence/01_candidate_report_coverage.csv) allow a report to contribute to multiple compounds.

We combined targeted original-source extraction with measurements recovered in earlier reviews. The conditional analysis included {current["rows"]} molar ORAC-FL observations across {current["compounds"]} compounds from {current["dois"]} DOI reports. Of the compounds, {one_source} relied on a single report. The protocol sensitivity set included {sensitivity["rows"]} observations from {sensitivity["dois"]} reports. Each DOI identifies a report, and experiment-level independence remains under review.

In a [retrospective check of model sources](../../table/evidence/audit/Model_DOI_Recall_Audit.csv), {len(in_window)} reports matched the search records by DOI and contributed {n_window} observations. The priority route captured {in_queue} of these reports. Supplementary screening flagged the other {len(in_window)-in_queue}. The remaining {len(controls)-len(in_window)} reports predated the search window and contributed {current["rows"]-n_window} observations. We used these known reports to check retrieval, independently of the assessment of predictive error.

## Prediction across reports and structural groups

Whole-report holdout allowed predictions for {current["scored"]} of {current["rows"]} observations. The model achieved a log-capacity RMSE of {current["rmse"]:.3f} compared with {current["matched_baseline"]:.3f} for the matched baseline. Across the {current["same_prior_test_rows"]} observations estimable in all three model versions, RMSE was {prior["same_prior_test_rmse"]:.3f} for the prior fit, {current["same_prior_test_rmse"]:.3f} for the conditional fit and {sensitivity["same_prior_test_rmse"]:.3f} for the protocol sensitivity fit. The [validation record](../../model/selection/02_whole_doi_validation.json) reports each denominator separately.

In the separate single-report structure analysis, scaffold-holdout RMSE was 0.945 for Ridge and 0.953 for the matched baseline. The out-of-fold R² was −0.24. We excluded structure-based predictions from candidate selection.

## Rank stability across model scenarios

The ten-position rule retained {len(retained)} of {len(ranked)} compounds (Fig. 1B). These were {names}. A further {shifts} moved beyond ten places and {absent} lost an estimable rank in at least one deletion. Rosmarinic acid ranked {ros["conditional_rank"]} but its range reached {ros["worst_rank_across_fits_and_deletions"]} under the original deletion scheme. Its rank became unavailable when the sole contributing report was omitted from the 14-report set. L-ascorbic acid ranked {asc["conditional_rank"]} with measurements from {asc["conditional_orac_doi_reports"]} reports. These examples distinguish capacity from stability in the [rank table](../../table/selection/04_figure1_candidate_ranks.csv).

Restricting deletions to the {current["dois"]} model reports retained {common} of the original {len(retained)} compounds. Genistein and chlorogenic acid left the set, while naringenin and epigallocatechin gallate entered. The [deletion analysis](../../model/selection/panel_24_v1/deletion_sensitivity.csv) preserves both definitions.

## Pathway evidence for the retained compounds

Of {len(matrix)} compound–pathway cells, {len(eligible)} met the evidence criteria (Fig. 1C). These comprised {grades["FUNCTIONAL"]} cells with functional evidence and {grades["BODY_READOUT"]} cells supported by organism-level readouts. We held {other["HOLD"]} additional hesperetin cells for a source-figure concern. The remaining cells contained {other["ABSTRACT_ONLY"]} abstract-only leads, {other["CELL_ONLY"]} cell-only findings and {other["NOT_REPORTED_IN_CHECKED_SET"]} instances with no qualifying report in the reviewed evidence. The [matrix](../../table/evidence/07_pathway_framework_matrix.csv) preserves the reported grade and eligibility separately. These associations describe biological context. They did not contribute to the chemical capacity estimates.
""",
        encoding="utf-8",
        newline="\n",
    )


if __name__ == "__main__":
    main()
