"""Check each Table 5 value against the original row identifiers and the independent replay."""
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median
import csv
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "00_project"))
from panel_paths import PATH
from project_paths import TAB_SELECTION, TAB_MAIN


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def check():
    path = TAB_SELECTION / "08_stability_ranking_with_values.csv"
    assert path.read_bytes() == (TAB_MAIN / "Table_5_Stability_Ranking_with_ORAC_Values.csv").read_bytes()
    displayed = read(path)
    baseline = {r["candidate_id"]: r for r in read(TAB_SELECTION / "04_figure1_candidate_ranks.csv")}
    replay = {r["id"]: r for r in read(PATH["model"] / "deletion_sensitivity.csv")}
    assert len(displayed) == len({r["candidate_id"] for r in displayed}) == len(baseline) == 193
    assert len(replay) == 51
    source = defaultdict(dict)
    for filename, key in [("01_connected_model_input.csv", "evidence_id"), ("02_harmonized_observations.csv", "id")]:
        for r in read(TAB_SELECTION / filename):
            if key == "id" and r["usage"] != "CONDITIONAL":
                continue
            cid = r["candidate_id"]
            assert r[key] not in source[cid]
            source[cid][r[key]] = (float(r["mean_mol_te_per_mol"]), r["doi"])
    assert source.keys() == replay.keys()
    assert len({oid for obs in source.values() for oid in obs}) == sum(map(len, source.values())) == 125
    assert len({d for obs in source.values() for _, d in obs.values()}) == 14
    for i, row in enumerate(displayed, 1):
        cid = row["candidate_id"]
        assert row["status"] == baseline[cid]["validation_review_status"]
        if cid not in source:
            assert not any(row[k] for k in ("conditional_rank", "priority_rank", "model_orac_mol_te_per_mol",
                                           "observed_orac_mol_te_per_mol_median", "observed_min", "observed_max",
                                           "observation_ids", "dois", "model_cohort"))
            assert row["n_obs"] == row["n_doi"] == "0"
            continue
        assert row["model_cohort"] == "plus_2021_conditionally"
        assert int(row["priority_rank"]) == i
        assert row["conditional_rank"] == replay[cid]["rank"] == baseline[cid]["conditional_rank"]
        assert row["max_rank_shift"] == (baseline[cid]["max_absolute_rank_shift"] or "unavailable")
        assert float(row["model_orac_mol_te_per_mol"]) == float(replay[cid]["fit_mol_TE_per_mol"])
        obs = source[cid]
        values, dois = zip(*obs.values())
        assert row["observation_ids"].split(";") == list(obs) and int(row["n_obs"]) == len(obs)
        assert row["dois"].split(";") == sorted(set(dois)) and int(row["n_doi"]) == len(set(dois))
        for field, fn in [("observed_min", min), ("observed_max", max), ("observed_orac_mol_te_per_mol_median", median)]:
            assert float(row[field]) == round(fn(values), 6), (cid, field)
    assert Counter(r["status"] for r in displayed) == {
        "RETAIN_STABLE_WITHIN_10": 12, "HOLD_RANK_SHIFT_OVER_10": 21,
        "HOLD_RANK_UNAVAILABLE_AFTER_DOI_DELETION": 18, "CONDITIONAL_MODEL_RANK_UNAVAILABLE": 142,
    }
    print("PASS | Table 5 and source table agree | 125 observations | 14 reports | 51 estimates | 12 retained")


if __name__ == "__main__":
    check()
