# Machine-assisted literature screening and numeric priority readiness

Start with the [Methods draft](../../06_manuscript/01_methods_working.md) and [screening counts](../../06_manuscript/result/table/evidence/audit/Screening_QC.json). The current corpus comprises the PubMed export, the Europe PMC route snapshot and the available WoS batch. The screen performs title/abstract triage and routes pending evidence. Full-text eligibility, independent experiment adjudication and final systematic inclusion remain open.

## Corrected screening and recall checks

Version 0.2.1 counts a candidate only when the text contains an unambiguous matched name. Looking up a historical association formerly added an empty name key. Rechecking 76,383 provisional records corrected 3,664 counts and reduced the number with one or more direct name hits from 30,513 to 28,688. The 55,527 compound–report links, original routing decisions, 567 priority records and full-text batches matched the archived files. The priority route was determined before the faulty count was calculated.

The [recall audit](../../06_manuscript/result/table/evidence/audit/Screening_Recall_Audit.json) keeps two routes separate. The database screen began with 76,383 provisional records, including 10,959 screened by title alone. Targeted source retrieval and earlier reviews also contributed evidence. Of 197 distinct DOI strings linked to five panel tables, 28 directly matched an intake DOI. This included 9/14 model, 2/42 organism, 11/84 pathway, 10/105 mechanism and 3/15 combination DOIs. Tables overlap. The pathway denominator includes every cited DOI in an eligible cell, including supporting leads. An absent DOI match can reflect a different date range, source route or missing identifier.

The [14 model controls](../../06_manuscript/result/table/evidence/audit/Model_DOI_Recall_Audit.csv) cover 125 observations. For each control the script checks the original Europe PMC record by file, position, DOI and publication year. It reports `pubYear`, `firstPublicationDate` and `firstIndexDate` separately. Five reports (54 observations) had first-publication dates before 2020. Of nine dated within the main window, seven (67 observations) entered the original priority queue. Two (four observations) were initially low priority and now trigger supplemental checks through an [assay comparison](https://doi.org/10.3390/ijms26157069) and an [ORAC mention](https://doi.org/10.3390/molecules29102370). These known papers informed the audit rules. Recovery is a regression check and cannot estimate sensitivity on unseen studies.

## Additional review routes

The supplemental search flags ORAC variants, fluorescein with AAPH, ABAP or peroxyl terminology, and titles comparing antioxidant assays. No compound name is required. It runs on the original low-priority records and all records originally screened by title alone. Retraction, correction and identifier holds take priority. Among the original 175 deterministically sampled records (25 per stratum), 12 name counts changed and one low-priority record triggered an assay-comparison check. The sample still requires human review. Its equal allocation across unequal strata precludes interpreting the unweighted flag proportion as a population error rate.

Of the 10,959 title-only records, 10,898 came solely from Europe PMC. The route used a lite export. A separate pass checked 241 local Europe PMC core files. It required an unambiguous DOI, PMID or exact database accession with a matching normalized title and concordant identifiers. The pass recovered 526 abstracts, including 24 named ORAC leads. Another 10,433 records still lack an accepted abstract, including 23 ambiguous matches. The 526 are a subset of the original title-only denominator. Their abstract signals do not replace the archived decisions.

The supplemental queue contains 1,168 records, with 973 flagged by ORAC or probe terms and 195 by comparison titles. It draws 1,068 from the low-priority route and 100 from the title-only set. These are review leads. Co-mention cannot establish pure-compound capacity. The queue prioritizes named ORAC leads recovered from cached abstracts. No additions entered the model.

The audit groups records that share an exact normalized DOI or PMID, including transitive links. It preserves 6,055 records with neither identifier by original key. There were 90 repeated DOI keys and 90 repeated PMID keys in 90 overlapping groups (187 records). All remain quarantined for identifier review. The resulting 76,286 provisional groups include the flagged groups and cannot establish independent experiment counts. No flagged group intersects the original 567.

| Output | Use |
|---|---|
| [Candidate report coverage](../../06_manuscript/result/table/evidence/01_candidate_report_coverage.csv) | One row per profile, with previous report links, deduplicated current links, literal name leads, ORAC priority leads and pending inclusion counts |
| [Candidate role leads](../../06_manuscript/result/table/evidence/02_candidate_evidence_role_leads.csv) | Per-candidate counts by possible evidence role, allowing multiple roles |
| [Quantitative report crosswalk](../../06_manuscript/result/table/evidence/03_quantitative_report_crosswalk.csv) | Existing report DOIs, assay groups and rows used for descriptive ranks or the connected model |
| [Original observation locators](../inputs/provenance/results1_v1.0/original_observations.csv) | Assay rows with original units, methods and source locator |
| [New source and extraction decisions](../../03_candidate_selection/10_orac_evidence_increment/README.md) | Source-specific review, harmonization, uncertainty and expanded conditional fit |
| [Anchor recall](../../06_manuscript/result/table/evidence/audit/Anchor_Recall_Pilot.csv) | Control retrieval and routing |
| [Numeric priority readiness](../../06_manuscript/result/table/selection/audit/Objective_Priority_Readiness.csv) | Sensitivity gate, report counts and dispersion evidence by modeled compound |

The [full-text batch summary](../../06_manuscript/result/table/evidence/audit/Fulltext_Batch_Summary.json) gives access and scoped-review status for the 567 priority records. The [scoped reviews](../inputs/provenance/Fulltext_Scope_Review.csv) record the exact JATS body sections and tables examined. They distinguish novel pure-compound measures, secondary ORAC values, different endpoints and matrix studies. The generated local `ORAC_Fulltext_Batches.csv` assigns unresolved records to work batches of up to 25 by access route and reports cached PMCID/DOI checks and table leads. Use the publisher or the [Europe PMC open-access API](https://dev.europepmc.org/RestfulWebService) for missing eligible XML.

From the repo root run `python run_pipeline.py --literature` for discovery, identity, screening, original-source model diagnostics and batch routing. To replay only the title/abstract screen and its QC, run:

```powershell
python 02_identity_and_evidence/code/02_screen_public_snapshot.py
python 02_identity_and_evidence/code/03_summarize_screening.py
```

For the complete recall comparison, run the following after the conditional model and screening steps have rebuilt the priority queue.

```powershell
python 02_identity_and_evidence/code/04_build_fulltext_batches.py
python 02_identity_and_evidence/code/05_audit_screening_recall.py
```

Prerequisites include the cached Stage 2 Europe PMC export, the 164 PubMed XML batches and their SHA-256 manifest, and the normalized and reconciled institutional records in a single `download_raw/07_*/stage2_institutional/` or `download_raw/stage2_institutional/` directory. See the [Stage 2 intake procedures](../05_multidatabase_retrieval/README.md). The comparison requires the archived `download_raw/07_*/stage2_machine_screening/` snapshot, the original full-text XML cache, the supplement's `Master_Article_Register.csv`, its source JSON files and the `minimum20_abstracts` and `minimum20_body_queries` caches. Keep these inputs local. Reproducing the complete comparison from Git alone requires restoring the local inputs first.

The replay writes only aggregate summaries and public controls to the evidence audit directory. The Git-ignored `download_raw/stage2_machine_screening/` holds the per-record files. Join them on `article_key` to recover titles and links. The original recall sample retains its pending status. Save any future human decisions separately so rerunning the scripts preserves them.

| Local file | Inspection |
|---|---|
| `Report_Screening.csv` and `Candidate_Report_Links.csv` | Corrected counts, dispositions, name terms and inherited associations |
| `Recall_Signals.csv` and `Recall_Sample_Machine_Review.csv` | Additional search flags and the same 175 sampled records checked by machine |
| `Identifier_Review.csv` | DOI/PMID collision groups and member keys |
| `Title_Only_Gap.csv` | Abstract source locators, conflicts and outstanding gaps |
| `Supplemental_Review_Queue.csv` | ORAC, probe or comparison signals for manual verification outside the original queue |
