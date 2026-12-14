"""Build a compound coverage inventory and a bounded ChEMBL source-review queue."""

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path


TABLES = Path(__file__).resolve().parents[1] / "result/table/evidence"
AUDIT = TABLES / "audit"
SNAPSHOT = AUDIT / "Target_Database_Discovery_2026-12-07.json"
FOLLOWUP = AUDIT / "Followup_Redox_Targets_2026-12-10.json"
# Name matching prioritizes assays for review. The evidence grades come from source adjudication.
REDOX_NAME = re.compile(
    r"oxidase|peroxidase|reductase|superoxide dismutase|catalase|selenoprotein|peroxiredoxin|"
    r"glutathione|redox|thioredoxin|sirtuin|heme oxygenase|lipoxygenase|NFE2L2|KEAP1|ferropt",
    re.IGNORECASE,
)


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(name, rows):
    with (TABLES / name).open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def group_by_compound(rows, name):
    groups = defaultdict(list)
    for row in rows:
        groups[row[name]].append(row)
    return groups


def eligible_genes(gene_rows, role):
    return ";".join(sorted({r["symbol_or_label"] for r in gene_rows
                            if r["tax_id"] == "9606" and r["entrez_gene_id"] and r["role"] in role}))


def main():
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    update = json.loads(FOLLOWUP.read_text(encoding="utf-8"))
    evidence = group_by_compound(read_csv(TABLES / "Redox_Target_Evidence.csv"), "Compound")
    genes = group_by_compound(read_csv(TABLES / "Redox_Target_Gene_Evidence.csv"), "compound")
    coverage, queue = [], []
    for parent in snapshot["records"]:
        compound = parent["compound"]
        activities = parent["chembl"].get("activities", [])
        subgroups = defaultdict(list)
        for row in activities:
            if row["target_chembl_id"] and REDOX_NAME.search(row["target_pref_name"] or ""):
                subgroups[row["target_chembl_id"]].append(row)
        counts = Counter(row["Grade"] for row in evidence[compound])
        roles = genes[compound]
        coverage.append({
            "compound": compound, "pubchem_cid": parent["pubchem_cid"], "curated_evidence_records": sum(counts.values()),
            "distinct_primary_doi": len({r["Primary DOI"] for r in evidence[compound]}),
            "structure_records": counts["D"], "biophysical_records": counts["B"],
            "cellular_engagement_records": counts["C"], "enzyme_assay_records": counts["E"],
            "functional_perturbation_records": counts["F"], "readout_records": counts["R"],
            "pending_records": counts["P"], "negative_or_other_context_records": counts["N"] + counts["X"],
            "gene_role_rows": len(roles), "rows_with_exact_gene_id": sum(bool(r["entrez_gene_id"]) for r in roles),
            "distinct_mapped_species_gene_pairs": len({(r["tax_id"], r["entrez_gene_id"]) for r in roles if r["entrez_gene_id"]}),
            "human_redox_dependency_genes": eligible_genes(roles, {"redox_dependency"}),
            "human_physical_engagement_pilot_genes": eligible_genes(roles, {"direct_interaction", "cell_engagement"}),
            "chembl_retrieval_status": parent["chembl"]["status"], "chembl_activity_rows": len(activities),
            "chembl_target_ids": len({r["target_chembl_id"] for r in activities if r["target_chembl_id"]}),
            "chembl_redox_name_queue_ids": len(subgroups), "rcsb_retrieval_status": parent["rcsb"]["status"],
            "rcsb_experimental_entry_hits": len(parent["rcsb"].get("pdb_ids", [])),
        })
        for target, rows in sorted(subgroups.items()):
            docs = {r["document_chembl_id"] for r in rows if r["document_chembl_id"]}
            decision = update["database_review_notes"].get(compound, {}).get(target, {})
            reviewed_doc = decision.get("document_id", "")
            if reviewed_doc:
                assert reviewed_doc in docs
            queue.append({
                "compound": compound, "pubchem_cid": parent["pubchem_cid"], "target_chembl_id": target,
                "target_label": rows[0]["target_pref_name"], "target_organism": rows[0]["target_organism"],
                "activity_rows": len(rows), "document_id_count": len(docs), "document_chembl_ids": ";".join(sorted(docs)),
                "chembl_activity_ids": ";".join(sorted({str(r["activity_id"]) for r in rows}, key=int)),
                "reviewed_document_chembl_id": reviewed_doc, "source_status": decision.get("status", "SOURCE_SCREEN_PENDING"),
                "source_locator_and_limit": decision.get("note", "Check the original assay, material identity and protein construct."),
                "source_doi": decision.get("doi", ""),
                "target_record": f"https://www.ebi.ac.uk/chembl/target_report_card/{target}/",
            })
    assert set(evidence) == set(genes) == {r["compound"] for r in coverage}
    reviewed_keys = {(r["compound"], r["target_chembl_id"]) for r in queue if r["reviewed_document_chembl_id"]}
    assert reviewed_keys == {(c, t) for c, reviews in update["database_review_notes"].items() for t in reviews}
    write_csv("Redox_Target_Coverage_By_Compound.csv", coverage)
    write_csv("Redox_Target_Database_Review_Queue.csv", queue)
    print(f"{len(coverage)} compounds; {len(queue)} compound–ChEMBL-target leads; {len(reviewed_keys)} rows with a document disposition")


if __name__ == "__main__":
    main()
