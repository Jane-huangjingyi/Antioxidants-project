# 02. Resolve identity and assess the available evidence

## Panel 24 evidence

The expansion [source records](inputs/panel_24_v1) separate [compound identity](inputs/panel_24_v1/compound_identity), [literature](inputs/panel_24_v1/literature), [target evidence](inputs/panel_24_v1/target_evidence) and [pair evidence](inputs/panel_24_v1/pair_evidence). The original 12-compound framework and earlier 11-compound molecular inventory remain fixed. See the [record-level assignments](inputs/panel_24_v1/target_evidence/studies.tsv) for the added compounds and glutathione.

For the existing release, use the [offline build](../06_manuscript/README.md#panel-24-reproduction). For new retrievals, work in a separate version with its own cache and input paths. The [ordered scripts](code/09_panel_expansion) perform literature and structure discovery (01), targeted open text acquisition (02), U1–U20 searches (03) and standardization (04). The optional 01_1 script records separate aging and solubility leads. Check the experimental scope in the study file before running [05](code/09_panel_expansion/05_pathway_enrichment.py). This step resolves organism-specific gene roles and recalculates GO, KEGG and Reactome using the frozen reference files. [06](code/09_panel_expansion/06_target_database_search.py) uses the resolved roles for UniProt and searches the omics databases. Run [07](code/09_panel_expansion/07_resolve_target_identifiers.py) to check identifier concordance and integrity flags. A search match alone confers no mechanistic assignment.

## Original workflow

Use the [database audit](05_multidatabase_retrieval/Database_Coverage_Audit.md) for retrieval denominators and [machine screening](06_machine_screening/README.md) for the current deduplicated report links, evidence roles and full-text batches.

Keep checked observations and versioned reference tables in [evidence provenance](inputs/provenance/results1_v1.0/README.md). Result tables are generated from these inputs and the current records. Keep new evidence and corrections in review intake until they are qualified for the intended analysis.

The numbered `code/` entry points resolve identity, screen the available database snapshots, summarize title and abstract evidence, and assemble full-text work batches. The [current coverage table](../06_manuscript/result/table/evidence/01_candidate_report_coverage.csv) and [DOI crosswalk](../06_manuscript/result/table/evidence/03_quantitative_report_crosswalk.csv) are the main reading files. See [review detail](inputs/provenance/Fulltext_Scope_Review.csv) for source locations and holds. Use the root `--literature` command to run the linked reporting and model steps in their required order.

Run `python 02_identity_and_evidence/code/01_build_evidence_profiles.py` after Step 01. The output is `results/candidate_evidence_profiles.csv`; chemical observations and later source closure have separate source-linked tables.

Identity requires reference CID, InChIKey and molecular formula. The committed PubChem refresh contains official property responses for the 20 review candidates and the two scope-gap compounds; other identities retain their explicitly dated legacy cache status. These are molecular references, not analytical confirmation of a purchased lot. Stereochemistry, salt/counterion, hydrate and purity must match the reagent used.

Food occurrence, identity, chemical assay evidence and biological validation are separate fields. Existing D1-D5 snapshot statuses are carried forward for the 157 covered candidates; profiles outside that snapshot are not assigned zero evidence. Confirmed independent study support comes from the latest preserved 6D closure, not metadata-deduplicated publication totals or experiment-row counts. Typed SD, unresolved sources and future-year metadata are kept visible. Missing sources and missing uncertainty are not repaired with secondary numbers.

Original mechanism relations, target confirmation, antioxidant relevance and human states remain in their original source tables. The new workflow applies none of the 257 historical proposals. AFF-0061 receives no validated-target credit from unapproved observations.

The [scientific source guide](Sources.md) links current inputs, source caches, mechanism review and governance records, frozen references and the dated full evidence catalogue. The current source document index covers all retained formats; the table index adds CSV field names and row counts. Journal metric gaps remain unverified, and journal impact factors do not enter selection.

**Manuscript link:** Methods 2, Table S1 and the observation/source registers support identity and evidence statements. No manuscript claim should exceed the checked source scope.

**Handoff.** Send source-located observations with material, endpoint, units and protocol qualification to [03 capacity modeling](../03_candidate_selection/README.md). Preserve ambiguous identities, secondary values and assay-specific endpoints in their checked evidence roles.
