"""Render the protein table and database query coverage from the curated and raw JSON."""

import csv
import json
from collections import Counter
from pathlib import Path


MANUSCRIPT = Path(__file__).resolve().parents[1]
AUDIT = MANUSCRIPT / "result/table/evidence/audit"
OUTPUT = MANUSCRIPT / "result/document/evidence/Strong_Redox_Target_Evidence_Table.md"
FIGURE_SOURCES = OUTPUT.with_name("Reaction_Network_Figure_Evidence.md")
CSV_OUTPUT = AUDIT.parent / "Redox_Target_Evidence.csv"
FOLLOWUP = AUDIT / "Followup_Redox_Targets_2026-12-10.json"
GRADES = {
    "D": "Experimental structure with matched chemical identity; ligand role is explicit",
    "B": "Biophysical binding or interaction, with assay material specified",
    "C": "Cellular engagement, such as CETSA; direct purified binding remains unassigned",
    "E": "Defined enzyme response; substrate competition and detection interference retain their assay boundaries",
    "F": "Functional perturbation; the affected endpoint is restricted to what the perturbation tested",
    "P": "Primary research lead awaiting full-text, panel-level or chemical-identity verification",
    "R": "Parallel expression, activity or pathway readouts",
    "N": "Negative or context-dependent result",
    "X": "Physical protein evidence outside the redox question",
}
PLOT_GRADES = set("DBCEF")
FIGURE_DETAIL_IDS = {
    "XO (XDH)": ["XO-Q-E"],
    "NRF2 (NFE2L2)": ["NRF2-CGA-RETINA-2026"],
    "SIRT3 / AMPK": ["SIRT3-Q-SCC15"],
    "ACK1 / BACH1 / NOX4": ["TNK-PC"],
    "HSPA1L / GPX4": ["HSPA-HD-B"],
}


def md_row(*values):
    return "| " + " | ".join(str(x).replace("|", "/").replace("\n", " ") for x in values) + " |"


def source_link(url):
    label = url.split("doi.org/")[-1] if "doi.org/" in url else url.rstrip("/").split("/")[-1]
    if "bindingdb.org" in url:
        label = "BindingDB 51332626"
    if "uniprot.org" in url and label == "entry":
        label = "UniProt " + url.rstrip("/").split("/")[-2]
    return f"[{label}]({url})"


def figure_row_records(data):
    for i, row in enumerate(data["map_rows"] + data["context_map_rows"], start=1):
        detail = FIGURE_DETAIL_IDS.get(row["protein"], []) + row.get("detail_records", [])
        yield i, row, row["records"] + detail


def figure_evidence(data, records):
    """List experimental links in the same order as the combined figure."""
    lines = [
        "# Evidence for the combined antioxidant reaction network",
        "",
        "Rows follow the order of the three panels in the "
        "[combined figure](../../figure/previews/antioxidant_reaction_network_combined.svg). "
        "Each DOI is clickable. Database accessions link to the exact reference entry when available. "
        "A = single-compound target evidence, B = reference reactions, C = pair experiments.",
        "",
        "## A. Experimentally supported targets",
        "",
        "D = structure, B = biophysical interaction, C = cellular engagement, E = enzyme assay, "
        "F = functional perturbation. P flags a held supporting claim in the crosswalk. See the [full target table](Strong_Redox_Target_Evidence_Table.md) "
        "for molecular location, quantities and interpretation limits.",
        "",
        "| Figure row | Protein / step | Compound | Evidence record | Source locator | DOI / database |",
        "|---|---|---|---|---|---|",
    ]
    first_context = len(data["map_rows"]) + 1
    for i, row, row_records in figure_row_records(data):
        if i == first_context:
            lines.extend(("", "### Recent target evidence for inflammation endpoints", "",
                          "| Figure row | Protein / step | Compound | Evidence record | Source locator | DOI / database |",
                          "|---|---|---|---|---|---|"))
        for rid in row_records:
            r = records[rid]
            lines.append(md_row(
                f"A{i:02}", row["protein"], r["compound"], f'{r["grade"]} · {rid}',
                r["locator"], " · ".join(map(source_link, r["sources"])),
            ))
    pending = records["HMGB-SA"]
    lines.extend(("", f"The syringic acid HMGB1 lead (`{pending['id']}`) awaits full-text review. "
                      + " · ".join(map(source_link, pending["sources"]))))
    return lines


def reference_reactions():
    reactome = "https://reactome.org/content/detail/"
    rows = [
        ("GCL", "Glutamate and cysteine form gamma-glutamylcysteine with ATP consumption.",
         "First ligation step; human pathway and recombinant enzyme study",
         reactome + "R-HSA-174367", "https://doi.org/10.1006/prep.1998.0897"),
        ("GSS", "Gamma-glutamylcysteine and glycine form GSH with ATP consumption.",
         "Human GSS:Mg2+ dimer synthesises GSH; original human enzyme characterisation",
         reactome + "R-HSA-174394", "https://doi.org/10.1042/bj3100353"),
        ("GPX1", "Hydrogen peroxide and 2 GSH yield 2 water and GSSG.",
         "Human GPX1 reference reaction; experimental peroxide function in red blood cells",
         reactome + "R-HSA-3323013", "https://doi.org/10.1089/ars.2009.2701"),
        ("GPX4", "Lipid hydroperoxide and 2 GSH yield lipid alcohol, GSSG and water.",
         "Canonical GPX4 catalytic activity; Reactome shows a defined lipid hydroperoxide example",
         "https://www.uniprot.org/uniprotkb/P36969/entry", reactome + "R-HSA-9020273",
         "https://doi.org/10.1016/j.freeradbiomed.2017.07.010"),
        ("GSR", "GSSG, NADPH and a proton yield 2 GSH and NADP+.",
         "Human mitochondrial GSR reaction and human enzyme catalytic-cycle study",
         reactome + "R-HSA-3323079", "https://doi.org/10.1016/j.jmb.2008.06.083"),
        ("PRDX", "Hydrogen peroxide is converted to water as thioredoxin is oxidised.",
         "Human cytosolic PRDX1/2/5 and mitochondrial PRDX3/5 reactions",
         reactome + "R-HSA-3341343", reactome + "R-HSA-3322995",
         "https://doi.org/10.1074/jbc.273.11.6297", "https://doi.org/10.1016/j.jmb.2007.07.018"),
        ("TXNRD", "Oxidised thioredoxin is reduced using NADPH.",
         "Human thioredoxin regeneration; cytosolic TXNRD1 and mitochondrial TXNRD2 routes",
         reactome + "R-HSA-73646", reactome + "R-HSA-3323050",
         "https://doi.org/10.1016/j.freeradbiomed.2010.12.015"),
        ("Grx", "Glutaredoxin supports GSH-dependent reduction of DHA to ascorbate.",
         "Human neutrophil lysates; enzyme identification and HPLC ascorbate readout",
         "https://doi.org/10.1042/bj3150931", "https://doi.org/10.1016/S0021-9258(18)55401-6"),
        ("XO", "Xanthine oxidation supports formation of superoxide and/or hydrogen peroxide.",
         "Kelley et al., oxygen-dependent XO product measurements; the figure shows a schematic reaction",
         "https://doi.org/10.1016/j.freeradbiomed.2009.11.012", "https://www.uniprot.org/uniprotkb/P47989/entry"),
        ("GSTO1 footnote", "Ascorbate occupies the G-site as product.",
         "Human GSTO1 C32S structure, 1.70 angstrom, ligand ASC",
         "https://doi.org/10.1016/j.jmb.2012.04.014", "https://www.rcsb.org/structure/3VLN",
         "https://doi.org/10.2210/pdb3VLN/pdb"),
    ]
    lines = [
        "", "## B. Redox reference reactions", "",
        "These rows document reference biochemistry. Reactome and UniProt links identify curated reactions "
        "or proteins. DOI links identify primary studies where listed.",
        "",
        "| Figure row | Enzyme | Reaction shown | Source locator | DOI / database |",
        "|---|---|---|---|---|",
    ]
    for i, (enzyme, reaction, locator, *urls) in enumerate(rows, start=1):
        lines.append(md_row(f"B{i:02}", enzyme, reaction, locator, " · ".join(map(source_link, urls))))
    return lines


def pair_experiments():
    rows = [
        ("Quercetin + ascorbate", "H2O2 oxidation kinetics. Quercetin oxidises slower, ascorbate faster.",
         "Table 3; capillary electrophoresis rate comparison", "10.1002/elps.200410086"),
        ("Quercetin + ascorbate", "Laser-generated quercetin radicals are repaired in aqueous solution.",
         "Figures 4–5; kinetic repair experiments and pH dependence", "10.1002/chem.202001956"),
        ("Chlorogenic acid + ascorbate", "Ascorbate reduces the preformed chlorogenic acid quinone.",
         "Ascorbate subsection, pp. 572–573; Table 2; tobacco-leaf oxidase preparation", "10.1042/bj0980567"),
        ("(+)-Catechin + quercetin", "Quercetin partially suppresses 6,8-dinitrosocatechin formation.",
         "Publisher abstract; simulated gastric nitrite reaction; exact figure locator pending",
         "10.1021/jf500860s"),
        ("Catechin + quercetin", "Platelet PKC/NOX activation and superoxide fall; NO rises.",
         "Publisher abstract on PKC-dependent platelet recruitment; full figure and catechin stereochemistry pending",
         "10.1096/fj.05-5269com"),
        ("Gallic acid + syringic acid", "Equimolar ORAC: 26 +/- 6 vs 34 uM Trolox equivalents, about 24% below the calculation.",
         "Table 5, G + Sy row; table-resolved compound identity and additive comparator at the stated 5 uM level",
         "10.3390/antiox11091784"),
        ("Gallic acid + chlorogenic acid", "DPPH: 44.96% vs 44.03% radical scavenging, +0.93 percentage points.",
         "Table 1, AC row; methanolic stocks; 0.1 mM each in premix; 515 nm at 30 min",
         "10.3390/molecules171112657"),
        ("Myricetin + ascorbate", "Ascorbate slowed myricetin degradation in the peroxide stability model.",
         "Figure 11; 20% ethanol, 1.5% hydrogen peroxide, 0.1% ascorbic acid",
         "10.1208/s12249-015-0329-6"),
        ("Catechin + ascorbate", "At 10 mM, ascorbate reduced catechin stability; citrate modified the rate.",
         "Figures 1–2; 1 mM catechin, 10 mM ascorbate, phosphate buffer initially pH 6.0, 60 C",
         "10.3136/fstr.16.111"),
        ("Catechin + quercetin (footnote)", "25 uM catechin plus 5 uM quercetin lowered the DCF oxidation signal.",
         "Figure 1 and Methods; collagen-stimulated human platelets; reported catechin configuration unresolved",
         "10.1093/ajcn/72.5.1150"),
    ]
    lines = [
        "", "## C. Observed pair effects", "",
        "The assay, model and comparator apply to the stated row. The 55 project pairs await classification in the target aqueous assay.",
        "", "| Figure row | Pair | Reported result | Source locator and conditions | DOI |",
        "|---|---|---|---|---|",
    ]
    for i, (pair, result, locator, doi) in enumerate(rows, start=1):
        lines.append(md_row(f"C{i:02}", pair, result, locator, source_link("https://doi.org/" + doi)))
    return lines


def discovery_rows():
    data = json.loads((AUDIT / "Target_Database_Discovery_2026-12-07.json").read_text(encoding="utf-8"))
    for row in data["records"]:
        ch, pdb = row["chembl"], row["rcsb"]
        activities = ch.get("activities", [])
        typed = [a for a in activities if a.get("assay_type") in {"B", "F"}]
        ch_count = len(typed) if ch["status"] != "ERROR" else "Unavailable"
        untyped = len(activities) - len(typed) if ch["status"] != "ERROR" else "Unavailable"
        pdb_count = len(pdb.get("pdb_ids", [])) if pdb["status"] != "ERROR" else "Unavailable"
        target_count = len({
            a["target_chembl_id"] for a in typed if a.get("target_chembl_id")
        }) if ch["status"] != "ERROR" else "Unavailable"
        molecules = ", ".join(ch.get("matching_molecules", [])) or ch["status"]
        if ch["status"] == "PARTIAL":
            molecules += " (partial retrieval)"
        yield md_row(
            row["compound"], row["full_inchikey"], molecules,
            ch_count, untyped, target_count, ", ".join(pdb.get("ccd_ids", [])) or pdb["status"], pdb_count,
        )


def export_evidence_csv(data, records, recent_records, followup):
    """Export filterable evidence, with the primary DOI in its own column."""
    cids = {c["name"]: c["cid"] for c in data["compounds"]}
    figure = {}
    for i, _, row_records in figure_row_records(data):
        for rid in row_records:
            figure[rid] = f"A{i:02}"
    with CSV_OUTPUT.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        batch = {row["id"]: f'{followup["review_date"]} update' for row in followup["new_records"]}
        batch.update({rid: f'{followup["review_date"]} reviewed' for rid in followup["revisions"]})
        batch.update({r["id"]: "2026-12-12 update" for r in data["latest"]["new_records"]})
        batch.update({rid:"2026-12-12 reviewed" for rid in data["latest"]["revisions"]})
        writer.writerow(("Evidence ID", "Compound", "PubChem CID", "Protein or pathway", "Protein location",
                         "Grade", "Evidence type", "Direction", "Experiment or model", "Endpoint and limit",
                         "Original source location", "Publication year", "Primary DOI", "DOI URL", "Additional sources",
                         "Figure A row", "Review batch"))
        for r in sorted(records.values(), key=lambda r: (r["compound"], r["id"] not in recent_records, r["id"])):
            doi_urls = [s for s in r["sources"] if s.startswith("https://doi.org/")]
            primary = next(iter(doi_urls), "")
            writer.writerow((r["id"], r["compound"], cids[r["compound"]], r["target"], r["site"],
                             r["grade"], GRADES[r["grade"]], r["direction"], r["model"], r["outcome"],
                             r["locator"], r.get("year", data["latest"]["publication_years"].get(r["id"], "")), primary.removeprefix("https://doi.org/"), primary,
                             " | ".join(s for s in r["sources"] if s != primary), figure.get(r["id"], ""),
                             batch.get(r["id"], "2026-12-08 update" if r["id"] in recent_records else "Prior curation")))


def main():
    data = json.loads((AUDIT / "Curated_Redox_Targets_2026-12-07.json").read_text(encoding="utf-8"))
    recent = json.loads((AUDIT / "Recent_Redox_Targets_2026-12-08.json").read_text(encoding="utf-8"))
    followup = json.loads(FOLLOWUP.read_text(encoding="utf-8"))
    original_records = data["records"] + recent["records"]
    assert set(followup["revisions"]).issubset({r["id"] for r in original_records})
    data["records"] = [r | followup["revisions"].get(r["id"], {}) for r in original_records] + followup["new_records"]
    original_rows = data["map_rows"] + recent["redox_map_rows"]
    assert set(followup["map_updates"]).issubset({r["protein"] for r in original_rows})
    data["map_rows"] = [r | followup["map_updates"].get(r["protein"], {}) for r in original_rows] + followup["redox_map_rows"]
    data["context_map_rows"] = recent["context_map_rows"]
    data["latest"] = json.loads((AUDIT / "Target_Review_2026-12-12.json").read_text(encoding="utf8"))
    data["records"].extend(data["latest"]["new_records"])
    data["records"] = [r | data["latest"]["revisions"].get(r["id"],{}) for r in data["records"]]
    data["map_rows"].extend(data["latest"]["redox_map_rows"])
    records = {r["id"]: r for r in data["records"]}
    recent_records = {r["id"]: r for r in recent["records"]}
    compounds = {c["name"] for c in data["compounds"]}
    map_ids = {rid for row in data["map_rows"] for rid in row["records"]}
    context_ids = {rid for row in data["context_map_rows"] for rid in row["records"] + row["detail_records"]}
    recent_dois = {r["sources"][0].lower() for r in recent["records"]}
    prior_dois = {s.lower() for r in original_records if r["id"] not in recent_records
                  for s in r["sources"] if s.startswith("https://doi.org/")}
    assert len(compounds) == 11 and len(records) == len(data["records"])
    assert {r["compound"] for r in records.values()} == compounds
    assert {r["compound"] for r in recent["records"]} == compounds == set(recent["search_terms"])
    assert all(records[rid]["grade"] in PLOT_GRADES for rid in map_ids | context_ids)
    assert all(s.startswith("https://doi.org/") for s in recent_dois)
    assert recent_dois.isdisjoint(prior_dois)
    assert all(r["sources"] and r["site"] and r["locator"] for r in records.values())
    counts = Counter(r["grade"] for r in records.values())
    lines = [
        "# Redox target evidence for 11 dietary compounds",
        "",
        f"Version 2026-12-12. The table contains **{len(records)} curated experimental/context records**. "
        f"The figure places **{len(map_ids)} connecting records** into **{len(data['map_rows'])} redox target rows** "
        f"and includes **{len(data['context_map_rows'])} labelled inflammation rows**.",
        "",
        "[Figure evidence by panel and row](Reaction_Network_Figure_Evidence.md) includes the reference reactions and pair experiments.",
        "",
        "[Filterable evidence table for Excel](../../table/evidence/Redox_Target_Evidence.csv). "
        "Start with the Review batch, Grade, Primary DOI and Figure A row columns.",
        "[Updated audit](QC_Report.md) covers source matching and open decisions.",
        "",
        "## Recent primary studies",
        "",
        f"The {recent['search_date']} focused search covered {recent['publication_window']} for all {len(compounds)} compounds. "
        f"It added **{len(recent_records)} records from {len(recent_dois)} DOI reports**. "
        "Search leads were checked against PubMed or publisher records, and against the accessible primary text when available. "
        "The search covers selected mechanisms. Assay rows from the same report remain linked by DOI.",
        "",
        "| Compound | Search terms | Added records |",
        "|---|---|---|",
        *[md_row(name, terms, ", ".join(r["id"] for r in recent["records"] if r["compound"] == name))
          for name, terms in recent["search_terms"].items()],
        "",
        "The companion protein evidence index includes downstream markers, families and audit leads. "
        "The present table uses chemical identity, target localisation, intervention direction and the measured endpoint "
        "to qualify individual records. Multiple assays or database IDs attributed to one paper remain one source.",
        "",
        "## Database discovery",
        "",
        "ChEMBL compound identities use the complete InChIKey. The assay retrieval covers ChEMBL B/F activities. These may include assay targets that are "
        "cell lines, organisms, nominal assay annotations or proteins outside the redox question. "
        "RCSB PDB component searches also use the full InChIKey. An exact PDB component match can represent a substrate, reaction product, additive or inhibitor. "
        "Individual records were then traced to candidate material, protein identity, organism and primary assays. "
        "The December 12 audit separately reports PubChem and BindingDB results for all eleven parent structures.",
        "",
        "[ChEMBL web services](https://chembl.gitbook.io/chembl-interface-documentation/web-services/chembl-data-web-services) · "
        "[RCSB chemical search](https://search.rcsb.org/chemical-search-attributes.html)",
        "",
        "| Compound | Full InChIKey | ChEMBL molecule | Typed B/F rows | Rows missing assay type | Distinct IDs in typed rows | RCSB ligand CCD | Experimental PDB hits |",
        "|---|---|---|---:|---:|---:|---|---:|",
        *discovery_rows(),
        "",
        "An unavailable query is a retrieval failure. A partial count includes only returned pages. "
        "The raw discovery records and status are saved in "
        "[the database audit JSON](../../table/evidence/audit/Target_Database_Discovery_2026-12-07.json). "
        "This is a scoped curation, with no claim of an exhaustive set of direct redox targets.",
        "",
        "## Experimental evidence",
        "",
        "D/B/C/E/F describe experiments that answer different questions. D can resolve physical position and ligand role. "
        "F tests dependency for a specified biological endpoint and may support a downstream mediator. "
        "Arrows here describe the measured effect of a single compound. Shared targets motivate mixture experiments; "
        "synergy or antagonism needs a combination measurement and an additive reference.",
        "",
        "| Grade | Evidence | Records |",
        "|---|---|---:|",
        *[md_row(grade, definition, counts[grade]) for grade, definition in GRADES.items()],
        "",
        "| ID | Compound | Protein / location | Evidence & direction | Model | Redox endpoint and limit | Source locator | Original source or accession |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for compound in data["compounds"]:
        for r in records.values():
            if r["compound"] == compound["name"]:
                lines.append(md_row(
                    r["id"] + (" · new" if r["id"] in recent_records else ""),
                    r["compound"], r["target"] + ". " + r["site"],
                    f'**{r["grade"]}**. {r["direction"]}', r["model"], r["outcome"],
                    r["locator"], " · ".join(map(source_link, r["sources"])),
                ))
    lines.extend((
        "", "## Identity and endpoint decisions", "",
        "- (+)-Catechin in the project is CID 9064. RCSB 4C94 contains an exact catechin ligand in a strawberry allergen, "
        "while CCD 28E has different stereochemistry. The structural hits are excluded from the redox map. "
        "[4C94](https://www.rcsb.org/structure/4C94) · [28E](https://www.rcsb.org/ligand/28E)",
        "- Chlorogenic acid requires exact positional and stereochemical identity. The 5MCB/CGG structure differs from the project full InChIKey, "
        "so this entry does not establish an interaction for the project form. Separate 3-CQA and 5-CQA activity values remain distinct. "
        "[5MCB](https://www.rcsb.org/structure/5MCB) · [CGG](https://www.rcsb.org/ligand/CGG)",
        "- Hesperidin and hesperetin have separate identities. In the HSPA1L study, the thermophoresis assay used lysate. "
        "GPX4 stability and redox readouts were interpreted in the keratinocyte perturbation experiment. "
        "[HSPA1L study](https://doi.org/10.3390/antiox15040484)",
        "- Syringic acid has liver NRF2/HMOX1 and liver/kidney CAT/SOD readouts. HMGB1 source status and the limitations of its isolated enzyme assays "
        "are documented in the coverage follow-up. The bovine LPO assay uses a redox-sensitive coupled readout. "
        "[HMGB1](https://doi.org/10.1111/cbdd.14326) · [LPO](https://doi.org/10.3109/14756366.2014.949254)",
        "- The earlier syringic acid SIRT3/AMPK/FOXO3 audit lead was removed from the derived index. Its "
        "identifier resolves to a knee anatomy article; the original audit row is retained as provenance. "
        "[PMID 41027463](https://pubmed.ncbi.nlm.nih.gov/41027463/)",
        "- A published catechin plus quercetin combination reduced PKC/NADPH oxidase activation and superoxide in human platelets. "
        "The precursor study used nominal 25 uM catechin and 5 uM quercetin. Catechin stereochemistry is unassigned in that methods description. "
        "These platelet results are tracked as a combination lead, with the aqueous project endpoint still open. "
        "[PKC/NADPH oxidase study](https://doi.org/10.1096/fj.05-5269com) · [Platelet concentration study](https://doi.org/10.1093/ajcn/72.5.1150)",
        "", "## Reproduction", "",
        "From the repository root, use Python 3 to run `06_manuscript/code/11_mine_compound_targets.py --resume` "
        "to retrieve missing public database pages. Run `06_manuscript/code/13_build_strong_redox_target_table.py` "
        "to regenerate this table. Run `Rscript 06_manuscript/code/12_render_target_evidence_map.R` "
        "with jsonlite and svglite installed to render the map. The map and table share the curated JSON and record IDs.",
        "Run `Rscript 06_manuscript/code/14_render_integrated_reaction_network.R` to assemble the target, reference reaction and pair panels.",
    ))
    export_evidence_csv(data, records, recent_records, followup)
    OUTPUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    figure_lines = figure_evidence(data, records) + reference_reactions() + pair_experiments()
    FIGURE_SOURCES.write_text("\n".join(figure_lines) + "\n", encoding="utf-8")
    print(f"{len(records)} records; {len(compounds)} compounds; {len(map_ids)} figure connections")


if __name__ == "__main__":
    main()
