# Redox targets and compound pairs · 12 December 2026

**Research status.** All 11 compounds have a source-linked inventory. The review covers selected molecular experiments. Six claims remain on hold. Neither the recent search nor the database leads have been exhaustively adjudicated. No human approval, activity ranking change or aqueous pair release was made.

[Evidence workbook](../../table/evidence/Antioxidant_Target_Evidence.xlsx) · [Pathway results](Redox_Target_GO_KEGG_Pilot.md) · [Pair workbook](../../table/evidence/Pairwise_Mechanism_Evidence.xlsx) · [Reproduction](Methods_and_References.md)

## What was checked

The [study inventory](../../table/evidence/Redox_Target_Evidence.csv) grew from 65 to 81 records and from 57 to 71 distinct primary DOIs. These counts include six holds, negative findings and non-redox contexts. Eleven paired reports share two DOIs with the study inventory, for 80 distinct primary DOIs across the two collections. A DOI can contain multiple interventions, readouts or compounds.

All 81 claims were checked against source metadata, compound, gene-role links, experimental direction, stated endpoint, locator and limitations. Europe PMC matched 78 rows and Crossref matched the remaining three. An indexed title alone was never used to fill a quantitative result. The [source audit](../../table/evidence/audit/Source_and_Eligibility_Checks.csv) records the latest check per claim. The resulting review scopes are disjoint at the record level.

| Latest source scope | Records | Interpretation |
|---|---:|---|
| Primary text or selected result passages | 26 | 13 primary text checks and 13 selected results checks |
| Local PDF | 12 | 11 text-level checks and one panel-level recheck |
| PDB plus published result text | 3 | Separate SLC37A4 structures |
| PDB plus abstract | 4 | Five other structural deposits across four records |
| Figure or table caption | 21 | Caption-level check only |
| Abstract | 14 | Previously recorded details may require full-text verification |
| Table excerpt | 1 | Quercetin and lipoxygenases. Keep substrate and assay distinctions. |

The first three rows account for **41 records from 35 DOI reports** with targeted original-text or panel checks this round. This count does not imply cover-to-cover review or independent duplicate extraction. Thirty-six DOIs had locally matched JATS files. The automated figure-number check cannot verify a panel's scientific content. The paper on rabbit intestinal cells first appeared on 19 December 2025. The [journal citation](https://doi.org/10.3390/antiox15010002) uses volume 15, issue 1 (2026). Both years are retained.

## Decisions that affect interpretation

- [Catechin hydrate](https://doi.org/10.1080/10715762.2018.1437914), Figs. 4–6. HO-1 increased in challenged human cells and fell from the injury-induced elevation in rat liver. NQO1, GCLC and GCLM are mapped with their species. Fig. 6D tests cell viability. The inhibitor comparison does not demonstrate a ROS rescue. [Rat PC12 cells](https://doi.org/10.3389/fphar.2024.1450211) distinguish KEAP1 thermal stabilization from downstream NRF2, HO-1, NQO1 and phospho-p65 responses.
- [Genistein and ACSL4](https://doi.org/10.1186/s11658-024-00667-6), Fig. 6J–M. Overexpression attenuated the redox phenotype. A separate ERα assay does not assign ACSL4 binding. [Endothelial experiments](https://doi.org/10.1017/S0007114512001110) link PPARγ and HO-1 interventions to viability. [Quercetin and HSPB1](https://doi.org/10.1186/s13048-026-01986-2), Fig. 4C–H, contribute a pro-oxidant cancer response.
- [Hesperidin](https://doi.org/10.1016/j.ejphar.2025.178100), Figs. 5B–E and 6F–G. Compound C and DCF support functional involvement of AMPK. The SPR construct and subunit composition are unresolved. No PRKAA assignment or affinity pooling. Local PDF SHA-256 `f3a9ee7729a127cdb85b5310967203216216ac3614d12f783006610ef40fa38e`.
- [Chlorogenic acid in aortas](https://doi.org/10.1177/0300060520985363), Fig. 4. The knockout comparison includes ROS and NO alongside a separate relaxation experiment. The [retinal study](https://doi.org/10.1007/s00210-026-05106-1) has a [correction](https://doi.org/10.1007/s00210-026-05252-6) for Fig. 4F. Row A16 uses functional STAT3 evidence. A linked protein-binding claim stays on hold. The three SLC37A4 structures have separate papers and one gene identity.
- [Myricetin and SIRT6](https://doi.org/10.1038/s41598-018-22388-5), Table 1. The 404 ± 20 µM EC50 and 7.7-fold maximum are attributes of one recombinant assay. The linked secondary source is not an independent replication.

## Coverage, gaps and statistical checks

The [coverage table](../../table/evidence/Target_Coverage_Audit.csv) records 894 PubMed and 399 Europe PMC compound links from the recent search. The intersection was 356, leaving 937 links to 887 provisional identifiers. Five PubMed records lacking a MED crosswalk were retrieved by ESummary. All five were preprints and four matched existing Europe PMC DOIs. The [screen](../../table/evidence/audit/Recent_Target_Search.csv) flags 32 preprint links for version checking and excludes two retracted records ([report 1](https://doi.org/10.1016/j.lfs.2024.122449), [report 2](https://doi.org/10.1016/j.ijbiomac.2025.144785)). Search flags guide review and cannot establish efficacy.

The [ChEMBL audit](../../table/evidence/audit/ChEMBL_Activity_Audit.csv) covers 8,192 activity IDs, 5,834 assay IDs, 1,592 document IDs and 1,048 target IDs. There are 3,029 single-protein activity rows and 83 possible duplicate flags across the whole set. The 121 priority compound–target leads represent 319 activities in 194 compound–target–document groups from 96 documents. The [dispositions](../../table/evidence/audit/Priority_Document_Dispositions.csv) include 90 groups awaiting panels, 43 requiring assay checks, 30 requiring original-source tracing and 25 missing source identifiers. These are screening decisions. PubChem contributed 26,423 rows including 2,792 active outcomes. BindingDB returned six affinity leads. CTD did not return usable structured results. The ascorbate GEO query reached the 10,000-return limit. No expression matrix was reanalysed. STRING returned 21 functional and 10 physical associations among the 13 queried proteins. Associations can overlap.

The [gene-role table](../../table/evidence/Gene_Regulation_Inventory.csv) has 219 unique claim–taxon–label–role assignments, including 185 with exact Gene IDs representing 117 species–gene combinations. There are 167 rows with a unique reviewed UniProt mapping, representing 104 distinct accessions. The [protein inventory](../../table/evidence/Protein_Target_Inventory.csv) contains 125 assignments across multiple evidence roles. Neither inventory is a direct-binding target count.

The 17 [reference files](../../table/evidence/audit/Redox_Target_Pathway_Reference_Manifest.json) matched their hashes. R independently reproduced 20,649 hypergeometric probabilities and BH adjustments across 78 tested families (absolute tolerance 1e-10). The other 12 of 90 families were too sparse for inference. The 20,708 overlapping-term rows include 59 descriptive rows. Human MAPK enrichment is sensitive to the direction and scope of the included experiments. See [DOI deletion and source-access sensitivity](Redox_Target_GO_KEGG_Pilot.md).

The 55 unique pairs have 11 experimental reports covering seven pairs. Four pairs have shared NFE2L2 dependency in separate studies. Only chlorogenic acid and gallic acid have both types of evidence in this collection. [Table 1-I, row AC](https://doi.org/10.3390/molecules171112657) labels the DPPH comparison synergic (44.96% versus 44.03%). Fig. 1 switches codes B and C relative to the table. We used the table key and corresponding results prose. The 0.93 percentage-point difference does not define the project endpoint. [Gallic acid with syringic acid](https://doi.org/10.3390/antiox11091784) fell below the calculated comparator in Tables 3 and 5. These observations remain method specific. C10 has an erratum to its Fig. 5 adhesion legend, separate from Fig. 1. The [pair matrix](../../figure/previews/reaction_network/Pairwise_Interaction_Map.svg) includes C11 as a further biological comparison. It does not change the set of seven pairs.

**Delivery checks.** The three Excel workbooks were reopened and compared with their data projections across 17 sheets, 14,921 values and 678 native DOI links. Spreadsheet checks passed for sheet order and error caches. The integrated figure uses 31 rows including two inflammation rows. Figure identifiers and source crosswalks remain distinct from counts of claims. The four PNG/SVG pairs are research previews.

**Highest-priority review.** Obtain full results for the three human dependency rows currently rechecked only at abstract level, [hesperetin–NFE2L2](https://doi.org/10.1016/j.intimp.2025.114123) and the [endothelial](https://doi.org/10.1080/15376516.2026.2627917) and [SCC15](https://doi.org/10.1177/09603271251323753) quercetin–SIRT3 comparisons. The [six holds](Redox_Target_GO_KEGG_Pilot.md#recent-source-follow-up) require compound identity, construct identity or original panels. The [open decisions](../../table/evidence/Target_Evidence_Exclusion.csv) include additional 2025–2026 abstract leads. No hold was converted to a confirmed molecular target by a database match.
