"""File locations and exact subset rules for the class expansion and evidence views."""
import csv
import hashlib
import json
from project_paths import ROOT, TAB_EVIDENCE, TAB_SELECTION

CONFIG = json.loads((ROOT / "config/paths.json").read_text(encoding="utf-8"))["panel_24_v1"]
PATH = {k: ROOT / v for k, v in CONFIG.items()}
PANEL = PATH["selection_tables"] / "01_class_panel.csv"
# Only these four analyses have denominators specific to the additions.
LOCAL_SUMMARIES = {3, 6, 8, 14}
SOURCE_GROUPS = {
    "compound_identity": ("identity.tsv",),
    "literature": ("aging_search.tsv", "sources.tsv", "search_ledger.csv", "path_identifiers.csv",
                   "query_log.csv", "path_search.csv", "discovery.csv", "title_flags.csv"),
    "target_evidence": ("mechanisms.tsv", "studies.tsv", "figure_keys.tsv", "context_coverage.csv",
                        "context_leads.csv", "context_queries.csv", "protein_keys.csv",
                        "resolved_roles.csv", "target_leads.csv"),
    "pair_evidence": ("mixtures.tsv", "pair_context.tsv", "peptide_checks.tsv"),
}
FILES = {name: PATH["inputs"] / group / name
         for group, names in SOURCE_GROUPS.items() for name in names}
FILES.update({
    "design.tsv": PATH["selection"] / "inputs/design.tsv",
    "term_hits.csv": PATH["model"] / "pathways/term_hits.csv",
    "pathway_coverage.csv": PATH["model"] / "pathways/pathway_coverage.csv",
    "omissions.csv": PATH["qc"] / "audit/omissions.csv",
})
CLASS_INPUTS = ("aging_search.tsv", "design.tsv", "identity.tsv", "mechanisms.tsv",
                "mixtures.tsv", "pair_context.tsv", "sources.tsv")


def panel_text_sha256(path):
    """Match Git's LF representation for the panel's tracked text inputs."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def asset(name):
    return FILES[name]


def audit_dir(mode):
    if mode not in ("all_24", "added_12"):
        raise ValueError(mode)
    return PATH["tables"] / "audit" / mode


def read_rows(file):
    with file.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t" if file.suffix == ".tsv" else ","))


def audit_file(number, mode="all_24"):
    if number == 21:
        return PANEL
    if number == 23:
        return asset("peptide_checks.tsv")
    parent = audit_dir(mode if number in LOCAL_SUMMARIES else "all_24")
    file, = parent.glob(f"{number:02d}_*.csv")
    return file


def table_rows(number, mode):
    """Read the actual denominator-specific results or restrict the master rows by panel."""
    rows = read_rows(audit_file(number, mode))
    if mode == "all_24" or number in LOCAL_SUMMARIES or number == 23:
        return rows
    if mode != "added_12":
        raise ValueError(mode)
    additions = [x for x in read_rows(PANEL) if x["model_status"] != "Stable"]
    names = {x["compound"].casefold() for x in additions}
    ids = {x["id"] for x in additions}
    if number in {13, 18, 19}:
        return [r for r in rows if {r["a"].casefold(), r["b"].casefold()} <= names]
    if number in {16, 17}:
        return [r for r in rows if r["cohort"].startswith("Added")]
    if number in {1, 2, 7}:
        return [r for r in rows if r["candidate_id"] in ids]
    return [r for r in rows if r["compound"].casefold() in names]
