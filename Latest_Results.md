# Latest results

New to the project? Start with the [project handoff and next actions](README.md#start-here). The complete article package (main figures, main tables, Methods/Results text) is at [06_manuscript/result/index.md](06_manuscript/result/index.md).

## Manuscript Part 1

- [Part 1 manuscript (Word)](06_manuscript/result/document/manuscript/Manuscript_Part1_Nature_Communications.docx)
- [Methods](06_manuscript/result/document/manuscript/01_methods_working.md)
- [Results 1](06_manuscript/result/document/manuscript/02_results_working.md)
- [Candidate rank sensitivity](06_manuscript/result/table/selection/03_rank_sensitivity.csv) and [model validation](06_manuscript/result/model/selection/02_whole_doi_validation.json) from the expanded conditional analysis
- [Figure 1 panel order](06_manuscript/03_figure1_panel_order.md) and [component and conditional rankings](06_manuscript/result/table/selection/04_figure1_candidate_ranks.csv)
- [Compound evidence inclusion](06_manuscript/result/table/selection/05_compound_evidence_inclusion.csv) and [round comparison](06_manuscript/result/table/selection/06_round_rank_comparison.csv) document the first-round fit (125 observations, 14 DOI reports, 51 compounds). The separate [released Carthamus comparison](03_candidate_selection/12_evidence_expansion/run_carthamus_2026-11-27/Release_Record.json) increased the connected model from 113 to 115 observations and kept the same Top 20 membership within that comparison. [Update figure](06_manuscript/result/figure/selection/capacity_update_carthamus_2026-11-27.png).

- Figure 1 ordered independent parts A/B/C (no composite) | [A](06_manuscript/result/figure/main/figure1_A.flow_chart.png) | [B](06_manuscript/result/figure/main/figure1_B.evidence_screening_and_ranking.png) | [C](06_manuscript/result/figure/main/figure1_C.pathway_framework.png)
- figure1_A.flow_chart (detailed screening workflow) | [PNG](06_manuscript/result/figure/main/figure1_A.flow_chart.png) | [SVG](06_manuscript/result/figure/main/figure1_A.flow_chart.svg)
- figure1_B.evidence_screening_and_ranking | [PNG](06_manuscript/result/figure/main/figure1_B.evidence_screening_and_ranking.png) | [SVG](06_manuscript/result/figure/main/figure1_B.evidence_screening_and_ranking.svg)
- figure1_C.pathway_framework (provisional top-down pathway framework) | [PNG](06_manuscript/result/figure/main/figure1_C.pathway_framework.png) | [SVG](06_manuscript/result/figure/main/figure1_C.pathway_framework.svg)
- Main ranking figure: 51-compound stability + ORAC dual-axis | [PNG](06_manuscript/result/figure/main/figure2_stability_orac_dualaxis_2026-11-30.png) | [SVG](06_manuscript/result/figure/main/figure2_stability_orac_dualaxis_2026-11-30.svg)

## Main tables (article package)

| Table | File |
|---|---|
| 1 Discovery & selection flow | [CSV](06_manuscript/result/table/main/Table_1_Discovery_and_Selection_Flow.csv) |
| 2 Provisional review panel | [CSV](06_manuscript/result/table/main/Table_2_Provisional_Review_Panel.csv) |
| 3 Preview & frozen reference | [CSV](06_manuscript/result/table/main/Table_3_Preview_and_Frozen_Reference.csv) |
| 4 Candidate ranks & stability | [CSV](06_manuscript/result/table/main/Table_4_Candidate_Ranks_and_Stability.csv) |
| 5 Stability ranking + ORAC values | [CSV](06_manuscript/result/table/main/Table_5_Stability_Ranking_with_ORAC_Values.csv) |
| 6 Pathway framework matrix | [CSV](06_manuscript/result/table/main/Table_6_Pathway_Framework_Matrix.csv) |

## Supporting component previews (supplementary)

| Panel | PNG | Editable SVG |
|---|---|---|
| Figure 1-1. Candidate discovery | [PNG](06_manuscript/result/figure/supplementary/legacy_panels/figure1-1_candidate_discovery.png) | [SVG](06_manuscript/result/figure/supplementary/legacy_panels/figure1-1_candidate_discovery.svg) |
| Figure 1-2. Literature screening | [PNG](06_manuscript/result/figure/supplementary/legacy_panels/figure1-2_literature_screening.png) | [SVG](06_manuscript/result/figure/supplementary/legacy_panels/figure1-2_literature_screening.svg) |
| Figure 2-1. Model validation | [PNG](06_manuscript/result/figure/supplementary/legacy_panels/figure2-1_model_validation.png) | [SVG](06_manuscript/result/figure/supplementary/legacy_panels/figure2-1_model_validation.svg) |
| Figure 2-2. Rank stability | [PNG](06_manuscript/result/figure/supplementary/legacy_panels/figure2-2_candidate_rank_stability.png) | [SVG](06_manuscript/result/figure/supplementary/legacy_panels/figure2-2_candidate_rank_stability.svg) |
| Pathway UpSet (top-down, solid) | [PNG](06_manuscript/result/figure/supplementary/legacy_panels/figure1_C_pathway_upset.png) | [SVG](06_manuscript/result/figure/supplementary/legacy_panels/figure1_C_pathway_upset.svg) |

figure1_A/B/C are independent part-figures delivered in assembly order (A→B→C; no composite). The [panel order](06_manuscript/03_figure1_panel_order.md) describes the scheme. Legacy component previews and the prior composite are preserved in [supplementary](06_manuscript/result/figure/supplementary/); the [component R script](06_manuscript/code/02_render_manuscript_panels.R) now exports there.

## Evidence status

- **12 December 2026 · 11-compound mechanism update** | [Study evidence, roles and DOI links](06_manuscript/result/table/evidence/Antioxidant_Target_Evidence.xlsx) | [GO, KEGG and Reactome](06_manuscript/result/table/evidence/GO_KEGG_Enrichment.xlsx) | [All 55 pairs](06_manuscript/result/table/evidence/Pairwise_Mechanism_Evidence.xlsx)
- [Methods and references](06_manuscript/result/document/evidence/Methods_and_References.md) | [Review scope and open decisions](06_manuscript/result/document/evidence/QC_Report.md) | [Pair map](06_manuscript/result/figure/previews/reaction_network/Pairwise_Interaction_Map.png) | [Editable SVG](06_manuscript/result/figure/previews/reaction_network/Pairwise_Interaction_Map.svg)
- [11-compound target evidence table for Excel](06_manuscript/result/table/evidence/Redox_Target_Evidence.csv), [curation notes and DOI links](06_manuscript/result/document/evidence/Strong_Redox_Target_Evidence_Table.md), and [figure evidence by row](06_manuscript/result/document/evidence/Reaction_Network_Figure_Evidence.md). The research preview combines target evidence, reference redox reactions and measured pair effects. [PNG](06_manuscript/result/figure/previews/antioxidant_reaction_network_combined.png) | [Editable SVG](06_manuscript/result/figure/previews/antioxidant_reaction_network_combined.svg).
- [GO/KEGG/Reactome target pilot](06_manuscript/result/document/evidence/Redox_Target_GO_KEGG_Pilot.md), [gene-level DOI evidence](06_manuscript/result/table/evidence/Redox_Target_Gene_Evidence.csv) and [exploratory pathway statistics](06_manuscript/result/table/evidence/Redox_Target_Pathway_Pilot.csv). [PNG](06_manuscript/result/figure/previews/antioxidant_go_kegg_target_pilot.png) | [Editable SVG](06_manuscript/result/figure/previews/antioxidant_go_kegg_target_pilot.svg).
- [Full-text audit for chlorogenic acid and genistein](06_manuscript/result/document/evidence/Redox_Target_Fulltext_Followup.md) documents the correction, assay materials, panel-level evidence and unresolved claims.
- [December 10 redox target follow-up](06_manuscript/result/document/evidence/Redox_Target_Coverage_Followup.md) | [Per-compound coverage](06_manuscript/result/table/evidence/Redox_Target_Coverage_By_Compound.csv) | [ChEMBL source-review queue](06_manuscript/result/table/evidence/Redox_Target_Database_Review_Queue.csv).

- [In vivo mechanism evidence for the 12 retained candidates](06_manuscript/result/table/evidence/04_candidate_in_vivo_mechanism_evidence.md) and [DOI-linked evidence table](06_manuscript/result/table/evidence/04_candidate_in_vivo_mechanism_evidence.csv).

The [targeted evidence update](03_candidate_selection/12_evidence_expansion/README.md) records the scope checkpoint of 100 of 567 priority reports with a logged source-review scope. The [working Results](06_manuscript/result/document/manuscript/02_results_working.md) also describes subsequent targeted full-text work and the approved Carthamus release. The [conditional four-phenolic-acid trial](03_candidate_selection/12_evidence_expansion/Trial_Phenolic_Acid_Rank_Comparison.csv) tests one additional report using its table's stated unit. Figure 1A/B use the first-round model.

- The [2026-11-26 full-text tranche](02_identity_and_evidence/inputs/provenance/ORAC_Tranche1_Observations_2026-11-26.csv) logged 12 further scope records; its seven pure-compound rows remain held and no model input was released. The [P0 mechanism adjudication worksheet](06_manuscript/result/table/evidence/audit/P0_Mechanism_Adjudication_Worksheet_2026-11-26.md) prepares the quercetin, chlorogenic-acid and hesperetin review verdicts.

- [Candidate coverage](06_manuscript/result/table/evidence/01_candidate_report_coverage.csv)
- [Quantitative DOI crosswalk](06_manuscript/result/table/evidence/03_quantitative_report_crosswalk.csv)
- [Full-text batches](06_manuscript/result/table/evidence/audit/Fulltext_Batch_Summary.json)
- [Experimental validation plan](04_05_experimental_validation/README.md)

See the [research workflow](README.md) for inputs, handoffs and reproduction.
