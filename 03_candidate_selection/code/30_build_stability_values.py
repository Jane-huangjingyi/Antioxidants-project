"""Rebuild Table 5 from the first-round ORAC-FL conditional fit.

Run after 27_build_stability_ranking.py. The evidence rows, fitted capacities
and conditional ranks use the same 125 observations. The stability order also
uses the prespecified scenarios and conservative protocol-deletion bounds.
"""
from collections import defaultdict
from importlib import import_module
from statistics import median
import csv
import math
import shutil

model = import_module("01_fit_orac_fl")
from project_paths import TAB_SELECTION, TAB_MAIN


def build(table=TAB_SELECTION, main=TAB_MAIN):
    observations = model.conditional_rows(table)
    ids, _, _, beta = model.fit(observations, "CV")
    ranks = model.positions(ids, beta[:len(ids)])
    estimates = dict(zip(ids, map(math.exp, beta[:len(ids)])))
    by_compound = defaultdict(list)
    for row in observations:
        by_compound[row["candidate_id"]].append(row)
    priority = model.read(table / "07_stability_priority_ranking.csv")
    original = {r["candidate_id"]: r for r in model.read(table / "04_figure1_candidate_ranks.csv")}
    assert len(priority) == len(original) == 193
    assert {r["candidate_id"] for r in priority} == set(original)
    assert ranks == {cid: int(r["conditional_rank"]) for cid, r in original.items() if r["conditional_rank"]}
    out = []
    for pos, r in enumerate(priority, 1):
        cid = r["candidate_id"]
        ref = original[cid]
        assert r["priority_rank"] == (str(pos) if cid in ranks else "")
        assert r["conditional_rank"] == ref["conditional_rank"]
        assert r["status"] == ref["validation_review_status"]
        assert r["max_rank_shift"] == (ref["max_absolute_rank_shift"] or "unavailable")
        entries = by_compound[cid]
        values = [float(x["mean"]) for x in entries]
        dois = {x["doi"] for x in entries}
        assert sorted(dois) == list(filter(None, ref["conditional_orac_dois"].split(";")))
        assert bool(entries) == (cid in ranks) == (pos <= len(ids))
        out.append(dict(
            priority_rank=pos if entries else "",
            conditional_rank=ranks.get(cid, ""),
            candidate_id=cid, compound=ref["compound"], status=r["status"],
            max_rank_shift=r["max_rank_shift"] if entries else "",
            model_orac_mol_te_per_mol=round(estimates[cid], 6) if entries else "",
            observed_orac_mol_te_per_mol_median=round(median(values), 6) if entries else "",
            observed_min=round(min(values), 6) if entries else "",
            observed_max=round(max(values), 6) if entries else "",
            n_obs=len(entries), n_doi=len(dois),
            model_cohort="plus_2021_conditionally" if entries else "",
            observation_ids=";".join(x["evidence_id"] for x in entries),
            dois=";".join(sorted(dois)),
        ))
    assert sum(r["status"] == "RETAIN_STABLE_WITHIN_10" for r in out) == 12
    display = table / "08_stability_ranking_with_values.csv"
    with display.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(out)
    main.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(display, main / "Table_5_Stability_Ranking_with_ORAC_Values.csv")
    print(f"Table 5 | {len(out)} profiles | {len(ids)} ranks | {len(observations)} observations | 14 DOI reports")


if __name__ == "__main__":
    build()
