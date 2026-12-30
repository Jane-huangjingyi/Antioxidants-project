# 06. Manuscript assembly

The complete article package (main figures, main tables, Methods/Results text) is at [06_manuscript/result/index.md](../06_manuscript/result/index.md). The [Part 1 manuscript (Word)](../06_manuscript/result/document/manuscript/Manuscript_Part1_Nature_Communications.docx) combines the [editable manuscript sections](04_part1_manuscript_sections.md), [Methods](01_methods_working.md), [generated Results 1](../06_manuscript/result/document/manuscript/02_results_working.md) and Figure 1 as ordered independent part-figures A/B/C (each PNG+SVG). See [Latest results](../Latest_Results.md) for the analysis data and diagnostics and the [historical release reference](../02_identity_and_evidence/inputs/provenance/results1_v1.0/README.md) for the prior snapshot.

From the repository root, run `python run_pipeline.py --manuscript` with the [listed dependencies](../00_project/Environment.md). It refits the model, rebuilds the display tables and manuscript, redraws the panels and checks the embedded images. It reuses the published screening and queue summaries. The separate `--literature` command needs local search files and source PDFs. To refresh only the text and Figure 1 from current tables, use the commands below.

```shell
python 06_manuscript/code/03_build_working_results.py
python 00_project/code/aggregate_article_package.py
Rscript 06_manuscript/code/06_render_screening_workflow.R   # figure1_A.flow_chart
Rscript 06_manuscript/code/04_render_figure1.R              # figure1_B.evidence_screening_and_ranking
Rscript 06_manuscript/code/07_render_figure1_C_pathway.R    # figure1_C.pathway_framework + supplementary UpSet
python 06_manuscript/code/05_build_part1_manuscript.py
```

Figure 1 is delivered as **independent part-figures in assembly order A→B→C** (no composite): [figure1_A.flow_chart](../06_manuscript/result/figure/main/figure1_A.flow_chart.png), [figure1_B.evidence_screening_and_ranking](../06_manuscript/result/figure/main/figure1_B.evidence_screening_and_ranking.png), [figure1_C.pathway_framework](../06_manuscript/result/figure/main/figure1_C.pathway_framework.png); the Word manuscript embeds them in this order. See the [panel order](03_figure1_panel_order.md). The [B figure script](code/04_render_figure1.R) exposes colors, labels, layout and export dimensions. Legacy component previews are regenerated with `Rscript 06_manuscript/code/02_render_manuscript_panels.R` into `06_manuscript/result/figure/supplementary/`.

The [detailed screening workflow](../06_manuscript/result/figure/main/figure1_A.flow_chart.png) (figure1_A) combines example terms from the assay, compound-class and named-compound search routes with the current review counts and first-round model. See the [database search syntax](../02_identity_and_evidence/05_multidatabase_retrieval/Stage2_Manual_Export_Handoff.md) and [synonym search log](../02_identity_and_evidence/05_multidatabase_retrieval/PubMed_CID_Alias_Query_Status.csv) for query details. Run `Rscript 06_manuscript/code/06_render_screening_workflow.R` with jsonlite and svglite to reproduce the 300 dpi PNG and [editable SVG](../06_manuscript/result/figure/main/figure1_A.flow_chart.svg).
**Tables and verification.** The main tables link to their owning step or the frozen Results 1 release. Supplementary and audit files live below `06_manuscript/result/table/`. Send the cited tables, figure panels and manuscript claims to [07 QC](../07_quality_control/README.md) with their source and generation commands. The [article check](../07_quality_control/code/05_validate_part1.py) tests the 125-row fit, 14-report recall crosswalk, [PDF lead register](result/table/evidence/audit/pdf_review/04_Lead_to_Profile_Review.csv), 105 eligible cells and three held cells in Figure 1C.

## Supporting descriptive analysis

Read [Methods](Methods.md), [generated descriptive Results](Results.md), [Figure captions](Figure_Captions.md) and [the claim map](../06_manuscript/result/table/manuscript/audit/Manuscript_Claim_Map.csv). Each claim identifies its input/code/output chain and its scientific status.

Run `python run_pipeline.py` to regenerate the supporting descriptive counts, Tables 1-3 and S1, Results and three figures. The optional review workbook is a filtered export from those source tables.

Methods and Results currently cover source-bounded discovery, identity references, evidence organization, selection sensitivity and assay preparation. Experimental dose-response, cellular benefit and causal mechanism Results require real data and scientific review. Do not turn planned procedures into past-tense claims that an experiment was performed.

## Panel 24 review

[24-compound atlas](result/figure/evidence/panel_24_v1/all_24/01_pathway_atlas.png) · [All 24 workbook](result/table/evidence/panel_24_v1/All_24_Evidence.xlsx) · [Added 12 workbook](result/table/evidence/panel_24_v1/Added_12_Evidence.xlsx) · [Methods and results](result/document/evidence/panel_24_v1/Methods_and_results.md) · [Quality checks](../07_quality_control/result/qc/panel_24_v1/QC.md)

The panel preserves the twelve compounds retained by the original rank-stability rule and adds twelve for class coverage. **Twenty** have positions in the original 51-compound ORAC-FL model. The panel includes **21 candidates for evaluation, L-ascorbic acid as a comparator and two reserves**, hesperidin and daidzin. Panel membership does not establish water compatibility or mixture performance.

The [screening overview](result/figure/selection/panel_24_v1/dietary_antioxidant_workflow.png) illustrates the sequence from food sources to planned validation. Edit the [SVG](result/figure/selection/panel_24_v1/dietary_antioxidant_workflow.svg) or regenerate it with the [R script](code/29_panel_expansion/04_render_screening_overview.R).

| Read in this order | Added 12 | All 24 | What to check |
|---|---|---|---|
| 01 Pathway atlas | [PNG](result/figure/evidence/panel_24_v1/added_12/01_pathway_atlas.png) · [SVG](result/figure/evidence/panel_24_v1/added_12/01_pathway_atlas.svg) | [PNG](result/figure/evidence/panel_24_v1/all_24/01_pathway_atlas.png) · [SVG](result/figure/evidence/panel_24_v1/all_24/01_pathway_atlas.svg) | Find the compound, read the example and use the key to look up its DOI. The matrix summarizes the full mapped set separately. |
| 02 Model and stability | [PNG](result/figure/evidence/panel_24_v1/added_12/02_rank_stability.png) · [SVG](result/figure/evidence/panel_24_v1/added_12/02_rank_stability.svg) | [PNG](result/figure/evidence/panel_24_v1/all_24/02_rank_stability.png) · [SVG](result/figure/evidence/panel_24_v1/all_24/02_rank_stability.svg) | Compare the estimated capacity with its rank range and missing estimates. |
| 03 Pairs | [PNG](result/figure/evidence/panel_24_v1/added_12/03_pair_evidence.png) · [SVG](result/figure/evidence/panel_24_v1/added_12/03_pair_evidence.svg) | [PNG](result/figure/evidence/panel_24_v1/all_24/03_pair_evidence.png) · [SVG](result/figure/evidence/panel_24_v1/all_24/03_pair_evidence.svg) | Read study counts above the diagonal and overlap below it. The full table includes 144 cross-panel pairs. |
| 04 Target routes | [PNG](result/figure/evidence/panel_24_v1/added_12/04_target_routes.png) · [SVG](result/figure/evidence/panel_24_v1/added_12/04_target_routes.svg) | [PNG](result/figure/evidence/panel_24_v1/all_24/04_target_routes.png) · [SVG](result/figure/evidence/panel_24_v1/all_24/04_target_routes.svg) | Follow each intervention to the measured node, biological setting and response. Arrows order the observations. |
| 05 GO and KEGG | [PNG](result/figure/evidence/panel_24_v1/added_12/05_pathway_tests.png) · [SVG](result/figure/evidence/panel_24_v1/added_12/05_pathway_tests.svg) | [PNG](result/figure/evidence/panel_24_v1/all_24/05_pathway_tests.png) · [SVG](result/figure/evidence/panel_24_v1/all_24/05_pathway_tests.svg) | Compare the strict perturbation set and the wider measured-node set. |
| 06 Gene sharing | Combined panel only | [PNG](result/figure/evidence/panel_24_v1/all_24/06_gene_node_sharing.png) · [SVG](result/figure/evidence/panel_24_v1/all_24/06_gene_node_sharing.svg) | Find a dot by row and column in the [node key](result/table/evidence/panel_24_v1/audit/all_24/25_gene_node_sharing.csv). Each entry in `compound_sources` links a compound to its evidence ID and DOI. |
| Source tables | [Four distinct summaries](result/table/evidence/panel_24_v1/audit/added_12) | [Master tables](result/table/evidence/panel_24_v1/audit/all_24) | The additions use the master records plus summaries 03, 06, 08 and 14. |

**Trace a result.** In either workbook open **Figure key** and copy the evidence ID to **Mechanisms**. The DOI, article link, source location, comparator and interpretation are in the same row. Use **Role links** for the taxon and Gene ID, **Gene roles** for the full inventory including readouts, and **Proteins** for the narrower subset. Read **In vivo** separately. A blank accession or rank stays unknown. For combinations use **Pairs**, then **Pair sources** and **Mixtures**. **Model papers** links directly to the observation IDs in **ORAC observations**.

The [original deliverables](result/index.md) include the unchanged [target workbook](result/table/evidence/Antioxidant_Target_Evidence.xlsx) and [retained-panel framework](result/table/evidence/Pathway_Framework_Matrix_2026-11-27.xlsx). The [class expansion](../03_candidate_selection/13_aqueous_class_expansion/Methods_and_findings.md) documents the separate selection step.

## Panel 24 reproduction

Run from the repository root. The offline build uses Python 3.12 with NumPy and Pillow, R with grid, jsonlite, svglite and rsvg, and Node with @oai/artifact-tool. The Python scripts and renderers read [the project paths](../config/paths.json). The current release reads the reviewed source snapshots and replays the full 51-compound fit before selecting the two views. The class and evidence workbooks refer to different review stages.

```powershell
$selection = '03_candidate_selection/13_aqueous_class_expansion/code'
$render = '06_manuscript/code/29_panel_expansion'
$qc = '07_quality_control/code'
.venv/Scripts/python.exe -B "$selection/02_build_class_panel.py"
.venv/Scripts/python.exe -B "$render/01_build_evidence_tables.py"
Rscript "$render/03_1_render_class_panel.R"
Rscript "$render/03_render_panel_figures.R"
Rscript "$render/04_render_screening_overview.R"
Rscript "$render/05_render_gene_node_sharing.R"
node "$render/02_1_build_class_workbook.mjs"
node "$render/02_build_evidence_workbooks.mjs"
.venv/Scripts/python.exe -B "$qc/03_validate_class_panel.py"
.venv/Scripts/python.exe -B "$qc/04_validate_panel_24.py"
```

If the local Node package is available only below `download_raw/panel24_v1/node_modules`, copy the two MJS files into `download_raw/panel24_v1` and call those copies with Node from the repository root. No raw exports or dependencies belong in Git.

Tables 01–24 are logical views. Table 21 is the [class panel](result/table/selection/panel_24_v1/01_class_panel.csv), and table 23 is the [shared peptide evidence](../02_identity_and_evidence/inputs/panel_24_v1/pair_evidence/peptide_checks.tsv). The remaining 22 master files live in [the all-panel audit folder](result/table/evidence/panel_24_v1/audit/all_24). Only [the four addition-specific summaries](result/table/evidence/panel_24_v1/audit/added_12) need separate files. The Figure key and both workbooks retain all compound-specific evidence. Use `--export-views` with the evidence table script to recreate all 48 CSV files locally under `download_raw/panel24_v1/views`. The new workbooks and figures require no exported subsets.

To update discovery or recalculate pathway statistics from the 17 reference files, follow the [evidence workflow](../02_identity_and_evidence/README.md#panel-24-evidence). The [study coding](../02_identity_and_evidence/inputs/panel_24_v1/target_evidence/studies.tsv) and [plot examples](../02_identity_and_evidence/inputs/panel_24_v1/target_evidence/figure_keys.tsv) specify source interpretation and representative endpoints. Raw search counts cannot recover these assignments.
