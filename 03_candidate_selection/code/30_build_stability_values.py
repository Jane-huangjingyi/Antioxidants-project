"""Merge stability-priority ranking with modeled ORAC estimate and observed ORAC (mol TE/mol).
model_orac = exp(next_location) from released connected model; observed = median mean_mol_te_per_mol.
Run: python 03_candidate_selection/code/30_build_stability_values.py
"""
import csv, math, sys
from pathlib import Path
from statistics import median
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[2]
T = ROOT / "06_manuscript/result/table/selection"
RUN = ROOT / "03_candidate_selection/12_evidence_expansion/run_carthamus_2026-11-27"
rank = list(csv.DictReader((T / "07_stability_priority_ranking.csv").open(encoding="utf-8-sig", newline="")))
mp = {r["candidate_id"]: r for r in csv.DictReader((RUN / "Model_Positions.csv").open(encoding="utf-8-sig", newline=""))}
obs = {}
for r in csv.DictReader((T / "01_connected_model_input.csv").open(encoding="utf-8-sig", newline="")):
    v = r["mean_mol_te_per_mol"]
    if v not in ("", None):
        obs.setdefault(r["candidate_id"], []).append(float(v))
out = []
for r in rank:
    cid = r["candidate_id"]; m = mp.get(cid)
    model = f"{math.exp(float(m['next_location'])):.3f}" if m else ""
    ov = f"{median(obs[cid]):.3f}" if cid in obs else ""
    omin = f"{min(obs[cid]):.3f}" if cid in obs else ""
    omax = f"{max(obs[cid]):.3f}" if cid in obs else ""
    out.append(dict(priority_rank=r["priority_rank"], candidate_id=cid, compound=r["compound"], status=r["status"],
                    max_rank_shift=r["max_rank_shift"], model_orac_mol_te_per_mol=model,
                    observed_orac_mol_te_per_mol_median=ov, observed_min=omin, observed_max=omax,
                    n_obs=len(obs.get(cid, [])),
                    in_top12=r["in_top12"], in_top15=r["in_top15"], in_top20=r["in_top20"]))
with (T / "08_stability_ranking_with_values.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n"); w.writeheader(); w.writerows(out)
have = sum(1 for r in out if r["model_orac_mol_te_per_mol"])
print("rows:", len(out), "| with model+observed values:", have)
for r in out[:12]:
    print(f"  {r['priority_rank']:>2} {r['compound']:18} model={r['model_orac_mol_te_per_mol']:>8} obs_median={r['observed_orac_mol_te_per_mol_median']:>8} shift={r['max_rank_shift']}")
