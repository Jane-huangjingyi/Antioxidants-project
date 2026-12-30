"""Aggregate the article package into result/ (main tables + article text) as reproducible copies.
Canonical sources remain in their stage folders; this builds the single viewing entry.
Run: python 00_project/code/aggregate_article_package.py
"""
import os, re, shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from project_paths import ROOT, table, DOC
MAIN_TAB = ROOT / "06_manuscript/result/table/main"
MAIN_TAB.mkdir(parents=True, exist_ok=True)
TABLES = [
 (table("manuscript") / "Table_1_Discovery_and_Selection_Flow.csv", "Table_1_Discovery_and_Selection_Flow.csv"),
 (table("manuscript") / "Table_2_Provisional_Review_Panel.csv", "Table_2_Provisional_Review_Panel.csv"),
 (table("manuscript") / "Table_3_Preview_and_Frozen_Reference.csv", "Table_3_Preview_and_Frozen_Reference.csv"),
 (table("selection") / "04_figure1_candidate_ranks.csv", "Table_4_Candidate_Ranks_and_Stability.csv"),
 (table("selection") / "08_stability_ranking_with_values.csv", "Table_5_Stability_Ranking_with_ORAC_Values.csv"),
 (table("evidence") / "07_pathway_framework_matrix.csv", "Table_6_Pathway_Framework_Matrix.csv"),
]
for src, name in TABLES:
    if (MAIN_TAB / name).resolve() != src.resolve():
        shutil.copyfile(src, MAIN_TAB / name)
DOCS = ["01_methods_working.md", "04_part1_manuscript_sections.md", "Methods.md", "Figure_Captions.md"]
DOC.mkdir(exist_ok=True, parents=True)

def relocate(match):
    target = match.group(1)
    if "://" in target or target.startswith("#"):
        return match.group()
    relative, sep, anchor = target.partition("#")
    source = ROOT / "06_manuscript" / relative
    if not source.exists():
        raise FileNotFoundError(source)
    return "](" + Path(os.path.relpath(source, DOC)).as_posix() + sep + anchor + ")"

for d in DOCS:
    source = (ROOT / "06_manuscript" / d).read_text(encoding="utf-8-sig")
    (DOC / d).write_text(re.sub(r"\]\(([^()]+)\)", relocate, source), encoding="utf-8", newline="\n")
print("main tables:", len(TABLES), "| article docs copied:", len(DOCS))
print("06_manuscript/result/table/main:", sorted(p.name for p in MAIN_TAB.iterdir()))
