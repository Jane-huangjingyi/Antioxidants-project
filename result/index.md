# Unified Results Entry (single viewing point)

All final deliverables are aggregated here, organized by nature then by producing step.
Stage-level `result/` folders have been removed; sub-step `results/` (process/intermediate) remain in each stage for process verification only.
Canonical paths are defined once in `config/paths.json` (loaders: `00_project/project_paths.py`, `00_project/paths.R`).

## figure/
- `main/` — Figure 1 parts A (flow), B (evidence+ranking), C (pathway framework), plus the 51-compound stability+ORAC dual-axis ranking. [A](figure/main/figure1_A.flow_chart.png) · [B](figure/main/figure1_B.evidence_screening_and_ranking.png) · [C](figure/main/figure1_C.pathway_framework.png) · [dual-axis 51](figure/main/stability_orac_dualaxis_2026-11-30.png)
- `selection/` — capacity/stability figures: [stability+values](figure/selection/stability_ranking_with_values_2026-11-30.png) · [stability ranking](figure/selection/stability_priority_ranking_2026-11-30.png) · [funnel](figure/selection/capacity_evidence_funnel_2026-11-27.png) · queue triage/extraction/studytype · [Carthamus update](figure/selection/capacity_update_carthamus_2026-11-27.png)
- `evidence/` — bottom-up pathway figures (matrix / set sizes / upset).
- `supplementary/` — legacy, consolidated to 3 groups: `legacy_atlas/`, `model_diagnostics/`, `legacy_panels/` (incl. pathway UpSet).

## table/
- `discovery/` — discovery register.
- `evidence/` — profiles, mechanism, pathway matrix/verification/adjudication, source indexes (+ `audit/`).
- `selection/` — connected model input, harmonized obs, rank sensitivity, candidate ranks, stability ranking (+values), decisions.
- `manuscript/` — claim map / manuscript tables.

## model/
- `selection/` — ORAC-FL fit summary, whole-DOI validation.

## document/
- `manuscript/` — Part 1 docx + working Results.
- `evidence/` — Pathway evidence report.

## qc/ · validation/
- QC outputs; endpoint/validation tables.

Regenerate figures via the independent R/Python generators listed in `qc/table/audit/figure_export_registry.csv`.
