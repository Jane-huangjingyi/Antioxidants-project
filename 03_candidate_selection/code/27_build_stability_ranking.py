"""Order profiles by decision, then maximum rank shift, then conditional rank.
Only the 51 modeled compounds have either rank. Unmodeled profiles follow the
ranked records in register order, with both ranks blank.
Run: python 03_candidate_selection/code/27_build_stability_ranking.py
"""
import csv, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[2]
T = ROOT / "06_manuscript/result/table/selection"
rows = list(csv.DictReader((T / "04_figure1_candidate_ranks.csv").open(encoding="utf-8-sig", newline="")))
def group(r):
    s = r["validation_review_status"]
    if s == "RETAIN_STABLE_WITHIN_10": return 0
    if s == "HOLD_RANK_SHIFT_OVER_10": return 1
    return 2
def shift(r):
    v = r["max_absolute_rank_shift"]
    return float(v) if v not in ("", None) else 999.0
def cr(r):
    v = r["conditional_rank"]
    return int(v) if v not in ("", None) else 999
rows.sort(key=lambda r: (group(r), shift(r), cr(r)))
out = []
for i, r in enumerate(rows, 1):
    out.append(dict(priority_rank=i if r["conditional_rank"] else "", candidate_id=r["candidate_id"], compound=r["compound"],
                    conditional_rank=r["conditional_rank"], status=r["validation_review_status"],
                    max_rank_shift=r["max_absolute_rank_shift"] or "unavailable",
                    orac_doi_reports=r["conditional_orac_doi_reports"], typed_sd_fraction=r["typed_sd_report_fraction"],
                    in_top12="YES" if i <= 12 else "NO", in_top15="YES" if i <= 15 else "NO", in_top20="YES" if i <= 20 else "NO"))
with (T / "07_stability_priority_ranking.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n"); w.writeheader(); w.writerows(out)
top12 = [r["compound"] for r in out[:12]]
print("profiles:", len(out), "ranked:", sum(bool(r["priority_rank"]) for r in out))
print("top12 (stability):", ", ".join(top12))
print("13-15:", ", ".join(r["compound"] for r in out[12:15]))
print("16-20:", ", ".join(r["compound"] for r in out[15:20]))
