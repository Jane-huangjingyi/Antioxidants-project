# Results

## Literature coverage and quantitative evidence

We linked 185 of 193 candidate profiles to at least one report (Fig. 1A). Automated screening covered 76,383 provisional records, including 65,424 with titles and abstracts and 10,959 with titles alone. At the [source-review checkpoint](../../table/evidence/audit/Fulltext_Batch_Summary.json), 100 of 567 priority ORAC records had a documented review scope and 467 awaited one. A [subsequent PDF audit](../../table/evidence/audit/pdf_review/03_Local_PDF_Review_QC.md) matched 111 reports, including 12 already scoped. Machine-assisted inspection of the other 99 identified 37 numerical leads in 21 reports. All leads remained outside the fit pending verification. The [profile-level counts](../../table/evidence/01_candidate_report_coverage.csv) allow a report to contribute to multiple compounds.

We combined targeted original-source extraction with measurements recovered in earlier reviews. The conditional analysis included 125 molar ORAC-FL observations across 51 compounds from 14 DOI reports. Of the compounds, 19 relied on a single report. The protocol sensitivity set included 130 observations from 15 reports. Each DOI identifies a report, and experiment-level independence remains under review.

In a [retrospective check of model sources](../../table/evidence/audit/Model_DOI_Recall_Audit.csv), 9 reports matched the search records by DOI and contributed 71 observations. The priority route captured 7 of these reports. Supplementary screening flagged the other 2. The remaining 5 reports predated the search window and contributed 54 observations. We used these known reports to check retrieval, independently of the assessment of predictive error.

## Prediction across reports and structural groups

Whole-report holdout allowed predictions for 105 of 125 observations. The model achieved a log-capacity RMSE of 0.735 compared with 0.776 for the matched baseline. Across the 81 observations estimable in all three model versions, RMSE was 0.595 for the prior fit, 0.518 for the conditional fit and 0.521 for the protocol sensitivity fit. The [validation record](../../model/selection/02_whole_doi_validation.json) reports each denominator separately.

In the separate single-report structure analysis, scaffold-holdout RMSE was 0.945 for Ridge and 0.953 for the matched baseline. The out-of-fold R² was −0.24. We excluded structure-based predictions from candidate selection.

## Rank stability across model scenarios

The ten-position rule retained 12 of 51 compounds (Fig. 1B). These were Quercetin, Catechin, Hesperetin, Genistein, Hesperidin, Myricetin, p-Coumaric acid, Chlorogenic acid, Gallic acid, Syringic acid, L-Ascorbic acid and Glutathione. A further 21 moved beyond ten places and 18 lost an estimable rank in at least one deletion. Rosmarinic acid ranked 1 but its range reached 23 under the original deletion scheme. Its rank became unavailable when the sole contributing report was omitted from the 14-report set. L-ascorbic acid ranked 50 with measurements from 7 reports. These examples distinguish capacity from stability in the [rank table](../../table/selection/04_figure1_candidate_ranks.csv).

Restricting deletions to the 14 model reports retained 10 of the original 12 compounds. Genistein and chlorogenic acid left the set, while naringenin and epigallocatechin gallate entered. The [deletion analysis](../../model/selection/panel_24_v1/deletion_sensitivity.csv) preserves both definitions.

## Pathway evidence for the retained compounds

Of 240 compound–pathway cells, 105 met the evidence criteria (Fig. 1C). These comprised 7 cells with functional evidence and 98 cells supported by organism-level readouts. We held 3 additional hesperetin cells for a source-figure concern. The remaining cells contained 18 abstract-only leads, 9 cell-only findings and 105 instances with no qualifying report in the reviewed evidence. The [matrix](../../table/evidence/07_pathway_framework_matrix.csv) preserves the reported grade and eligibility separately. These associations describe biological context. They did not contribute to the chemical capacity estimates.
