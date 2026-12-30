# Local ORAC source audit

The fixed Stage 2 queue contains 567 DOI reports. The local PDF directory yielded a verified file for 111 of them. Twelve already had a scope record, leaving 99 reports for targeted inspection (93 new and six previously queued). These numbers describe DOI reports. They do not measure independent experiments, human eligibility decisions or additions to the model.

**Two sets of 111.** Of 111 DOI records labelled `oa=NO` in the [earlier open-access search](../../../../../../03_candidate_selection/12_evidence_expansion/queue_oa_extraction_2026-11-27.csv), 110 match the local PDF register. The remaining report, 10.1038/s41598-026-55780-7, already has [XML scope](../../../../../../02_identity_and_evidence/03_date_scoped_review/results/Original_ORAC_Source_Progress.csv) under PMC13354551. It concerns fish-brain biomarkers. The PDF register also includes 10.1016/j.foodchem.2025.146338, a carotenoid study outside that older list. Its concentration-per-mass units remain unresolved. The historical OA flag describes the retrieval attempt at the time. All 40 distinct DOIs in the [earlier download log](../../../../../../03_candidate_selection/12_evidence_expansion/capacity_downloads_verified_2026-11-27.csv) occur in the PDF register.

| Disposition of the 99 pending reports | Reports | Candidate numeric rows |
|---|---:|---:|
| Separate compound or comparator with an explicit Trolox reference, prioritized for verification | 5 | 12 |
| Numerical lead with unit, protocol, identity, time point or other unresolved issues | 16 | 25 |
| Figure, supplement or formulation control still to resolve | 6 | 0 |
| Different material, biological readout, dietary score or endpoint at the inspected location | 72 | 0 |

The last group comprised 44 mixtures or fraction-level results, 11 biological sample readouts, four dietary scores, eight non-target drugs or derivatives and five other endpoints. A different endpoint at one location cannot exclude every other experiment in a paper. These routes describe the evidence inspected. No report has been automatically excluded.

## How to check a source

Open [the scope ledger](01_Local_PDF_Scope.csv) for one row per queue DOI. Read the material, one-based PDF page, relevant assay, rationale and outstanding check together. The verified key selects a file by PMID or by lower-case DOI with the slash removed. The alternate fields document other matching paths. The source replay checked 113 paths. Two cases needed special handling.

* For 10.1038/s41598-025-32257-7, the DOI-named file actually contains 10.1021/acs.jmedchem.0c01940. Use PMID 41521222 and PDF page 8 for the leaf extract. The misleading file supplies no evidence for the requested DOI.
* For 10.3389/fnut.2022.882458 the PMID and DOI paths have identical bytes. Count the report once.

The verified PDFs contain 1,678 pages with extractable text. Of these, 666 contain an ORAC marker, including headings and references. The screen combined page searches with targeted inspection of methods, materials, controls, results, captions and selected rendered tables. Marker counts measure retrieval, not the number of results. A text layer does not guarantee legible tables. This audit does not certify line-by-line review or full supplement access.

[The numeric ledger](02_ORAC_Extraction_Leads.csv) contains selected values for source verification. Results retain the reported scales, with ASCII u for micro and TE for Trolox equivalents. SD (15), SEM (8), unspecified dispersion (9) and no transcribed numerical error (5) remain distinct. Missing dispersion is never zero. Two time points, different molecular forms and control rows may share a DOI. No value was converted to a common scale, weighted or entered into a model. A figure value was used only where printed numerically. Page images supplemented text for nine rows. Thirty-five rows have their value and any recorded uncertainty present on the cited page as searchable text. The two cells in Table 1 of 10.1021/acs.jmedchem.0c01940 require visual inspection. String matching cannot confirm a table column, sample identity or independence.

## Profile links and previous observations

The [review index](04_Lead_to_Profile_Review.csv) retains all 37 rows. Twelve names match profile names and six have explicit comparison suggestions. Nineteen have no unambiguous name link under these rules. The links direct the reader to a profile for inspection. They confer no identity or food-source decision. Nine rows point to five members of the expanded panel, including the unresolved ascorbic acid form. Keep the caffeic acid loading in MSN-CAF separate from free caffeic acid.

Before counting new information, compare the DOI, material, mean and uncertainty with [earlier targeted observations](../../../../../../02_identity_and_evidence/inputs/provenance/ORAC_Targeted_Observations_2026-11-23.csv). The fisetin result from Moon et al. is already represented as a single-source external diagnostic. Its thesis and journal values must not count as separate replication. A blank or unmatched comparison elsewhere leaves independence open.

Rebuild the index with `python 02_identity_and_evidence/06_machine_screening/pdf_review/02_link_leads.py`. Match the two ledgers on DOI and scoped compound.

## First source checks

1. For 10.1016/j.bioorg.2021.105458, check Table 2 against Eq. 9, verify the methanol fraction and concentration range, and keep SEM separate from SD.
2. For 10.1016/j.enzmictec.2022.110111, Table 4 reports 12.17 ± 0.07 for fisetin under ORAC, with SD and at least three replicates. Its 5.37 value is an ABTS endpoint. Confirm the free form and final well conditions.
3. For 10.3390/pharmaceutics14102141, confirm ascorbate identity, assay pH and the exact replicate count for each control in Fig. 6B. Baicalein and baicalin are separate materials.
4. For 10.1021/acs.jmedchem.0c01940 and 10.1016/j.ejmech.2025.118068, check the provenance of the ferulic acid and melatonin comparators. Matching or similar values cannot establish either independence or reuse.

Keep 10.3390/antiox9090787 separate because the method reports 40 °C for 95 min, 1.17 mM fluorescein and 0.2–2 nM Trolox. For 10.3390/plants11020144, the dry-matter denominator requires clarification for the chlorogenic acid standard. Resolve these before any reanalysis.

## Reproduction

From the repository root run the checks below. The first command checks the curated public records using the Python standard library. The second replays source discovery, SHA-256, first-page identities, page markers and numeric strings with PyMuPDF and private inputs. Use `--queue` and `--pdfs` to specify the original queue directory and PDF directory if relocated. The script reads the files without writing extracted text or altering any decisions.

```sh
python 02_identity_and_evidence/06_machine_screening/pdf_review/01_verify_pdf_review.py
python 02_identity_and_evidence/06_machine_screening/pdf_review/01_verify_pdf_review.py --local
```

Both checks passed on the fixed snapshot. The scope annotations are machine-assisted readings that require scientific review. The verifier reproduces mechanical checks, not interpretation. The 456 other queue DOI reports have no verified PDF through these two filename keys in this directory. Other access routes remain available for review. All rows retain NOT_REVIEWED, PENDING and change_applied = NO.
