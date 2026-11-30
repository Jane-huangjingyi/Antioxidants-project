"""Single source of truth for canonical project paths (unified result/ entry).
Import after adding 00_project to sys.path:  from project_paths import ROOT, fig, table, MODEL, DOC, QC
All deliverable outputs/readers should use these instead of scattered literals.
Stage sub-step `results/` (process) remain local to each sub-step and are NOT listed here.
"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
_cfg = json.loads((ROOT / "config/paths.json").read_text(encoding="utf-8"))["result"]
def fig(key): return ROOT / _cfg["figure"][key]
def table(key): return ROOT / _cfg["table"][key]
FIG_MAIN = fig("main"); FIG_SELECTION = fig("selection"); FIG_EVIDENCE = fig("evidence"); FIG_SUPP = fig("supplementary")
TAB_DISCOVERY = table("discovery"); TAB_EVIDENCE = table("evidence"); TAB_SELECTION = table("selection"); TAB_MANUSCRIPT = table("manuscript"); TAB_MAIN = table("main")
MODEL = ROOT / _cfg["model"]; DOC = ROOT / _cfg["document"]; DOC_EVIDENCE = ROOT / _cfg["document_evidence"]
QC = ROOT / _cfg["qc"]; VALIDATION = ROOT / _cfg["validation"]
