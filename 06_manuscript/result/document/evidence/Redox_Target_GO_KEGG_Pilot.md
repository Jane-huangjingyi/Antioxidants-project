# GO and KEGG pilot for dietary antioxidant targets

## Results

The pilot links 56 curated evidence records for 11 compounds to 131 gene-role rows. Of these rows, 100 map to an exact NCBI Gene identifier, representing 65 distinct species–gene pairs. The gene table retains uncertain identities, biomarkers, pathways, and source-level leads with their DOI and scope. An exact identifier resolves nomenclature. Experimental role determines eligibility for pathway analysis.

| Species | Experimental redox-dependency input | GO result | KEGG result |
|---|---|---|---|
| Human | 5 genes (EGFR, HSPA1L, NFE2L2, SIRT3 and SIRT7) | 2 BP and 11 MF terms with BH FDR ≤ 0.05 and at least 2 hits. No CC term met both conditions. | 0 of 365 tested pathways met both conditions. Nicotinate and nicotinamide metabolism had the lowest FDR among pathways with at least 2 hits (hsa00760, SIRT3 and SIRT7, FDR 0.0678). |
| Mouse | 3 genes (Bach1, Nfe2l2 and Tnk2) | No term met both conditions. | Only Nfe2l2 mapped to the KEGG background. Report overlap only. |
| Rat | 0 eligible genes in the dependency subset. Keap1 maps in the cellular-engagement subset. | Coverage and overlap only. | Coverage and overlap only. |

In the human strict set, protein deacetylation (GO:0006476, FDR 0.0299) and related NAD-dependent functions share the SIRT3 and SIRT7 hits. Ubiquitin protein ligase binding (GO:0031625, FDR 0.0108) has EGFR, HSPA1L and NFE2L2 as hits. Deleting either SIRT3 or SIRT7 removes 11 of the 13 GO terms from the two-hit, FDR ≤ 0.05 set. Adding AKR1B1 and ENO1 to the human dependency set still yields no KEGG pathway that meets both reporting conditions. The human physical-engagement subset contains only AKR1B1 and ENO1. The leave-one-gene-out table shows which annotation patterns depend on individual genes.

These results describe annotation overlap among targets selected from mechanistic articles. The genes were collected from experiments already focused on redox mechanisms. There is no common set of proteins that every included experiment screened, so the reference background is an exploratory database background. Results cannot assign a novel molecular target, infer activation direction, or predict synergy among the 55 compound pairs. SIRT3 also has model-dependent effects in the primary evidence table.

## Recent source follow-up

Seven recent leads remain in the evidence table with grade `P`. The full texts of the chlorogenic acid and genistein reports were recovered and checked against their plotted contrasts. The chlorogenic acid paper now contributes two functional records. Its direct binding claim remains on hold. Genistein moved to verified parallel readouts (`R`). These changes leave the species-specific GO and KEGG input gene sets unchanged. The [full-text audit](Redox_Target_Fulltext_Followup.md) records the exact panels, reagents and source hashes.

| Compound / lead | Verified scope and decision | Original source |
|---|---|---|
| Myricetin / PINK1 | The abstract reports SPR and shPINK1. Obtain the sensorgrams, protein construct, and phenotype rescue before upgrading. | [10.1016/j.phymed.2026.158009](https://doi.org/10.1016/j.phymed.2026.158009) |
| Hesperidin / AMPK | The abstract reports SPR and CETSA. Obtain the AMPK subunit or complex, engagement controls and ROS-under-perturbation panel. | [10.1016/j.ejphar.2025.178100](https://doi.org/10.1016/j.ejphar.2025.178100) |
| Chlorogenic acid / STAT3 binding | The correction replaces Fig. 4F after duplicated GPX4 and xCT blots were used in Figs. 4F and 8H. The replacement matches the current original PDF. The SPR catalog number identifies an antibody. Confirm the protein lot and construct, the MST reagent, and a residue-specific functional test before upgrading direct binding. | [Original article](https://doi.org/10.1007/s00210-026-05106-1) · [Correction](https://doi.org/10.1007/s00210-026-05252-6) |
| Quercetin / TCF3–ALOX15 | Publisher preview and abstract report genetic and transcriptional experiments. Obtain the exact reporter, ChIP, and rescue panels. | [10.1016/j.prp.2026.156696](https://doi.org/10.1016/j.prp.2026.156696) |
| Catechin / NFE2L2–SLC7A11–GPX4 | Methods identify Solarbio as supplier. The supplier lists multiple catechin stereoisomers. Request the reagent catalog or lot-linked identity before assigning the project (+)-catechin. | [10.3389/fnut.2025.1594708](https://doi.org/10.3389/fnut.2025.1594708) |
| Gallic acid / AMPK–FOXO3 | The abstract lists transcript-level outcomes. Verify which comparisons and assays support each readout. | [10.1007/s11033-026-12056-7](https://doi.org/10.1007/s11033-026-12056-7) |
| Vitamin C / AKT–NFE2L2–G6PD | The abstract describes high-dose tumour stress adaptation and a G6PD inhibitor. Obtain the formulation, intervention panels, and model-specific direction. | [10.1016/j.jbc.2026.113734](https://doi.org/10.1016/j.jbc.2026.113734) |

## Methods and reproduction

Each experimental role was curated from its evidence record. The main input accepts perturbations linked to a redox endpoint in the same experimental model. A separate cohort adds specified physical interactions or cellular engagement from the redox-focused table. A physical-engagement-only cohort checks how much signal remains under that narrower definition. One gene is counted once per cohort and species. Families, uncertain isoforms, non-redox interactions, downstream markers, ligands captured as products, and pending results remain in the gene evidence table. The pilot uses human, mouse and rat reference sets. It retains bovine, rabbit, worm and bacterial evidence in their experimental species.

The background for each species and resource is the set of protein-coding NCBI Gene records annotated to that source. GO annotations are matched to unique exact symbols, using the primary taxon and excluding `NOT` and `ND`. Positive annotations propagate through within-branch `is_a` and `part_of` relations. The archive packages individual GAF files with the dates recorded in their headers. The ontology’s internal release and the GAF header versions are included in the reference manifest. KEGG memberships come from the corresponding organism endpoint. For each source, terms with 5–500 annotated genes are tested using the upper-tail hypergeometric probability. Benjamini–Hochberg correction includes all tested terms, including zero-hit terms, separately for each cohort, species and source. Cohorts with fewer than three annotated input genes show overlap without a p value. A reporting threshold of two input hits and BH FDR ≤ 0.05 is used to summarise the pilot. These thresholds were selected for this analysis and are not experimental validation thresholds. [GO enrichment guidance](https://geneontology.org/docs/go-enrichment-analysis/) · [GO archive](https://release.geneontology.org/2026-08-05/) · [KEGG API](https://www.genome.jp/kegg/rest/)

Run the following from the repository root. The [reference manifest](../../table/evidence/audit/Redox_Target_Pathway_Reference_Manifest.json) records filenames, original data URLs, SHA-256 checksums and annotation coverage. The reference downloads reside in the ignored directory `download_raw/09_GO_KEGG_reference_2026-12-08/` and can also be supplied via `--reference-dir`. The R figure uses grid and svglite.

```shell
python 06_manuscript/code/13_build_strong_redox_target_table.py
python 06_manuscript/code/15_profile_redox_target_pathways.py
Rscript 06_manuscript/code/16_render_target_pathway_pilot.R
```

QC checked all reference SHA-256 values, reproduced the five analysis files byte for byte, and independently reproduced the 1,507 reported p values and BH adjustments in R. The figure text remains editable in the SVG.

[Gene evidence with NCBI identifiers and DOIs](../../table/evidence/Redox_Target_Gene_Evidence.csv) · [Inputs and coverage](../../table/evidence/Redox_Target_Pathway_Coverage.csv) · [GO/KEGG results](../../table/evidence/Redox_Target_Pathway_Pilot.csv) · [Leave-one-gene-out checks](../../table/evidence/Redox_Target_Pathway_Leave_One_Gene_Out.csv) · [PNG](../../figure/previews/antioxidant_go_kegg_target_pilot.png) · [Editable SVG](../../figure/previews/antioxidant_go_kegg_target_pilot.svg)
