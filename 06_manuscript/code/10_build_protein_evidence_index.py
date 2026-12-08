"""Build the target evidence index from repository records and targeted primary checks."""

import csv
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "06_manuscript/result/table/evidence"
COMPOUNDS = (
    "Quercetin", "Catechin", "Hesperetin", "Genistein", "Hesperidin", "Myricetin",
    "p-Coumaric acid", "Chlorogenic acid", "Gallic acid", "Syringic acid", "L-Ascorbic acid",
)

# Match named entities only. Label unresolved isoforms as families.
ALIASES = {
    "NFE2L2": r"NRF2|NFE2L2", "BACH1": "BACH1", "KEAP1": "KEAP1",
    "GCLC": "GCLC", "GCLM": "GCLM", "HMOX1": r"HMOX1|HO-1", "NQO1": "NQO1",
    "SQSTM1": r"SQSTM1|p62", "SOD1": r"SOD1(?:/2)?", "SOD2": r"SOD2|SOD1/2|MnSOD",
    "SOD family": r"SOD(?!\s*/\s*\d)", "CAT": "CAT", "GPX family": r"GPx|GSH-Px",
    "GPX4": "GPX4", "ACSL4": "ACSL4", "TXN1": r"TXN1(?:/TXN2)?",
    "TXN2": "TXN2", "thioredoxin family": "thioredoxin",
    "TXNRD family": "TrxR|TXNRD", "PRDX family": "peroxiredoxin",
    "PRDX4": "PRDX4", "NOX family": r"NOX|NADPH oxidase",
    "NOX4": "NOX4", "CYBA": "p22phox", "NCF1": "p47phox", "NCF2": "p67phox",
    "PI3K family": "PI3K", "AKT family": "AKT", "MAPK family": "MAPK",
    "p38 MAPK family": "p38", "MAP3K7": "TAK1", "MAPK8": "JNK1(?:/2)?",
    "MAPK9": "JNK2|JNK1/2", "NF-kappaB family": "NF-[kκ]B", "RELA": "p65",
    "TLR4": "TLR4", "MYD88": "MYD88", "HMGB1": "HMGB1",
    "HIF1A": "HIF1A|HIF-1alpha", "HIF-1 complex": "HIF-1(?!alpha)",
    "PPARGC1A": "PGC-1alpha", "PPARA": "PPAR-alpha", "PPARG": "PPARgamma",
    "SIRT1": "SIRT1", "SIRT3": "SIRT3", "AMPK complex": "AMPK", "CFTR": "CFTR",
    "FOXO family": r"FOXO(?!3)", "FOXO3": "FoxO3a?", "DAF-16 (C. elegans)": "DAF-16",
    "SLC7A11": "SLC7A11", "NLRP3": "NLRP3", "PTGS2": "COX-2",
    "TFAM": "mtTFA|TFAM", "RARG": "RARgamma", "PINK1": "PINK1",
    "PRKN": "Parkin", "CTSB": "cathepsin B", "WWP1": "WWP1",
    "HSPA5": "Grp78", "UGT family": "UDP-GT",
}
PATTERNS = {
    key: re.compile(r"(?<![\w])(?:" + value + r")(?![\w])", re.I)
    for key, value in ALIASES.items()
}

PRIMARY = (
    ("Quercetin", "XO (XDH)", "STRUCTURAL_BINDING", "10.1021/np500320g",
     "Bovine XO-quercetin X-ray co-crystal, PDB 3NVY, 2.00 angstrom.", "Co-crystal; species-specific."),
    ("Quercetin", "XO (XDH)", "ENZYME_ACTIVITY", "10.1016/j.ijbiomac.2018.01.190",
     "Reversible inhibition of XO-catalysed urate and superoxide production.", "Isolated enzyme and kinetic readouts."),
    ("Hesperetin", "XO (XDH)", "BIOPHYSICAL_INTERACTION", "PMID:40010462",
     "Spectroscopy and competitive enzyme inhibition; Ki 2.15 +/- 0.05 uM.", "Abstract; binding-site assignment has a separate evidence limit."),
    ("Genistein", "XO (XDH)", "BIOPHYSICAL_INTERACTION", "10.1016/j.jphotobiol.2015.10.022",
     "Bovine milk XO: competitive inhibition and spectroscopic interaction.", "Active-pocket pose inferred; potency varies across assays."),
    ("Genistein", "XO (XDH)", "ENZYME_ACTIVITY", "10.1002/open.202400127",
     "Weak XO inhibition in the later bioflavonoid comparison.", "Preserve alongside the earlier positive result."),
    ("Myricetin", "XO (XDH)", "BIOPHYSICAL_INTERACTION", "10.1039/C8RA09926J",
     "Fluorescence quenching (Fig. 1), binding analysis and activity comparison.", "Spectroscopic evidence; no co-crystal."),
    ("Catechin", "XO (XDH)", "ENZYME_ACTIVITY", "10.1039/C8RA09926J",
     "Catechin included in the biochemical flavonoid panel.", "Comparator coverage; no strong inhibition assigned here."),
    ("Chlorogenic acid", "XO (XDH)", "ENZYME_ACTIVITY", "10.1055/s-0029-1185521",
     "Mixed-type XO inhibition.", "Binding-domain assignment inferred from enzyme kinetics."),
    ("Gallic acid", "XO (XDH)", "ENZYME_ACTIVITY", "10.3390/foods14193404",
     "Bovine XO inhibition, Figure 1C; IC50 0.87 +/- 0.03 mM.", "HPLC urate readout in a single-compound assay."),
    ("p-Coumaric acid", "XO (XDH)", "ENZYME_ACTIVITY", "10.3390/foods14193404",
     "Bovine XO inhibition, Figure 1B; IC50 7.61 +/- 0.30 mM.", "Millimolar enzyme result; transfer to screen concentrations is unresolved."),
    ("Gallic acid", "LPO", "ENZYME_ACTIVITY", "10.3109/14756366.2014.949254",
     "Purified bovine lactoperoxidase inhibition panel, kinetic table.", "Peroxidase modulation in a defined enzyme system."),
    ("Syringic acid", "LPO", "ENZYME_ACTIVITY", "10.3109/14756366.2014.949254",
     "Purified bovine lactoperoxidase inhibition panel, kinetic table.", "Peroxidase modulation in a defined enzyme system."),
    ("p-Coumaric acid", "LPO", "ENZYME_ACTIVITY", "10.3109/14756366.2014.949254",
     "Purified bovine lactoperoxidase inhibition panel, kinetic table.", "Peroxidase modulation in a defined enzyme system."),
    ("Quercetin", "LPO", "ENZYME_ACTIVITY", "10.3109/14756366.2014.949254",
     "Purified bovine lactoperoxidase inhibition panel, kinetic table.", "Peroxidase modulation in a defined enzyme system."),
    ("Myricetin", "TXNRD1", "ENZYME_ACTIVITY", "10.1158/0008-5472.CAN-05-3310",
     "Inhibition of mammalian TrxR; Sec498 mutant supports a role for the active-site selenocysteine.",
     "Active-site mechanism supported; covalent adduct identity remains unassigned."),
    ("Quercetin", "TXNRD1", "ENZYME_ACTIVITY", "10.1158/0008-5472.CAN-05-3310",
     "Inhibition in the mammalian thioredoxin reductase assay.", "Lower thioredoxin recycling can oppose cellular antioxidant defence."),
    ("Quercetin", "15-lipoxygenase-1", "ENZYME_ACTIVITY", "PMID:12628491",
     "Rabbit reticulocyte 15-LOX time course shows inhibition and time-dependent inactivation.",
     "Species and enzyme context control applicability."),
    ("L-Ascorbic acid", "Polyphenol oxidase (EC 1.10.3.1)", "ENZYME_ACTIVITY", "10.1042/bj0980567",
     "Tobacco-leaf enzyme preparation: inhibition plus reduction of chlorogenic acid quinone.",
     "Plant enzyme activity and quinone reduction are separate observations."),
    ("Chlorogenic acid", "Polyphenol oxidase (EC 1.10.3.1)", "ENZYME_SUBSTRATE", "10.1042/bj0980567",
     "Plant enzyme oxidises chlorogenic acid to a quinone.", "Substrate relationship."),
    ("p-Coumaric acid", "BACH1", "FUNCTIONAL_MEDIATOR", "10.1038/s41401-025-01510-0",
     "BACH1 nuclear export and degradation; overexpression blocks protection in HT22 cells.",
     "Perturbation demonstrates functional involvement in this model."),
    ("p-Coumaric acid", "NOX4", "DOWNSTREAM_NODE", "10.1038/s41401-025-01510-0",
     "BACH1 regulates NOX4 expression in glutamate-stressed neurons.", "Downstream of BACH1."),
)


def extract_nodes(text):
    return [node for node, pattern in PATTERNS.items() if pattern.search(text)]


def records(filename):
    with (EVIDENCE / filename).open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def link(identifier):
    if identifier.startswith("PMID:"):
        return f"[{identifier}](https://pubmed.ncbi.nlm.nih.gov/{identifier[5:]}/)"
    return f"[{identifier}](https://doi.org/{identifier})" if identifier else "Source ID pending"


def md_cell(value):
    return value.replace("|", "/").replace("\n", " ")


def build():
    results = {compound: [] for compound in COMPOUNDS}
    priority = {
        "FUNCTIONAL_PARTICIPATION_SUPPORTED": "FUNCTIONAL_MEDIATOR",
        "READOUT_ONLY": "MEASURED_READOUT",
        "UNRESOLVED_PROTEIN_OR_EVIDENCE": "SOURCE_PENDING",
    }
    for row in records("04_candidate_in_vivo_mechanism_evidence.csv"):
        compound = row["compound"]
        grade = priority.get(row["target_confirmation_class"])
        if compound not in results or not grade:
            continue
        nodes = extract_nodes(row["molecular_node"]) or [row["molecular_node"]]
        identifier = row["doi"] or (f"PMID:{row['pmid']}" if row["pmid"] else "")
        for node in nodes:
            results[compound].append((
                node, grade, identifier, f'{row["observation_id"]}; {row["source_locator"]}',
                f'{row["observed_direction"]} {row["interpretation_boundary"]}',
            ))
    for row in records("audit/Pathway_Fulltext_Verification_2026-11-27.csv"):
        compound = row["compound"]
        if compound not in results or row["action"] not in {"UPGRADE", "REASSIGN"}:
            continue
        # This audit identifier resolves to a knee anatomy study.
        if row["pmid"] == "41027463":
            continue
        identifier = row["doi"] or (f"PMID:{row['pmid']}" if row["pmid"] else "")
        for node in extract_nodes(row["reason"]):
            results[compound].append((
                node, "AUDIT_NAMED_NODE", identifier,
                f'{row["searched_pathway"]}; {row["grade"]}; PMID {row["pmid"]}',
                row["reason"] + ". Audit-named node; confirm the individual figure/readout before upgrading.",
            ))
    for compound, node, grade, identifier, finding, boundary in PRIMARY:
        results[compound].append((node, grade, identifier, finding, boundary))
    return results


def main():
    results = build()
    assert all(results.values()), "Missing a candidate"
    counts = Counter(row[1] for rows in results.values() for row in set(rows))
    all_rows = [row for rows in results.values() for row in rows]
    all_nodes = {row[0] for row in all_rows}
    pairs = {(compound, row[0]) for compound, rows in results.items() for row in rows}
    lines = [
        "# Protein target evidence for the 11 dietary candidates",
        "",
        f"Coverage: **{len(pairs)} compound-to-node pairs, {len(all_nodes)} distinct node labels**, and "
        f"**{sum(counts.values())} evidence rows**. Labels include proteins, families and complexes; multiple rows may come from one study.",
        "",
        "The inventory scans explicit names in the in-vivo mechanism observations and accepted or reassigned full-text audit summaries. "
        "Targeted original papers add structural, biochemical and functional evidence. "
        "An audit-named node is an evidence lead and may represent a model component or a pathway marker. "
        "Absence of a row indicates a coverage gap. The inventory is scoped to redox mechanisms and the available reviewed records.",
        "",
        "No combination mechanism in the target aqueous assay is assigned from a shared protein alone. "
        "The XO and TXNRD assays describe upstream effects in opposite directions for ROS control: "
        "inhibiting XO can lower enzyme-generated ROS; inhibiting TXNRD can reduce thioredoxin recycling.",
        "",
        "| Evidence category | Rows |",
        "|---|---:|",
        *[f"| {grade} | {count} |" for grade, count in sorted(counts.items())],
    ]
    for compound, rows in results.items():
        lines.extend(("", f"## {compound}", "", "| Protein or node | Evidence | Source | Locator or finding | Scope |",
                      "|---|---|---|---|---|"))
        for node, grade, source, location, finding in sorted(set(rows)):
            fields = (node, grade, link(source), location, finding)
            lines.append("| " + " | ".join(map(md_cell, fields)) + " |")
    output = ROOT / "06_manuscript/result/document/evidence/Protein_Target_Evidence_Index.md"
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(pairs)} compound-node pairs; {len(all_nodes)} node labels; {sum(counts.values())} evidence rows")


if __name__ == "__main__":
    main()
