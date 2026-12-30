# Figure 1. Independent parts in assembly order

Figure 1 is delivered as **independent part-figures in assembly order A→B→C (no composite)**. Naming convention: `figure1_<Part>.<slug>.png` + `.svg` (editable vector pair). The current counts are 204 discovery records, 193 compound profiles, 76,383 provisional reports, 567 priority ORAC leads, 100 recorded review scopes and 467 pending; the conditional model uses 125 observations from 14 DOI reports across 51 compounds.

## figure1_A.flow_chart

The detailed screening workflow: compound discovery and database exports → title/abstract screening → full-text review → unit harmonization → conditional ORAC-FL fitting, with example search-term routes (assay, compound-class, named-compound), counts labeled by denominator, and a model-input box. Generator: [06_render_screening_workflow.R](code/06_render_screening_workflow.R). Standalone tall flow (10 × 14.7 in).

## figure1_B.evidence_screening_and_ranking

Left panel (literature evidence by compound: observed ORAC-FL percentile, typed-SD report fraction, distinct model DOI count) and right panel (conditional rank and stability). Shows the twelve retained candidates and two illustrative hold cases, ordered by conditional rank. Generator: [04_render_figure1.R](code/04_render_figure1.R). Data: [candidate rank table](../06_manuscript/result/table/selection/04_figure1_candidate_ranks.csv) (193 profiles, 51 fitted conditional ranks).

| Component | Value and order |
|---|---|
| B1 Observed relative ORAC-FL | Within each DOI and protocol block with at least two compounds, fraction below the candidate plus half the tied peers; median across blocks within each DOI, then across DOIs. Larger ranks higher. |
| B2 Documented uncertainty | Proportion of model DOI reports with an explicit SD; numerator and denominator shown. Auditable reporting dimension; quality-weighted rank pending. |
| B3 Research support | Distinct DOI reports in the conditional ORAC-FL model; wider search coverage and previously confirmed independent H-ORAC studies kept in separate columns. |

## figure1_C.pathway_framework (provisional)

The [matrix](result/table/evidence/07_pathway_framework_matrix.csv) crosses the original 12 retained compounds with [20 pathways](result/table/evidence/audit/Pathway_Universe_Curated.csv). The [renderer](code/07_render_figure1_C_pathway.R) uses `solid_included=YES` for the eligibility count and [supplementary intersections](result/figure/supplementary/legacy_panels/figure1_C_pathway_upset.png). Of 240 cells, **105 qualify** (7 functional, 98 organism-level readouts), 3 hesperetin observations are on hold, 18 are abstract leads, 9 have cell-only evidence and 105 lack a qualifying report. The three holds retain their observed grade in the source data. Neither bar series includes them. The [source verification](result/table/evidence/audit/Pathway_Fulltext_Verification_2026-11-27.csv) and [researcher decisions](result/table/evidence/audit/Researcher_Adjudication_Record.csv) have separate scopes. The combined 24-compound matrix is an extension and uses a different denominator.

## Assembly order (no composite)

The Word manuscript embeds [figure1_A](../06_manuscript/result/figure/main/figure1_A.flow_chart.png) → [figure1_B](../06_manuscript/result/figure/main/figure1_B.evidence_screening_and_ranking.png) → [figure1_C](../06_manuscript/result/figure/main/figure1_C.pathway_framework.png) in this order, each as an independent PNG+SVG pair; no composite image is produced. Future parts (e.g. figure1_D) append to this sequence. Generators: [06_render_screening_workflow.R](code/06_render_screening_workflow.R), [04_render_figure1.R](code/04_render_figure1.R), [07_render_figure1_C_pathway.R](code/07_render_figure1_C_pathway.R).

## Retention rule (unchanged)

Retain a candidate when every position in the combined fit-scenario and whole-DOI-deletion range is within ten places of its expanded conditional rank; hold candidates that exceed the limit or disappear in any deletion. Under the current snapshot, 12 of 51 candidates meet the joint criterion, 21 exceed the displacement limit and 18 lose their rank after at least one deletion. The first-round fit is anchored to commit `e4c300c`; the manuscript and primary ranking preserve that checkpoint.

## Supplementary previews

Legacy component previews (figure1-1 candidate discovery, figure1-2 literature screening, figure2-1 model validation, figure2-2 rank stability), the prior detailed screening workflow (figure1a) and the prior a/b/c composite are preserved in [supplementary/](../06_manuscript/result/figure/supplementary/). The [component R script](code/02_render_manuscript_panels.R) now exports to supplementary.
