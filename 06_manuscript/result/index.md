# Article Package — single viewing entry (result/)

## Current expansion for review

[All 24 evidence workbook](table/evidence/panel_24_v1/All_24_Evidence.xlsx) · [Added 12 workbook](table/evidence/panel_24_v1/Added_12_Evidence.xlsx) · [Class selection](table/selection/panel_24_v1/Aqueous_Class_Panel.xlsx) · [Pathway atlas](figure/evidence/panel_24_v1/all_24/01_pathway_atlas.png) · [All figures](../README.md#panel-24-review) · [Methods and results](document/evidence/panel_24_v1/Methods_and_results.md) · [QC](../../07_quality_control/result/qc/panel_24_v1/QC.md)

The extension keeps the original 12 and adds 12 for chemical coverage. The 24-compound panel has 121 eligible cells across 480 comparisons. The original 12 have 105 eligible cells out of 240, with three held cells shown separately. For the first-round analysis use Figure 1 and Tables 4–6. Tables 1–3 document earlier discovery and review decisions.

## Original manuscript

Start with the [Part 1 manuscript](document/manuscript/Manuscript_Part1_Nature_Communications.docx). Review the [14 model reports](table/evidence/audit/Model_DOI_Recall_Audit.csv) and [held PDF leads](table/evidence/audit/pdf_review/04_Lead_to_Profile_Review.csv) separately.
Canonical/process outputs remain in the stage folders and in `figure/selection|evidence|supplementary`, `table/selection|evidence|...`.
Run `python run_pipeline.py --manuscript` from the root to regenerate the package. The [environment guide](../../00_project/Environment.md) distinguishes distributed inputs and local retrieval files.

## Main figures (`figure/main/`)
| Figure | File | Content |
|---|---|---|
| Fig 1A | [flow](figure/main/figure1_A.flow_chart.png) | discovery/screening/verification flow |
| Fig 1B | [evidence+ranking](figure/main/figure1_B.evidence_screening_and_ranking.png) | evidence support + conditional ranks + retention |
| Fig 1C | [pathway framework](figure/main/figure1_C.pathway_framework.png) | 20-pathway × 12-candidate top-down framework |
| Fig 2 | [stability+ORAC dual-axis](figure/main/figure2_stability_orac_dualaxis_2026-11-30.png) | all 51 modeled compounds: rank shift (left) + observed/model ORAC (right) |

## Main tables (`table/main/`)
| Table | File | Content |
|---|---|---|
| 1 | [Discovery & selection flow](table/main/Table_1_Discovery_and_Selection_Flow.csv) | screening counts |
| 2 | [Provisional review panel](table/main/Table_2_Provisional_Review_Panel.csv) | 20 review slots |
| 3 | [Preview & frozen reference](table/main/Table_3_Preview_and_Frozen_Reference.csv) | frozen first-round reference |
| 4 | [Candidate ranks & stability](table/main/Table_4_Candidate_Ranks_and_Stability.csv) | 51-compound conditional ranks + ±10 stability |
| 5 | [Stability ranking + ORAC values](table/main/Table_5_Stability_Ranking_with_ORAC_Values.csv) | stability-priority order + observed/model ORAC |
| 6 | [Pathway framework matrix](table/main/Table_6_Pathway_Framework_Matrix.csv) | 240-cell pathway evidence |

## Article text (`document/manuscript/`)
- [Abstract / Introduction / Discussion / legends](document/manuscript/04_part1_manuscript_sections.md)
- [Part 1 Methods](document/manuscript/01_methods_working.md) · [Earlier workflow methods](document/manuscript/Methods.md)
- [Results](document/manuscript/02_results_working.md)
- [Earlier figure captions](document/manuscript/Figure_Captions.md)
- [Part 1 Word manuscript](document/manuscript/Manuscript_Part1_Nature_Communications.docx)

## Supporting / process (not main)
- `figure/selection/` capacity & queue diagnostics; `figure/evidence/` bottom-up pathway; `figure/supplementary/` legacy (3 groups).
- `table/selection|evidence|discovery|manuscript/` canonical + audit tables; `model/selection/` fit/validation; `qc/`, `validation/`.
