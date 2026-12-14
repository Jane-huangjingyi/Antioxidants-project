"""Normalize experimental target records and run a species-specific annotation pilot."""

import argparse
import csv
import gzip
import hashlib
import json
import re
from collections import Counter, defaultdict
from functools import cache
from math import comb
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
TABLES = ROOT / "06_manuscript/result/table/evidence"
AUDIT = TABLES / "audit"
DEFAULT_REF = ROOT / "download_raw/09_GO_KEGG_reference_2026-12-08"
GENE_INFO = "https://ftp.ncbi.nlm.nih.gov/gene/DATA/GENE_INFO/"
GO_RELEASE = "https://release.geneontology.org/2026-08-05/"
GO_ONTOLOGY_FILE = "go-basic.2026-08-05.obo"
KEGG = "https://rest.kegg.jp/"
SPECIES = {
    "9606": ("Homo sapiens", "hsa", "HUMAN-uniprot.gaf.gz"),
    "10090": ("Mus musculus", "mmu", "MOUSE-mod.gaf.gz"),
    "10116": ("Rattus norvegicus", "rno", "RAT-mod.gaf.gz"),
}
OTHER_SPECIES = {
    "9913": "Bos taurus", "9986": "Oryctolagus cuniculus", "6239": "Caenorhabditis elegans",
    "224308": "Bacillus subtilis strain 168",
    "3847": "Glycine max",
}
# These three human redox dependencies were rechecked at abstract level in this
# update. Script 23 checks that the list still matches the study audit.
ABSTRACT_HUMAN = {"NRF-HT", "SIRT3-Q-ENDO", "SIRT3-Q-SCC15"}
PRO_OXIDANT_HUMAN = {"Q-HSPB1-F", "SIRT3-Q-SCC15"}
OMIT = {
    "protective_human_sensitivity": PRO_OXIDANT_HUMAN,
    "human_result_text": ABSTRACT_HUMAN,
    "human_protective_result_text": ABSTRACT_HUMAN | PRO_OXIDANT_HUMAN,
}
COHORTS = {
    "human_result_text": {"redox_dependency"},
    "human_protective_result_text": {"redox_dependency"},
    "redox_dependency": {"redox_dependency"},
    "protective_human_sensitivity": {"redox_dependency"},
    "redox_dependency_plus_interaction": {"redox_dependency", "direct_interaction", "cell_engagement"},
    "physical_engagement_only": {"direct_interaction", "cell_engagement"},
    "downstream_readouts": {"readout"},
    "experimental_union": {"redox_dependency","direct_interaction","cell_engagement","readout","assay","lysate_engagement","pathway_mediator"},
}
BRANCHES = {"biological_process": "GO_BP", "molecular_function": "GO_MF", "cellular_component": "GO_CC"}
MIN_QUERY = 3
MIN_TERM = 5
MAX_TERM = 500


def read_gene_info(path):
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        protein_coding = [r for r in csv.DictReader(handle, delimiter="\t") if r["type_of_gene"] == "protein-coding"]
    by_symbol = defaultdict(set)
    for row in protein_coding:
        by_symbol[row["Symbol"]].add(row["GeneID"])
    return by_symbol, {r["GeneID"]: r["Symbol"] for r in protein_coding}


def normalize(symbol_maps):
    source_table = TABLES / "Redox_Target_Evidence.csv"
    with source_table.open(encoding="utf-8-sig", newline="") as handle:
        evidence = {r["Evidence ID"]: r for r in csv.DictReader(handle)}
    with (AUDIT / "Redox_Target_Gene_Curation.tsv").open(encoding="utf-8", newline="") as handle:
        curated = list(csv.DictReader(handle, delimiter="\t"))
    assert {row["evidence_id"] for row in curated} == set(evidence), "Every evidence record requires a disposition"
    names = {tax: species[0] for tax, species in SPECIES.items()} | OTHER_SPECIES
    rows = []
    for line in curated:
        r = evidence[line["evidence_id"]]
        tax, role = line["tax_id"], line["role"]
        for symbol in line["gene_symbols"].split(";"):
            ids = symbol_maps.get(tax, {}).get(symbol, set())
            eligible_identity = role not in {"unresolved", "reference_reaction", "orthology_candidate"}
            mapped = len(ids) == 1 and eligible_identity
            gene_id = next(iter(ids)) if mapped else ""
            if line["gene_id_override"]:
                gene_id = line["gene_id_override"]
                assert ";" not in line["gene_symbols"] and eligible_identity and tax
                assert line["id_source"] == "https://www.ncbi.nlm.nih.gov/gene/" + gene_id
                assert not ids or ids == {gene_id}
                status = "EXACT_NCBI_GENE_RECORD"
            elif mapped:
                status = "EXACT_NCBI_GENE_SYMBOL"
            elif not eligible_identity:
                status = "GENE_ASSIGNMENT_HELD"
            elif not tax:
                status = "TAXON_UNRESOLVED"
            elif tax not in symbol_maps:
                status = "REFERENCE_NOT_IN_PILOT"
            else:
                status = "NO_UNIQUE_EXACT_SYMBOL"
            rows.append({
                "evidence_id": line["evidence_id"], "compound": r["Compound"], "grade": r["Grade"],
                "tax_id": tax, "organism": names.get(tax, ""), "symbol_or_label": symbol, "entrez_gene_id": gene_id,
                "mapping_status": status, "gene_id_source": "https://www.ncbi.nlm.nih.gov/gene/" + gene_id if gene_id else "",
                "role": role, "scope_note": line["note"],
                "figure_a_row": r["Figure A row"], "doi": r["Primary DOI"], "source_locator": r["Original source location"],
            })
    assert all(r["doi"] for r in rows)
    return rows


def go_ontology(path):
    data_version = ""
    terms, parents, aliases = {}, {}, {}
    text = path.read_text(encoding="utf-8")
    for line in text.splitlines()[:8]:
        if line.startswith("data-version: "):
            data_version = line.removeprefix("data-version: ")
    for stanza in text.split("\n\n"):
        lines = stanza.splitlines()
        if not lines or lines[0] != "[Term]" or "is_obsolete: true" in lines:
            continue
        fields = defaultdict(list)
        for line in lines[1:]:
            key, _, value = line.partition(": ")
            fields[key].append(value)
        term = fields["id"][0]
        terms[term] = (fields["name"][0], BRANCHES[fields["namespace"][0]])
        parents[term] = tuple(x.split()[0] for x in fields["is_a"]) + tuple(
            x.split()[1] for x in fields["relationship"] if x.startswith("part_of ")
        )
        aliases.update(dict.fromkeys(fields["alt_id"], term))
    if len(terms) < 30000 or not data_version:
        raise ValueError("GO ontology is incomplete or missing a version")

    @cache
    def ancestors(term):
        branch = terms[term][1]
        return frozenset({term}).union(*(ancestors(parent) for parent in parents[term]
                                       if parent in terms and terms[parent][1] == branch))

    return terms, aliases, ancestors, data_version


def go_memberships(path, tax, symbol_map, ontology):
    members = defaultdict(set)
    terms, aliases, ancestors, _ = ontology
    stats = Counter()
    headers = []
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            if line.startswith("!"):
                if len(headers) < 15 and not stats:
                    headers.append(line.strip())
                continue
            fields = line.rstrip("\n").split("\t")
            primary_taxon = fields[12].split("|")[0]
            if primary_taxon not in {f"taxon:{tax}", f"NCBITaxon:{tax}"} or "NOT" in fields[3].split("|") or fields[6] == "ND":
                continue
            stats["eligible_gaf_rows"] += 1
            ids = symbol_map.get(fields[2], set())
            if len(ids) != 1:
                stats["no_exact_protein_coding_symbol"] += 1
                continue
            term = aliases.get(fields[4], fields[4])
            if term not in terms:
                stats["term_absent_from_ontology"] += 1
                continue
            for related_term in ancestors(term):
                members[related_term].add(next(iter(ids)))
    if len(members) < 1000:
        raise ValueError(f"Incomplete GO coverage for taxon {tax}: {len(members)} terms")
    return members, {"gaf_header": headers, "annotation_rows": dict(stats)}


def kegg_memberships(ref, prefix, recognized_ids):
    members = defaultdict(set)
    names = {}
    path = ref / f"kegg_{prefix}_links.tsv"
    for line in path.read_text(encoding="utf-8").splitlines():
        gene, pathway = line.split("\t")
        gene = gene.removeprefix(prefix + ":")
        if gene in recognized_ids:
            members[pathway.removeprefix("path:")].add(gene)
    for line in (ref / f"kegg_{prefix}_names.tsv").read_text(encoding="utf-8").splitlines():
        pathway, name = line.split("\t", 1)
        names[pathway] = (name.rsplit(" - ", 1)[0], "KEGG")
    if not set(members).issubset(names):
        raise ValueError(f"Some {prefix} pathway memberships have no pathway name")
    return members, names


def upper_tail(population, pathway, selected, hits):
    if hits == 0:
        return 1.0
    return sum(comb(pathway, k) * comb(population - pathway, selected - k)
               for k in range(hits, min(pathway, selected) + 1)) / comb(population, selected)


def bh(rows):
    ranked = sorted(rows, key=lambda row: (row["p_value"], row["term_id"]))
    bound = 1.0
    for i in range(len(ranked), 0, -1):
        row = ranked[i - 1]
        bound = min(bound, row["p_value"] * len(ranked) / i)
        row["bh_fdr"] = bound
    return ranked


def analyze(tax, channel, query, members, terms, gene_names):
    all_terms = sorted(term for term in members if terms[term][1] == channel)
    universe = set().union(*(members[term] for term in all_terms))
    selected = query & universe
    tested_terms = [term for term in all_terms if MIN_TERM <= len(members[term]) <= MAX_TERM]
    def joined_symbols(ids):
        return ";".join(sorted(gene_names[gene] for gene in ids))

    coverage = {"tax_id": tax, "source": channel, "input_n": len(query), "annotated_n": len(selected),
                "background_n": len(universe), "tested_terms": len(tested_terms) if len(selected) >= MIN_QUERY else 0,
                "input_symbols": joined_symbols(query), "annotated_symbols": joined_symbols(selected),
                "unannotated_symbols": joined_symbols(query - selected),
                "status": "EXPLORATORY_ORA" if len(selected) >= MIN_QUERY else "OVERLAP_ONLY_SPARSE"}
    rows = []
    for term in tested_terms:
        term_size = len(members[term])
        overlap = selected & members[term]
        if not overlap and len(selected) < MIN_QUERY:
            continue
        expected = len(selected) * term_size / len(universe)
        rows.append({
            "term_id": term, "term_name": terms[term][0], "term_size": term_size,
            "hit_n": len(overlap), "hit_genes": joined_symbols(overlap), "expected_hits": expected,
            "fold_enrichment": len(overlap) / expected if expected else "",
            "p_value": upper_tail(len(universe), term_size, len(selected), len(overlap)) if len(selected) >= MIN_QUERY else "",
            "bh_fdr": "",
        })
    if len(selected) >= MIN_QUERY:
        rows = bh(rows)
    coverage["terms_with_at_least_2_hits"] = sum(row["hit_n"] >= 2 for row in rows)
    coverage["fdr_005_and_at_least_2_hits"] = sum(row["hit_n"] >= 2 and row["bh_fdr"] != "" and row["bh_fdr"] <= 0.05
                                                     for row in rows)
    return coverage, [row for row in rows if row["hit_n"]]


def write_csv(path, rows, fieldnames=None):
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames or list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def test_gene_deletion(tax, channel, query, members, names, gene_names, baseline):
    supported = [row for row in baseline if row["hit_n"] >= 2 and row["bh_fdr"] != "" and row["bh_fdr"] <= 0.05]
    for gene in sorted(query):
        _, kept_hits = analyze(tax, channel, query - {gene}, members, names, gene_names)
        by_id = {row["term_id"]: row for row in kept_hits}
        for original in supported:
            row = by_id.get(original["term_id"])
            adjusted = row["bh_fdr"] if row else 1.0
            overlap = row["hit_n"] if row else 0
            yield {"source": channel, "term_id": original["term_id"], "term_name": original["term_name"],
                   "removed_gene": gene_names[gene], "full_bh_fdr": original["bh_fdr"], "retained_hit_n": overlap,
                   "retained_bh_fdr": adjusted, "retained_two_hit_threshold": int(overlap >= 2 and adjusted <= 0.05)}


def record_file(path, url):
    with path.open("rb") as handle:
        sha = hashlib.file_digest(handle, "sha256").hexdigest()
    return {"file": path.name, "source_url": url, "sha256": sha, "bytes": path.stat().st_size}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference-dir", type=Path, default=DEFAULT_REF)
    ref = parser.parse_args().reference_dir
    symbols, gene_names, files = {}, {}, []
    for tax, name in ({tax: x[0] for tax, x in SPECIES.items()} | OTHER_SPECIES).items():
        if tax in {"224308", "3847"}:
            continue
        file = name.replace(" ", "_") + ".gene_info.gz"
        division = "Invertebrates" if tax == "6239" else "Mammalia"
        if tax in SPECIES or (ref / file).exists():
            symbols[tax], gene_names[tax] = read_gene_info(ref / file)
            files.append(record_file(ref / file, GENE_INFO + division + "/" + file))
    curated = normalize(symbols)
    ontology = go_ontology(ref / GO_ONTOLOGY_FILE)
    files.extend((record_file(ref / GO_ONTOLOGY_FILE, GO_RELEASE + "ontology/go-basic.obo"),
                  record_file(ref / "kegg_info.txt", KEGG + "info/kegg")))
    mapping_status = dict(Counter(row["mapping_status"] for row in curated))
    metadata = {"go_release_archive": GO_RELEASE, "go_ontology_version": ontology[3],
                "kegg_release_info": (ref / "kegg_info.txt").read_text(),
                "mapping_status": mapping_status, "source_records": len({r["evidence_id"] for r in curated}),
                "go_coverage": {}, "minimum_annotated_query": MIN_QUERY, "term_size_range": [MIN_TERM, MAX_TERM]}
    summary, results, leave_one_out, sensitivity = [], [], [], []
    react_file = ROOT / "download_raw/12_target_update_2026-12-12/NCBI2Reactome_All_Levels.txt"
    files.append(record_file(react_file, "https://reactome.org/download/current/"+react_file.name))
    for tax, (_, prefix, gaf) in SPECIES.items():
        go, gaf_metadata = go_memberships(ref / gaf, tax, symbols[tax], ontology)
        metadata["go_coverage"][tax] = gaf_metadata
        kegg, kegg_names = kegg_memberships(ref, prefix, gene_names[tax])
        files.extend((record_file(ref / gaf, GO_RELEASE + "annotations/gaf/" + gaf),
                      record_file(ref / f"kegg_{prefix}_links.tsv", KEGG + "link/pathway/" + prefix),
                      record_file(ref / f"kegg_{prefix}_names.tsv", KEGG + "list/pathway/" + prefix)))
        react, labels = defaultdict(set), {}
        with react_file.open(encoding="utf8") as fh:
            for gene,term,_,label,code,organism in csv.reader(fh, delimiter="\t"):
                if organism == SPECIES[tax][0] and gene in gene_names[tax]:
                    react[term].add(gene)
                    labels[term]=(label,"Reactome")
        assert react
        for cohort, roles in COHORTS.items():
            if cohort in OMIT and tax != "9606":
                continue
            query = {r["entrez_gene_id"] for r in curated if r["tax_id"] == tax and r["role"] in roles
                     and r["evidence_id"] not in OMIT.get(cohort, set())
                     and r["entrez_gene_id"] and r["grade"] in {"B", "C", "D", "E", "F", "R"}}
            channels = [(key, go, ontology[0]) for key in BRANCHES.values()] + [("KEGG", kegg, kegg_names)]
            for channel, members, names in channels + [("Reactome",react,labels)]:
                coverage, hits = analyze(tax, channel, query, members, names, gene_names[tax])
                summary.append({"cohort": cohort, **coverage})
                results.extend({"cohort": cohort, "tax_id": tax, "source": channel, **row} for row in hits)
                if tax == "9606" and cohort == "redox_dependency":
                    leave_one_out.extend(test_gene_deletion(tax, channel, query, members, names, gene_names[tax], hits))
                    sources = [(r["doi"], r["entrez_gene_id"]) for r in curated if r["tax_id"]==tax and r["role"] in roles and r["entrez_gene_id"] and r["grade"]=="F"]
                    assert query=={gene for _,gene in sources}
                    for doi in sorted({d for d,_ in sources}):
                        reduced={gene for d,gene in sources if d!=doi}
                        cov, sub=analyze(tax,channel,reduced,members,names,gene_names[tax])
                        sensitivity.append(dict(removed_doi=doi,**cov,significant_terms=";".join(x["term_id"] for x in sub if x["hit_n"]>=2 and x["bh_fdr"]!="" and x["bh_fdr"]<=.05)))
    metadata["files"] = files
    write_csv(TABLES / "Redox_Target_Gene_Evidence.csv", curated)
    write_csv(TABLES / "Redox_Target_Pathway_Coverage.csv", summary)
    write_csv(TABLES / "Redox_Target_Pathway_Leave_One_DOI_Out.csv", sensitivity)
    write_csv(TABLES / "Redox_Target_Pathway_Pilot.csv", results)
    write_csv(TABLES / "Redox_Target_Pathway_Leave_One_Gene_Out.csv", leave_one_out, (
        "source", "term_id", "term_name", "removed_gene", "full_bh_fdr", "retained_hit_n",
        "retained_bh_fdr", "retained_two_hit_threshold",
    ))
    (AUDIT / "Redox_Target_Pathway_Reference_Manifest.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(f"{metadata['source_records']} evidence records; {len(curated)} gene/role rows; {len(summary)} cohort/source checks")
    print(f"{sum(row['status'] == 'EXPLORATORY_ORA' for row in summary)} exploratory tests; {len(results)} pathway hit rows")


if __name__ == "__main__":
    main()
