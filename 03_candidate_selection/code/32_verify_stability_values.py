"""Verify stability ranking with values. Run from root."""
import csv, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[2]
T = ROOT / "06_manuscript/result/table/selection"
FIG = ROOT / "06_manuscript/result/figure/selection/stability_ranking_with_values_2026-11-30"
ok = True
def check(n, c):
    global ok; print(("PASS " if c else "FAIL ") + n); ok = ok and c
r = list(csv.DictReader((T / "08_stability_ranking_with_values.csv").open(encoding="utf-8-sig", newline="")))
check("rows == 193", len(r) == 193)
check("top12 all have model+observed", all(x["model_orac_mol_te_per_mol"] and x["observed_orac_mol_te_per_mol_median"] for x in r[:12]))
check("values positive", all(float(x["model_orac_mol_te_per_mol"]) > 0 for x in r if x["model_orac_mol_te_per_mol"]))
check("51 with values", sum(1 for x in r if x["model_orac_mol_te_per_mol"]) == 51)
check("figure PNG exists", FIG.with_suffix(".png").exists())
check("figure SVG exists", FIG.with_suffix(".svg").exists())
print("VERIFY", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
