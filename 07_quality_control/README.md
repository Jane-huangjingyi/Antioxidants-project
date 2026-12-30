# 07. Scientific and reproducibility checks

## First-round manuscript

Run `python 07_quality_control/code/05_validate_part1.py` to compare the screening audit and held PDF leads with the 14-report model, display tables, original pathway matrix, SVG labels and embedded Word figures. Run `python run_pipeline.py --manuscript` to refit and redraw before checking. The [local replay](../00_project/Environment.md) additionally reopens the private exports and PDFs. The earlier source and frozen-asset tests can be run without rewriting their dated report using `python 07_quality_control/code/02_validate_workflow.py --check-only`.

## Priority ORAC-FL analysis

Run `python 07_quality_control/code/06_validate_priority_orac.py` after the [five-report analysis](../03_candidate_selection/14_priority_orac_review/README.md). The independent constrained solver checks the four conditional fits. The validator also checks the twelve held measurements, matched predictions, rank bounds and editable figure.

Run `python 07_quality_control/code/07_validate_dose_and_scale.py` after [the dose and scale tests](../03_candidate_selection/14_priority_orac_review/README.md#reproduce-and-review). The validator reconstructs the 18 tests using an explicit intercept for the ratio model and checks study deletion bounds by graph connectivity. It also verifies the fixed-design comparison, peptide ion assignments against independent residue formulas, both figure formats and the zero-release dry run for all 39 leads.

## Panel 24 checks

[Class validator](code/03_validate_class_panel.py) checks the reference hashes, ranking, original class workbook and figure. [Evidence validator](code/04_validate_panel_24.py) checks the two cohort views, DOI and Gene ID joins, eligibility counts, all pairs, editable figures, workbook packages and local links. Open the [QC results](result/qc/panel_24_v1/QC.md) or follow the [reproduction commands](../06_manuscript/README.md#panel-24-reproduction). The [omission tests](result/qc/panel_24_v1/audit/omissions.csv) list sensitivity to individual reports and genes.

## Original workflow

`python run_pipeline.py` checks the rebuilt workflow. `python 07_quality_control/code/02_validate_workflow.py` checks the existing scientific snapshot. Registered source hashes are defined in `02_identity_and_evidence/source_manifest.json`; optional local corpora are distinguished from required bundled sources.

Checks cover the 191 literal seed identities, 157-framework coverage, reference formulas, candidate/source joins, selection gates, cutoff ties, all ten frozen assets and editable SVG structure. Algorithm tests use synthetic in-memory traces. Read [QC status](workflow_qc.json) and [workflow checks](Workflow_QC.md) for the outputs. Reconcile failed checks at the owning step before release. The [root results page](../Latest_Results.md) links current products after verification.
