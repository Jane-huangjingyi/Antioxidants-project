"""Validate the editable Figure 2 and its short preview against the same fitted values."""
from pathlib import Path
from xml.etree import ElementTree
import csv
import sys
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "00_project"))
from project_paths import FIG_MAIN, FIG_SELECTION, TAB_SELECTION


def verify(stem, rows):
    root = ElementTree.parse(stem.with_suffix(".svg")).getroot()
    assert not root.findall(".//{*}image")
    labels = [node.text for node in root.findall(".//{*}text")]
    assert not set(labels) & {"NaN", "NA", "None"}
    assert sum(x == "Rank lost" for x in labels) == sum(r["max_rank_shift"] == "unavailable" for r in rows)
    groups = [node for node in root.findall(".//{*}g") if "data-rank" in node.attrib]
    assert len(groups) == len(rows)
    for row, group in zip(rows, groups):
        assert group.get("id") == "row-" + row["candidate_id"]
        assert group.get("data-priority") == row["priority_rank"]
        assert group.get("data-rank") == row["conditional_rank"]
        assert group.get("data-count") == row["n_obs"]
        assert float(group.get("data-fit")) == float(row["model_orac_mol_te_per_mol"])
        text = [node.text for node in group.findall("{*}text")]
        assert text[:4] == [row["priority_rank"], row["compound"], row["conditional_rank"], row["n_doi"]]
        assert text[4] == ("Rank lost" if row["max_rank_shift"] == "unavailable" else row["max_rank_shift"])
        assert abs(float(text[5]) - float(row["model_orac_mol_te_per_mol"])) < 0.000501
    with Image.open(stem.with_suffix(".png")) as image:
        assert image.size == (3 * int(root.get("width")), 3 * int(root.get("height")))
        image.verify()
    print(f"PASS | {stem.name} | {len(rows)} compounds | SVG text, values and PNG dimensions")


if __name__ == "__main__":
    with (TAB_SELECTION / "08_stability_ranking_with_values.csv").open(encoding="utf-8-sig", newline="") as f:
        ranked = [r for r in csv.DictReader(f) if r["conditional_rank"]]
    assert len(ranked) == 51
    verify(FIG_MAIN / "figure2_stability_orac_dualaxis_2026-11-30", ranked)
    verify(FIG_SELECTION / "stability_ranking_with_values_2026-11-30", ranked[:25])
