"""Verify dual-axis combined figure data. Run from root."""
import csv, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[2]
T = ROOT / "06_manuscript/result/table/selection"
FIG = ROOT / "06_manuscript/result/figure/main/figure2_stability_orac_dualaxis_2026-11-30"
ok = True
def check(n, c):
    global ok; print(("PASS " if c else "FAIL ") + n); ok = ok and c
r = [x for x in csv.DictReader((T / "08_stability_ranking_with_values.csv").open(encoding="utf-8-sig", newline="")) if x["model_orac_mol_te_per_mol"]]
check("51 with values", len(r) == 51)
check("min<=median<=max", all(float(x["observed_min"]) <= float(x["observed_orac_mol_te_per_mol_median"]) <= float(x["observed_max"]) for x in r))
check("ordered by priority", [int(x["priority_rank"]) for x in r] == sorted(int(x["priority_rank"]) for x in r))
check("figure PNG exists", FIG.with_suffix(".png").exists())
check("figure SVG exists", FIG.with_suffix(".svg").exists())
print("VERIFY", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
