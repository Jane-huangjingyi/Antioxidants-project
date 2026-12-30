# Dietary antioxidants | Latest results

**24 compounds under review** · [Combined evidence workbook](06_manuscript/result/table/evidence/panel_24_v1/All_24_Evidence.xlsx) · [Added 12 workbook](06_manuscript/result/table/evidence/panel_24_v1/Added_12_Evidence.xlsx) · [Methods and results](06_manuscript/result/document/evidence/panel_24_v1/Methods_and_results.md) · [QC](07_quality_control/result/qc/panel_24_v1/QC.md)

[Study design and next actions](README.md#start-here) · [Original manuscript](06_manuscript/result/index.md) · [Reproduce the analysis](06_manuscript/README.md#panel-24-reproduction)

## 01 Research question and key findings

Which dietary compounds show reproducible molar antioxidant capacity, and which pairs merit testing in water? **Twelve compounds met the original rank-stability rule.** We added twelve to improve chemical class coverage. The resulting panel contains **21 candidates for evaluation, L-ascorbic acid as a comparator and two reserves**. The planned absorbance assay has yet to establish single-compound performance or mixture effects in the target buffer.

![From dietary sources to planned robotic testing](06_manuscript/result/figure/selection/panel_24_v1/dietary_antioxidant_workflow.png)

[Editable workflow](06_manuscript/result/figure/selection/panel_24_v1/dietary_antioxidant_workflow.svg) · [Drawing code](06_manuscript/code/29_panel_expansion/04_render_screening_overview.R)

| Question | Key result | Where to check |
|---|---|---|
| How broad was discovery? | 204 discovery records yielded 193 candidate profiles. Automated screening linked 185 profiles to at least one report. | [Register](06_manuscript/result/table/discovery/discovery_register.csv) · [Coverage](06_manuscript/result/table/evidence/01_candidate_report_coverage.csv) |
| How much literature was screened? | Machine screening covered 76,383 provisional records. Among 567 ORAC leads, 100 had an earlier scope record and 99 additional reports underwent PDF checks. The other 368 fall outside these two checks. | [Batch checkpoint](06_manuscript/result/table/evidence/audit/Fulltext_Batch_Summary.json) · [PDF scope](06_manuscript/result/table/evidence/audit/pdf_review/01_Local_PDF_Scope.csv) |
| What determined the ranks? | 125 molar ORAC-FL observations from 14 DOI reports supported 51 estimates. Twelve ranks stayed within ten places, 21 moved further and 18 became inestimable after a deletion. | [Rank decisions and DOIs](06_manuscript/result/table/selection/04_figure1_candidate_ranks.csv) |
| What did the 24-compound review add? | Twenty members had estimates in the original model. Four entered through class coverage without an estimate. The panel accounts for 74 of the original 125 observations. | [Class panel](06_manuscript/result/table/selection/panel_24_v1/01_class_panel.csv) · [Observations](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/20_model_observations.csv) |
| How much molecular evidence is available? | 119 mechanism and phenotype records from 105 DOI reports. Of 136 species-specific gene nodes, 106 linked to one compound and 30 to several. | [Study records](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/12_mechanism_evidence.csv) · [Gene nodes](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/25_gene_node_sharing.csv) |
| How much pathway evidence met the criteria? | 121 of 480 compound–pathway cells qualified across 18 compounds. Eight cells had functional evidence and 113 had organism-level readouts. | [Pathway matrix](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/07_pathway_framework_matrix.csv) |
| What is known about combinations? | 276 possible pairs, 153 with calculable pathway overlap, 17 with pair-specific study context and zero tested in the intended buffer. These categories overlap. | [Pairs](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/13_pairwise_evidence.csv) · [Sources](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/18_pair_sources.csv) |

**How to count the literature.** Five evidence tables for the combined panel reference **197 distinct DOI strings**. The [model reports](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/03_quantitative_report_crosswalk.csv) contribute 14, [organism-level observations](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/04_candidate_in_vivo_mechanism_evidence.csv) 42, eligible pathway cells 84, mechanism records 105 and pair sources 15. Fifty-two DOIs appear in more than one table. We counted each DOI once after case normalization, excluded two organism-level rows with no located DOI and retained provisional leads. This measures the cited evidence base across these tables. Only the 14 model reports supplied the first-round capacity estimates. Study independence and full-text eligibility require separate checks.

## 02 First-round screening

**Search coverage.** The main search window ran from 1 January 2020 through 17 November 2026. Earlier original studies also informed targeted extraction. The [database audit](02_identity_and_evidence/05_multidatabase_retrieval/Database_Coverage_Audit.md) records 65,248 PubMed IDs and 62,458 Europe PMC report keys. Their overlap covered 51,552 keys. Of 147,971 Web of Science hits, 500 were imported. Among these, 271 matched public records, 202 added provisional records and 27 awaited reconciliation. The intake therefore contained 76,383 provisional records including those 27 flags. Scopus and CNKI imports remain pending.

The screen used titles and abstracts for 65,424 records and titles alone for 10,959. Separating direct name matches from inherited associations corrected 3,664 record counts. Direct names occur in 28,688 records. The 55,527 compound–report links and 567 priority reports were unchanged. The [recall audit](06_manuscript/result/table/evidence/audit/Screening_Recall_Audit.json) rechecked 175 sampled records by machine, recovered cached abstracts for 526 title-only records and routed 1,168 supplemental leads separately. It identified 90 identifier conflicts involving 187 records, none in the priority queue. No automatic exclusions or human decisions were made in this audit.

**Where the model reports came from.** The [14-report crosswalk](06_manuscript/result/table/evidence/audit/Model_DOI_Recall_Audit.csv) links seven priority reports to 67 observations. Two additional reports in the search window contributed four observations and were flagged by the supplementary rules. Five earlier reports contributed 54 observations. These known sources test retrieval retrospectively. The model drew on targeted extraction and historical measurements. Among the 197 DOIs across the five panel tables, 28 matched the intake directly by DOI. An unmatched DOI alone cannot establish that a report was missed.

**Targeted source review.** Of 111 matched local reports, 12 had a prior scope record. The other 99 yielded [37 initial leads from 21 reports](06_manuscript/result/table/evidence/audit/pdf_review/02_ORAC_Extraction_Leads.csv). We checked [12 measurements from five reports](06_manuscript/result/table/evidence/audit/pdf_review/05_Priority_ORAC_Review.csv) and [25 from 16 more](06_manuscript/result/table/evidence/audit/pdf_review/06_Remaining_ORAC_Review.csv). The second group includes free controls in three reports previously excluded at title/abstract screening as formulation studies. No report in that group supplies two first-round comparators in one protocol. Nine of the original leads point to five members of the 24-compound panel.

**Two additional numerical leads.** A [second check of six figure and control records](06_manuscript/result/table/evidence/audit/pdf_review/07_Figure_and_Control_Review.csv) recovered WLP and ISW values from one article's results text. The [fragment annotations](06_manuscript/result/table/evidence/audit/pdf_review/08_Peptide_Ion_Check.csv) in Fig. 2 require clarification. The original screen remains reproducible. The follow-up now tracks **39 held leads from 22 reports**, with no change in the 14-report model. The [source audit](06_manuscript/result/table/evidence/audit/pdf_review/03_Local_PDF_Review_QC.md) describes the initial snapshot.

**What changes in the new sensitivity analysis?** The [paired molar test](03_candidate_selection/14_priority_orac_review/README.md) adds two observations from Cardullo et al. to a separate copy of the analysis. All 12 original candidates remain stable. The largest change in point rank is three places. A second study reports Trolox equivalents without an explicit sample concentration divisor. Caffeic acid moves from rank 10 to 13 using only its ratio to ferulic acid and to 23 if those two values are treated as molar. Under the combined assumptions, adding four observations gives 13 retained candidates including ferulic acid. Matched log RMSE decreases from 0.735249 to 0.733440, with lower error in only six of 14 held-out reports. Keep the first-round ranking for reporting until the scale and control provenance are resolved.

[Rank comparison](06_manuscript/result/table/selection/priority_orac_v1/01_Rank_Comparison.csv) · [Validation](06_manuscript/result/table/selection/priority_orac_v1/02_Scenario_Diagnostics.csv) · [Sensitivity figure](06_manuscript/result/figure/selection/priority_orac_v1/01_ORAC_Sensitivity.png) · [Editable SVG](06_manuscript/result/figure/selection/priority_orac_v1/01_ORAC_Sensitivity.svg)

**Which compounds are most sensitive to analysis choices?** Ten of the original twelve passed all 18 [dose and scale tests](03_candidate_selection/14_priority_orac_review/README.md#dose-and-scale-sensitivity). Genistein passed 15 and p-coumaric acid 17. Both exceeded the ten-place limit by one when they failed. Caffeic and ferulic acids each passed nine. Holding the original design fixed separated the effect of the dose readings from the change in protocol weighting. Counts describe overlapping analyses. They do not redefine the screening rule.

[Stability figure](06_manuscript/result/figure/selection/priority_orac_v1/02_Dose_and_Scale.png) · [SVG](06_manuscript/result/figure/selection/priority_orac_v1/02_Dose_and_Scale.svg) · [All 51 compounds](06_manuscript/result/model/selection/priority_orac_v1/04_Dose_and_Scale_Ranks.csv) · [18 tests](06_manuscript/result/table/selection/priority_orac_v1/06_Dose_and_Scale_Summary.csv) · [Fixed design](06_manuscript/result/table/selection/priority_orac_v1/07_Fixed_Design_Diagnostic.csv)

**Capacity and stability.** We ranked estimated molar ORAC-FL capacity in mol Trolox equivalents per mol compound. The [weighted regression](06_manuscript/result/document/manuscript/01_methods_working.md) fitted log capacity with compound effects and study–protocol offsets. A ridge penalty of 10 shrank the offsets. Inverse row counts balanced reports and a coefficient-of-variation multiplier downweighted high relative SD where reported. The target comparison was pH 7.4 at 37 °C. Shared compounds connected blocks with differing or incomplete protocols. Nineteen of 51 compounds had one model DOI and 32 had at least two.

Across five scenarios and conservative DOI-deletion bounds, retention required an estimable rank with a maximum absolute shift of **10 places**. Rosmarinic acid ranked first but ranged from 1 to 23 on one report. Quercetin ranked second and ranged from 1 to 9 on seven reports. L-ascorbic acid ranked 50th and ranged from 42 to 50 on seven reports. This rule selects rank stability across the full range of capacities.

**Validation.** In [whole-DOI holdout](06_manuscript/result/model/selection/02_whole_doi_validation.json), log-capacity RMSE fell from 0.595 to 0.518 on the same 81 observations. Across all 105 estimable holdout observations, the conditional model scored 0.735 against 0.776 for its matched baseline. The [separate structure Ridge analysis](06_manuscript/result/document/manuscript/02_results_working.md) used 36 flavonoids from one report and five scaffold groups. Its out-of-fold R² was −0.24. It contributed no ranks to the selected panel.

## 03 Chemical class coverage

The [selection workbook](06_manuscript/result/table/selection/panel_24_v1/Aqueous_Class_Panel.xlsx) records material identity, water data and rank diagnostics. Numbers in parentheses give the original rank among 51. A dash in the rank position means no model estimate. The two added peptides came from outside the original index.

| Class | Original 12 | Added 12 |
|---|---|---|
| Flavonols | Quercetin (2), myricetin (33) | Kaempferol (16) |
| Flavan-3-ols | Catechin (3) | Epicatechin (9), epigallocatechin (44) |
| Flavanones and derivatives | Hesperetin (5), hesperidin (22, reserve) | Naringenin (26) |
| Soy isoflavones | Genistein (14) | Daidzein (8), glycitein (–), daidzin (–, reserve) |
| Hydroxycinnamic acids and derivatives | p-Coumaric acid (36), chlorogenic acid (37) | Caffeic acid (10), ferulic acid (42) |
| Hydroxybenzoic acids | Gallic acid (48), syringic acid (49) | Protocatechuic acid (6) |
| Short peptides | Reduced glutathione (51) | Carnosine (–), anserine (–) |
| Comparator | L-Ascorbic acid (50) | — |

The [selection criteria](03_candidate_selection/13_aqueous_class_expansion/Methods_and_findings.md) separate rank stability from aqueous feasibility. Of the 21 candidates, eight have water data flagged for review, ten require water checks and three require peptide-specific review. Hesperidin and daidzin remain in reserve pending solubility and material checks.

![Chemical classes and review status](06_manuscript/result/figure/selection/panel_24_v1/aqueous_class_panel.png)

[Editable class figure](06_manuscript/result/figure/selection/panel_24_v1/aqueous_class_panel.svg)

## 04 Capacity and rank stability

Twenty panel members have an original model rank. The 74 observations in this subset are part of the original 125. Six additions exceeded the ten-place limit, two lost a rank under deletion and four have no estimate. [Model papers](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/03_quantitative_report_crosswalk.csv) · [Deletion sensitivity](06_manuscript/result/model/selection/panel_24_v1/deletion_sensitivity.csv)

The original deletion test used the 130-observation, 15-report protocol sensitivity set. Repeating deletion on the 125-observation, 14-report model set retained 12 compounds with **10 in common**. Genistein and chlorogenic acid left the retained set. Naringenin and epigallocatechin gallate (EGCG) entered. The panel contains epigallocatechin (EGC), a different compound. The [separate 129-observation trial](03_candidate_selection/12_evidence_expansion/README.md) awaits unit reconciliation. The first-round reference remains unchanged.

![Rank in the original model and range under perturbation](06_manuscript/result/figure/evidence/panel_24_v1/all_24/02_rank_stability.png)

[Editable SVG](06_manuscript/result/figure/evidence/panel_24_v1/all_24/02_rank_stability.svg)

## 05 Targets and reported responses

The [mechanism ledger](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/12_mechanism_evidence.csv) spans all 24 compounds. Its 119 records include 36 functional perturbations, 14 enzyme responses, 10 biophysical interactions, four cellular engagement observations, three structural observations, 15 readouts, four negative or context-dependent findings, five physical observations outside the redox question and 28 pending entries. These categories describe individual experiments. Use the evidence ID to locate the comparator, endpoint and source figure.

The [protein inventory](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/10_protein_inventory.csv) contains 146 records with 65 distinct reviewed UniProt accessions across mapped rows. It includes functional mediators and leads. The [organism-level inventory](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/04_candidate_in_vivo_mechanism_evidence.csv) contains 46 observations. The inventories can describe the same experiment from different perspectives.

![Twenty pathways and one example per compound](06_manuscript/result/figure/evidence/panel_24_v1/all_24/01_pathway_atlas.png)

[Editable SVG](06_manuscript/result/figure/evidence/panel_24_v1/all_24/01_pathway_atlas.svg)

![Experimental context and measured direction for each compound](06_manuscript/result/figure/evidence/panel_24_v1/all_24/04_target_routes.png)

[Editable SVG](06_manuscript/result/figure/evidence/panel_24_v1/all_24/04_target_routes.svg)

**Gene sharing.** Of 269 [role records](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/15_gene_roles.csv), 229 carried both taxonomy and Gene IDs. Counting each compound once per species and Gene ID produced 205 distinct links across 21 compounds and seven species. Epigallocatechin, ferulic acid and protocatechuic acid had no mapped node in this table. These 21 compounds differ from the 21 candidates for aqueous evaluation.

Of 136 nodes, **106 (77.9%)** linked to one compound and **30 (22.1%)** to several. Of the 30 shared nodes, 15 linked to two compounds and nine to three. Mouse *Nfe2l2* linked to nine compounds, human *NFE2L2* to eight and rat *Nfe2l2* to eight. These counts include readouts and provisional leads. Restricting human *NFE2L2* to functional redox dependence leaves four compounds, chlorogenic acid, hesperetin, myricetin and kaempferol.

![Gene nodes linked to one or multiple dietary compounds](06_manuscript/result/figure/evidence/panel_24_v1/all_24/06_gene_node_sharing.png)

[Editable SVG](06_manuscript/result/figure/evidence/panel_24_v1/all_24/06_gene_node_sharing.svg) · [Node key and DOIs](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/25_gene_node_sharing.csv) · [R code](06_manuscript/code/29_panel_expansion/05_render_gene_node_sharing.R)

## 06 Pathways and enrichment

The [20-pathway matrix](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/07_pathway_framework_matrix.csv) counts one cell per compound and pathway. The original 12 contributed 105 eligible cells and the additions contributed 16. KEAP1–NRF2/ARE and lipid peroxidation defense each had evidence for 13 compounds. Reactive oxygen species detoxification covered ten. Three hesperetin cells and two ferulic acid cells remain on hold. The two cohorts differ in review depth, so cell counts measure evidence coverage.

The strict human redox-dependence set contained **ACSL4, DUSP1, EGFR, HSPA1L, HSPB1, NFE2L2, SIRT3 and SIRT7**. At least two hits and Benjamini–Hochberg q ≤ 0.05 yielded six GO biological processes, seven molecular functions and one KEGG pathway. MAPK signaling involved DUSP1, EGFR, HSPA1L and HSPB1 (4/8 genes, q = 0.0326). It met the threshold in 9 of 13 report omissions and 4 of 8 gene omissions. The protective-direction subset gave q = 0.1647. This sensitivity limits the use of MAPK as a general mechanism for the panel. [Supported terms](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/17_supported_terms.csv) · [Omission checks](07_quality_control/result/qc/panel_24_v1/audit/omissions.csv)

![GO, KEGG and Reactome results with sensitivity analyses](06_manuscript/result/figure/evidence/panel_24_v1/all_24/05_pathway_tests.png)

[Editable SVG](06_manuscript/result/figure/evidence/panel_24_v1/all_24/05_pathway_tests.svg)

## 07 Combination evidence

The [276 pairs](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/13_pairwise_evidence.csv) comprise 66 within each group of twelve and 144 across groups. Among 153 pairs with calculable pathway overlap, 128 shared at least one eligible pathway and 25 shared none. The remaining 123 pairs lack sufficient coverage to compute overlap. Seven pairs share a species-specific redox dependency. No pair has a documented common binding target under the current criteria.

The [source ledger](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/18_pair_sources.csv) documents 17 pairs across 15 DOI reports, including carnosine and anserine co-administration added after the 16-pair selection snapshot. The other 259 pairs have no linked study context here. Six phenolic acid pairs contribute [24 mixture measurements](06_manuscript/result/table/evidence/panel_24_v1/audit/all_24/19_mixtures.csv) from one report. Eight fell above the reference band, eight below and five within ±5%. Three remain on hold for arithmetic discrepancies.

**First experimental question.** Does the direction of a mixture effect persist across concentrations in the same aqueous assay? Myricetin and kaempferol share human NFE2L2 dependence. Their [reported ABTS response](https://doi.org/10.3390/ijms241210070) changed from below to above the calculated reference between 0.1 and 0.2 mmol/L at equal volumes. DPPH remained below at both levels. The [planned 450 nm crocin assay](04_05_experimental_validation/README.md) requires checks of solubility, parent recovery, optical interference and probe response before matching mixtures to the corresponding single-agent doses. All 276 pairs await testing in this buffer. No pair has an assigned synergy or antagonism label for this endpoint.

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

[Table 5](06_manuscript/result/table/main/Table_5_Stability_Ranking_with_ORAC_Values.csv) now pairs first-round ranks, fitted values and observed summaries from the same 125 rows. The [original matrix](06_manuscript/result/table/main/Table_6_Pathway_Framework_Matrix.csv) contains 105 eligible cells out of 240. Figure 1C displays three separate hesperetin holds. The [expanded panel](06_manuscript/result/table/selection/panel_24_v1/01_class_panel.csv) retains its separate 24-compound scope. Run `python run_pipeline.py --manuscript` to regenerate the article from the distributed inputs.

**Reporting correction.** At `9402733`, the display combined the 125-row rank order with estimates from the 115-row Carthamus analysis and observed summaries from only 119 rows. Reconstructing all three from the 125-row first round changed the displayed estimates for all 51 modeled compounds. Thirteen absolute differences exceeded 10% of the previous display values. For example, syringic acid changed from 2.981 to 1.237557 mol TE/mol. The source ranks, deletion results, 12 retained compounds and expanded panel are unchanged. Use the corrected Table 5 for reporting. The other 142 profiles have blank ranks and estimates.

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

The [targeted update](03_candidate_selection/12_evidence_expansion/README.md) distinguishes the original checkpoint from the later [PDF inspection](06_manuscript/result/table/evidence/audit/pdf_review/03_Local_PDF_Review_QC.md). The [four-phenolic-acid trial](03_candidate_selection/12_evidence_expansion/Trial_Phenolic_Acid_Rank_Comparison.csv) contains 129 observations. The researcher confirmed use of the table units for the trial. Independence and eligibility remain open. The 130-row protocol sensitivity analysis uses a different cohort.

- The [2026-11-26 full-text tranche](02_identity_and_evidence/inputs/provenance/ORAC_Tranche1_Observations_2026-11-26.csv) logged 12 further scope records; its seven pure-compound rows remain held and no model input was released. The [P0 mechanism adjudication worksheet](06_manuscript/result/table/evidence/audit/P0_Mechanism_Adjudication_Worksheet_2026-11-26.md) prepares the quercetin, chlorogenic-acid and hesperetin review verdicts.

- [Candidate coverage](06_manuscript/result/table/evidence/01_candidate_report_coverage.csv)
- [Quantitative DOI crosswalk](06_manuscript/result/table/evidence/03_quantitative_report_crosswalk.csv)
- [Full-text batches](06_manuscript/result/table/evidence/audit/Fulltext_Batch_Summary.json)
- [Experimental validation plan](04_05_experimental_validation/README.md)

See the [research workflow](README.md) for inputs, handoffs and reproduction.
