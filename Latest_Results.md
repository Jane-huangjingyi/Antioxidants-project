# Dietary antioxidants | Latest results

**24 compounds under review** · [Combined evidence workbook](06_manuscript/result/table/evidence/panel_24_v1/All_24_Evidence.xlsx) · [Added 12 workbook](06_manuscript/result/table/evidence/panel_24_v1/Added_12_Evidence.xlsx) · [Methods and results](06_manuscript/result/document/evidence/panel_24_v1/Methods_and_results.md) · [QC](07_quality_control/result/qc/panel_24_v1/QC.md)

[Study design and next actions](README.md#start-here) · [Original manuscript](06_manuscript/result/index.md) · [Reproduce the analysis](06_manuscript/README.md#panel-24-reproduction)

## 01 Research question

Which defined dietary compounds have reproducible molar antioxidant capacity and merit evaluation in an aqueous absorbance assay? The panel contains 21 candidates for evaluation, L-ascorbic acid as a comparator and two reserves, hesperidin and daidzin. Experiments in the intended buffer remain pending.

## 02 First-round screening

The [193 candidate profiles](06_manuscript/result/table/evidence/01_candidate_report_coverage.csv) informed a targeted review. A conditional ORAC-FL model used 125 observations across 14 DOI reports and 51 compounds. [Twelve compounds](06_manuscript/result/table/selection/04_figure1_candidate_ranks.csv) retained estimable ranks within ten positions across the original scenarios and report deletions. Changing the deletion set retained ten of those twelve.

## 03 Chemical class coverage

The additions include soy isoflavones, other flavonoids, phenolic acids and two short peptides. The [selection workbook](06_manuscript/result/table/selection/panel_24_v1/Aqueous_Class_Panel.xlsx) records material identity, water data, classes and original rank diagnostics. See [selection criteria](03_candidate_selection/13_aqueous_class_expansion/Methods_and_findings.md) and the [24-compound class table](06_manuscript/result/table/selection/panel_24_v1/01_class_panel.csv).

![Chemical classes and review status](06_manuscript/result/figure/selection/panel_24_v1/aqueous_class_panel.png)

[Editable class figure](06_manuscript/result/figure/selection/panel_24_v1/aqueous_class_panel.svg)

## 04 Capacity and rank stability

Twenty panel members have an original model rank. The 74 observations in this subset are part of the original 125. Six additions exceeded the ten-place limit, two lost a rank under deletion and four have no estimate. [Model papers](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/03_quantitative_report_crosswalk.csv) · [Deletion sensitivity](06_manuscript/result/model/selection/panel_24_v1/deletion_sensitivity.csv)

![Rank in the original model and range under perturbation](06_manuscript/result/figure/evidence/panel_24_v1/all_24/02_rank_stability.png)

[Editable SVG](06_manuscript/result/figure/evidence/panel_24_v1/all_24/02_rank_stability.svg)

## 05 Targets and reported responses

The [mechanism ledger](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/12_mechanism_evidence.csv) contains 119 records from 105 DOI reports, including leads. Use the evidence ID to locate the original figure and comparator. The [protein inventory](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/10_protein_inventory.csv) and [gene inventory](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/11_gene_inventory.csv) distinguish measured changes, binding, functional interventions and pending assignments.

![Twenty pathways and one example per compound](06_manuscript/result/figure/evidence/panel_24_v1/all_24/01_pathway_atlas.png)

[Editable SVG](06_manuscript/result/figure/evidence/panel_24_v1/all_24/01_pathway_atlas.svg)

![Experimental context and measured direction for each compound](06_manuscript/result/figure/evidence/panel_24_v1/all_24/04_target_routes.png)

[Editable SVG](06_manuscript/result/figure/evidence/panel_24_v1/all_24/04_target_routes.svg)

## 06 Pathways and enrichment

The [20-pathway matrix](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/07_pathway_framework_matrix.csv) has 105 eligible cells among the original compounds and 16 among the additions. The strict human dependency set remains at eight genes. MAPK enrichment is sensitive to gene and study selection. [Supported terms](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/17_supported_terms.csv) · [Omission checks](07_quality_control/result/qc/panel_24_v1/audit/omissions.csv)

![GO, KEGG and Reactome results with sensitivity analyses](06_manuscript/result/figure/evidence/panel_24_v1/all_24/05_pathway_tests.png)

[Editable SVG](06_manuscript/result/figure/evidence/panel_24_v1/all_24/05_pathway_tests.svg)

## 07 Combination evidence

[All 276 pairs](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/13_pairwise_evidence.csv) include 144 cross-panel comparisons. The [source ledger](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/18_pair_sources.csv) documents 17 pairs, including human co-administration of carnosine and anserine added after the 16-pair selection snapshot. Three of 24 [mixture rows](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/19_mixtures.csv) have unresolved arithmetic. No combination is classified as synergistic or antagonistic for the intended buffer.

![Study context above the diagonal and pathway overlap below](06_manuscript/result/figure/evidence/panel_24_v1/all_24/03_pair_evidence.png)

[Editable SVG](06_manuscript/result/figure/evidence/panel_24_v1/all_24/03_pair_evidence.svg)

## 08 Added 12 only

[Workbook](06_manuscript/result/table/evidence/panel_24_v1/Added_12_Evidence.xlsx) · [Five PNG and SVG pairs](06_manuscript/result/figure/evidence/panel_24_v1/added_12) · [Subset-specific counts](06_manuscript/result/table/evidence/panel_24_v1/audit/added_12)

The 12 additions contribute 36 mechanism and phenotype records from 32 DOI reports. These rows are already included in the combined workbook.

## 09 Original 12 and prior molecular review

[Original 12-compound matrix](06_manuscript/result/table/evidence/Pathway_Framework_Matrix_2026-11-27.xlsx) · [Organism-level records](06_manuscript/result/table/evidence/04_candidate_in_vivo_mechanism_evidence.csv) · [Earlier 11-compound molecular review](06_manuscript/result/table/evidence/Antioxidant_Target_Evidence.xlsx)

The earlier molecular review omitted glutathione. The combined release restores it and preserves the historical assignments. Three hesperetin cells remain on hold because of the Figure 8A concern.

## 10 Methods, results and reproduction

[Expansion methods](06_manuscript/result/document/evidence/panel_24_v1/Methods_and_results.md) · [Figure and workbook scripts](06_manuscript/code/29_panel_expansion) · [Evidence workflow](02_identity_and_evidence/README.md#panel-24-evidence) · [Reproduction commands](06_manuscript/README.md#panel-24-reproduction) · [Validation](07_quality_control/result/qc/panel_24_v1/QC.md)

The original manuscript, tables and historical analyses remain available below.

### Manuscript Part 1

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

### Main tables (article package)

| Table | File |
|---|---|
| 1 Discovery & selection flow | [CSV](06_manuscript/result/table/main/Table_1_Discovery_and_Selection_Flow.csv) |
| 2 Provisional review panel | [CSV](06_manuscript/result/table/main/Table_2_Provisional_Review_Panel.csv) |
| 3 Preview & frozen reference | [CSV](06_manuscript/result/table/main/Table_3_Preview_and_Frozen_Reference.csv) |
| 4 Candidate ranks & stability | [CSV](06_manuscript/result/table/main/Table_4_Candidate_Ranks_and_Stability.csv) |
| 5 Stability ranking + ORAC values | [CSV](06_manuscript/result/table/main/Table_5_Stability_Ranking_with_ORAC_Values.csv) |
| 6 Pathway framework matrix | [CSV](06_manuscript/result/table/main/Table_6_Pathway_Framework_Matrix.csv) |

### Supporting component previews (supplementary)

| Panel | PNG | Editable SVG |
|---|---|---|
| Figure 1-1. Candidate discovery | [PNG](06_manuscript/result/figure/supplementary/legacy_panels/figure1-1_candidate_discovery.png) | [SVG](06_manuscript/result/figure/supplementary/legacy_panels/figure1-1_candidate_discovery.svg) |
| Figure 1-2. Literature screening | [PNG](06_manuscript/result/figure/supplementary/legacy_panels/figure1-2_literature_screening.png) | [SVG](06_manuscript/result/figure/supplementary/legacy_panels/figure1-2_literature_screening.svg) |
| Figure 2-1. Model validation | [PNG](06_manuscript/result/figure/supplementary/legacy_panels/figure2-1_model_validation.png) | [SVG](06_manuscript/result/figure/supplementary/legacy_panels/figure2-1_model_validation.svg) |
| Figure 2-2. Rank stability | [PNG](06_manuscript/result/figure/supplementary/legacy_panels/figure2-2_candidate_rank_stability.png) | [SVG](06_manuscript/result/figure/supplementary/legacy_panels/figure2-2_candidate_rank_stability.svg) |
| Pathway UpSet (top-down, solid) | [PNG](06_manuscript/result/figure/supplementary/legacy_panels/figure1_C_pathway_upset.png) | [SVG](06_manuscript/result/figure/supplementary/legacy_panels/figure1_C_pathway_upset.svg) |

figure1_A/B/C are independent part-figures delivered in assembly order (A→B→C; no composite). The [panel order](06_manuscript/03_figure1_panel_order.md) describes the scheme. Legacy component previews and the prior composite are preserved in [supplementary](06_manuscript/result/figure/supplementary/); the [component R script](06_manuscript/code/02_render_manuscript_panels.R) now exports there.

### Evidence status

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
