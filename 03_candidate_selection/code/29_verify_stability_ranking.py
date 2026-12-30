"""Verify stability-priority ranking: top-12 equals the retained set. Run from root."""
import csv, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[2]
T = ROOT / "06_manuscript/result/table/selection"
FIG = ROOT / "06_manuscript/result/figure/selection/stability_priority_ranking_2026-11-30"
ok = True
def check(n, c):
    global ok; print(("PASS " if c else "FAIL ") + n); ok = ok and c
r = list(csv.DictReader((T / "07_stability_priority_ranking.csv").open(encoding="utf-8-sig", newline="")))
src = list(csv.DictReader((T / "04_figure1_candidate_ranks.csv").open(encoding="utf-8-sig", newline="")))
ret = {x["candidate_id"] for x in src if x["validation_review_status"] == "RETAIN_STABLE_WITHIN_10"}
top12 = {x["candidate_id"] for x in r if x["in_top12"] == "YES"}
check("ranking rows == source rows", len(r) == len(src))
check("top12 == retained set", top12 == ret)
check("top12 all stable", all(x["status"] == "RETAIN_STABLE_WITHIN_10" for x in r[:12]))
check("51 priority ranks contiguous", [int(x["priority_rank"]) for x in r if x["priority_rank"]] == list(range(1, 52)))
check("unestimated profiles have neither rank", all(bool(x["priority_rank"]) == bool(x["conditional_rank"]) for x in r))
check("figure PNG exists", FIG.with_suffix(".png").exists())
check("figure SVG exists", FIG.with_suffix(".svg").exists())
print("VERIFY", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
