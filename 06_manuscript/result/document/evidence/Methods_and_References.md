# Molecular evidence for 11 dietary antioxidants

**Review snapshot · 12 December 2026** | [Study and target workbook](../../table/evidence/Antioxidant_Target_Evidence.xlsx) · [Pathways](Redox_Target_GO_KEGG_Pilot.md) · [Quality checks and open decisions](QC_Report.md)

We asked which compound–protein interactions were measured, which interventions changed a redox response, and which pairs were tested together. These questions require different experiments. The single-compound survey starts from the 11 selected substances, with glutathione retained as a reaction participant. The activity ranking and the original literature window remain fixed. This update is a targeted mechanism review.

## Source discovery and study selection

We retained earlier primary experiments and ran a targeted update from 1 January 2024 through 12 December 2026. [Script 18](../../../code/18_fetch_target_sources.py) records the compound aliases, Boolean expressions and fields. Each compound was combined with a redox block (redox, antioxidant, ferroptosis, oxidative stress or ROS) and an assay or intervention block (CETSA, DARTS, surface plasmon resonance, knockdown, silencing, knockout, siRNA, direct binding language, target engagement or proteomics). PubMed used publication date. Europe PMC used title/abstract and first publication date and excluded indexed reviews. DOI in lower case, then PMID, then source and identifier were used as successive keys. The [search ledger](../../table/evidence/audit/Recent_Target_Search.csv) preserves multiple compound links. An identifier is a discovery unit. Several records can describe one experiment.

The search concentrated on mechanistic papers with informative comparators. It can miss synonyms, assays described only in supplements and unindexed papers. Earlier evidence, reference reactions and original sources traced through reviews remain eligible outside this update window. No new WoS, CNKI or Scopus export was treated as complete. [PubMed search documentation](https://pubmed.ncbi.nlm.nih.gov/help/) · [Europe PMC](https://europepmc.org/RestfulWebService)

We reused the [7 December discovery snapshot](../../table/evidence/audit/Target_Database_Discovery_2026-12-07.json) for ChEMBL binding and functional assays, traced target components, assay flags and source identifiers, and recorded secondary citations separately. The priority subset uses a redox-related target-name filter, which can miss unexpected biology. The review also queried PubChem assay outcomes and the BindingDB structure service with PubChem SMILES and cutoff 1.0. These are leads for material and experiment checks. Check salt form, stereochemistry, source organism, construct, controls and original report before promoting any hit. Individual database activities, concentrations, rows and secondary citations do not add independent studies. [ChEMBL](https://www.ebi.ac.uk/chembl/) · [PubChem PUG REST](https://pubchem.ncbi.nlm.nih.gov/docs/pug-rest) · [BindingDB API](https://bindingdb.org/rwd/bind/BindingDBRESTfulAPI.jsp)

## From experiment to gene

The evidence key combines the compound and a distinct experimental claim. Companion rows share a DOI when the same paper contains multiple claims. Check **Studies** for material, perturbation, direction, model, endpoint, source panel and limit. Use **Mapped roles** for the role played by each gene or protein, and **Source checks** for the scope of the latest pass. A study-level direction describes the comparison in the paper. It need not apply to every measured gene. Negative findings, conflicting responses and unresolved material identities remain visible. Human adjudication is separate.

A physical interaction requires evidence about the tested protein. Changes in RNA, protein abundance, phosphorylation, localisation or antioxidant enzyme activity are recorded according to their actual endpoints. A redox dependency requires a perturbation with a measured redox outcome in the relevant model. Pharmacological inhibition can support a pathway-level interpretation even when a subunit cannot be assigned. A gene enters the strict analysis only if both the dependency role and the species-specific identifier are resolved. A measured downstream gene does not inherit the role of the perturbed gene. The [curation file](../../table/evidence/audit/Redox_Target_Gene_Curation.tsv) records each assignment. NCBI Gene and reviewed UniProt entries are matched within species. Unresolved paralogues and complexes remain unassigned. [NCBI Gene](https://www.ncbi.nlm.nih.gov/gene/) · [UniProt](https://www.uniprot.org/)

Eight [structure checks](../../table/evidence/audit/Structure_and_Ligand_Checks.csv) compare the deposited ligand component, source species and primary reference. Three SLC37A4 complexes have separate primary reports. For 21NP the published data-availability statement supplies the mapping because the PDB reference field still said "To be published". The transport assay remains outside redox enrichment. [9KV0 study](https://doi.org/10.1038/s41467-025-64464-1) · [9LL1 study](https://doi.org/10.1126/sciadv.adz8234) · [21NP study](https://doi.org/10.1371/journal.pbio.3003833)

We queried STRING separately for functional and physical associations among 13 specified human proteins, score at least 400, no added neighbours. The inputs were eight dependency genes, three direct interaction genes, ALOX5 and SIRT6. [STRING results](../../table/evidence/audit/STRING_Context.csv) provide protein context only. GEO, ArrayExpress and PRIDE returned [dataset leads](../../table/evidence/audit/Omics_Discovery.csv). Transcriptomic effects require exposure, control and sample verification before reanalysis. [STRING API](https://string-db.org/help/api/)

## Pair interpretation

All 55 unordered pairs were enumerated. For each pair we intersected species plus gene IDs within the same evidence role, independently of the [reported pair comparisons](../../table/evidence/audit/Pair_Experiment_Locators.csv). A shared dependency denotes separate single-compound experiments. C01–C10 index the reaction figure and supporting note. C11 adds [quercetin and catechin in liver models](https://doi.org/10.1016/j.jare.2024.01.030) to the pair workbook and matrix. Figure 2 compares 12.5 µM of each compound with 25 µM single arms in HepG2. Figures 4–5 and 7–9 investigate IKKα and FOXO3. Catechin stereochemistry is unresolved. The study cannot establish a mixture effect in the project assay.

For the planned aqueous endpoint, retain ratio, total concentration, solvent, pH, temperature, time and single-agent curves. Compare measured and prespecified additive expectations at matched component doses with uncertainty from independent runs. Check parent stability, colour, precipitation and probe interference separately. A faster disappearance of a reactant or a shared pathway alone gives no interaction sign. No combination has been approved from this review.

## Reproduction

From the repository root, use Python 3.11 or later with requests, an R installation with jsonlite, grid and svglite plus the plotting dependencies listed in the scripts, and the local reference files in the [manifest](../../table/evidence/audit/Redox_Target_Pathway_Reference_Manifest.json). This workflow uses local caches. A Git-only checkout needs those reference and API snapshots supplied separately. The Reactome file belongs in `download_raw/12_target_update_2026-12-12/`, the remaining pathway references in `download_raw/09_GO_KEGG_reference_2026-12-08/`. Current API responses may differ from the snapshots. Check hashes before comparing runs.

```sh
python 06_manuscript/code/13_build_strong_redox_target_table.py
python 06_manuscript/code/15_profile_redox_target_pathways.py
python 06_manuscript/code/17_build_redox_target_coverage.py
python 06_manuscript/code/23_audit_target_sources.py
Rscript 06_manuscript/code/12_render_target_evidence_map.R
Rscript 06_manuscript/code/14_render_integrated_reaction_network.R
Rscript 06_manuscript/code/16_render_target_pathway_pilot.R
Rscript 06_manuscript/code/24_validate_and_plot_pairs.R
python 06_manuscript/code/25_prepare_review_books.py
node 06_manuscript/code/26_export_review_books.mjs
python 06_manuscript/code/27_check_review_books.py
python 06_manuscript/code/28_validate_target_release.py
```

Scripts 18–22b refresh missing public responses in numeric order before step 23 when needed. They require the database request wrappers indexed by `DB_SKILLS` and network access. The Reactome all-level NCBI mapping can be supplied directly from the recorded URL. Retain the original cache when updating versions. Script 22b adds the PDB, PubMed preprint and paired-source checks after script 22. Script 23 completes the queue after step 17. Scripts 25–27 use Node with @oai/artifact-tool available to the module, Python lxml and openpyxl. Step 27 can also take a spreadsheet validation tools directory as its first argument. The evidence decisions in the dated JSON and TSV inputs require scientific review when changing the corpus. The scripts regenerate their projections without issuing new approvals. The file `Target_Review_2026-12-12.json` supplies the dated revisions and the Europe PMC publication years missing from the previous CSV. The workbook preserves the citation year, the year returned by the index and the first publication date separately. The index year denotes its publication-year field, not the date the database received a citation.
