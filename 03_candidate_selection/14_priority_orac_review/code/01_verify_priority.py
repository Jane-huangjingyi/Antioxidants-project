"""Join the 12 held PDF measurements to protocol, structure and review records.

The recorded page readings are an interpretation of the supplied sources.
The optional local check verifies file identity and method anchors, not eligibility.
"""
import argparse
import csv
import hashlib
from pathlib import Path
import re
import sys
from rdkit import Chem

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "00_project"))
from project_paths import TAB_EVIDENCE, TAB_SELECTION

PDF = TAB_EVIDENCE / "audit/pdf_review"
ID = ROOT / "02_identity_and_evidence"
PROTOCOLS = {
    "C21": ("10.1016/j.bioorg.2021.105458", "2021-10-29", "p4 Fig 1, p6 Table 2, p10 sections 2.8.2 and 2.9 Eq 9, p13",
            "FL/AAPH, 75 mM phosphate pH 7.4, 37 C preincubation 10 min, 485/528 nm every min for 30 min",
            "25 uL of 140-100 uM in MeOH as printed, 150 uL FL and 25 uL AAPH. Nominal 12.5% v/v by volume only.",
            "Net AUC / Trolox slope / sample molarity, R2 0.9924. Eq 9 and p13 specify a molar ratio despite the generic table footnote.",
            "Triplicate SEM. Experimental unit, CQA and reference purity, final concentrations, vehicle matching and read temperature unresolved.",
            "One paired source. No evidence here for an independent assay replicate or a shared water-only protocol."),
    "F22": ("10.3390/pharmaceutics14102141", "2022-10-09", "p7 Fig 6B and section 2.2.2, pp11-12 sections 3.1 and 3.3.2, p14 section 3.6",
            "FL/AAPH, phosphate, pH not reported for ORAC, 37 C, 10 min preincubation, 485/530 nm, 60 min",
            "1.5 mL FL 0.08 uM, 250 uL sample at 5 uM or comparator or blank, 250 uL AAPH 0.15 M. Check final concentrations.",
            "Trolox 6.25-50 uM. Molar TEAC reported. AUC and normalization algorithm unspecified.",
            "SEM, 3-6 experiments. Independent experiments mentioned globally, arm-specific n unresolved. No SD conversion.",
            "One source. Baicalein already recorded in CAPACITY-071. No second confirmed first-round anchor."),
    "M22": ("10.1016/j.enzmictec.2022.110111", "2022-08-05", "pp2-4 sections 2.1, 2.9.1 and 2.13, pp4-5 product, p8 Table 4",
            "FL/AAPH, 75 mM Na phosphate pH 7.4 for negative control, 37 C, 10 min preincubation, 485/538 nm every 3 min for 120 min",
            "90 uL FL at 25 nM, 100 uL AAPH at 25 mM. Sample volume, dose and final solvent unresolved.",
            "Blank-subtracted AUC, Trolox positive control. Molar TE ratio reported. Calibration equation not supplied.",
            "SD, at least three repeats. Preparation independence unresolved. Fisetin 5.37 is ABTS.",
            "The earlier single-anchor diagnostic, thesis and Table 4 cannot supply independent replication."),
    "H21": ("10.1021/acs.jmedchem.0c01940", "2021-03-26", "p4 Table 1 footnote c, p6 controls, p15 ORAC Assay, p17 contributions",
            "FL 70 nM and AAPH 12 mM final, PBS 75 mM pH 7.4, 37 C, 15 min preincubation, 485/510 nm every 2 min for 90 min",
            "2 and 4 uM, 200 uL final, Trolox 1-15 uM. ORAC vehicle not assigned from DPPH.",
            "1 + sum(Fi/F0, i=1..45), net AUC, Trolox calibration R2 >0.99. Trolox=1. Per-mole divisor and dose pooling unresolved.",
            "Table 1 footnote c specifies SD. Three independent assays in duplicate. No dose-specific ORAC estimates.",
            "Shared team and controls with H25. Cross-paper independence unknown. Never count the two concentrations as separate studies."),
    "H25": ("10.1016/j.ejmech.2025.118068", "2025-08-16", "p5 Table 1, p12 section 4.3, pp13-14 author roles, data and ref 19",
            "FL 70 nM and AAPH 12 mM final, 75 mM phosphate pH 7.4, 37 C, 15 min preincubation, 485/510 nm every 2 min for 90 min",
            "2 and 4 uM, 200 uL final, Trolox 1-15 uM. ORAC vehicle not assigned from DPPH.",
            "1 + sum(Fi/F0, i=1..45), net AUC, Trolox calibration R2 >0.99. Trolox=1. Per-mole divisor and dose pooling unresolved.",
            "Three independent experiments in duplicate. Error type undefined for Table 1 ORAC. Do not borrow SD or SEM from other assays.",
            "Shared team and controls with H21, cited as background. Independent control provenance unconfirmed. H21 excluded from every fit."),
}
# Compare exact printed digits. Do not infer measurement resolution from floats.
# Evidence code, material, mean, error, error type, comparison profile, identity note,
# food source pointer, single disposition.
CHECKS = [
    ("C21","Chlorogenic acid (1)","3.4","0.3","SEM","AFF-0076","Fig 1 parent 1, 5-CQA structure. Exclude amides.","COF","A_MOLAR_PROTOCOL_TEST"),
    ("C21","Quercetin","6.8","0.4","SEM","AFF-0009","Named reference. Hydrate and lot unreported.","USDA+WINE","A_MOLAR_PROTOCOL_TEST"),
    ("F22","Baicalein","5.41","0.33","SEM","AFF-0024","Aglycone. HORAC_EXP_0071 and CAPACITY-071 describe this result.","CLASS_ONLY","HISTORICAL_HOLD_REPEAT"),
    ("F22","Baicalin","5.90","0.23","SEM","","7-O-glucuronide. Keep separate from baicalein.","UNRESOLVED","NO_PROFILE"),
    ("F22","Ascorbic acid","0.65","0.01","SEM","AFF-0104","Control. L form and salt not established. Comparison ID is provisional.","FOODVC","FORM_AND_PROTOCOL_HOLD"),
    ("M22","Fisetin","12.17","0.07","SD","AFF-0013","TCI fisetin >96%. External_ORAC_Diagnostic.csv already uses this observation.","CLASS_ONLY","EXTERNAL_DIAGNOSTIC_REPEAT"),
    ("M22","FST-G1","9.16","0.18","SD","","Synthesized fisetin 4-prime-O-alpha-D-glucopyranoside. Product purity 99.6%.","SYNTHETIC_DERIVATIVE","DISTINCT_DERIVATIVE"),
    ("H21","Ferulic acid","3.1","0.3","SD","AFF-0070","Named reference only. Isomer and lot require confirmation.","HPLC+WINE","SHARED_CONTROL_HOLD"),
    ("H21","Melatonin","2.0","0.3","SD","","Control lot not explicitly tied to characterized compound 6.","UNRESOLVED","SHARED_CONTROL_HOLD"),
    ("H25","Ferulic acid","3.2","0.3","UNRESOLVED","AFF-0070","Table 1 depicts trans-ferulic acid. Batch isomer purity unknown.","HPLC+WINE","B_SCALE_ASSUMPTION_TEST"),
    ("H25","Caffeic acid","4.8","0.4","UNRESOLVED","AFF-0069","Table 1 depicts trans-caffeic acid. Batch isomer purity unknown.","HPLC+WINE","B_SCALE_ASSUMPTION_TEST"),
    ("H25","Melatonin","2.0","0.3","UNRESOLVED","","Control, identical displayed mean and error to H21. No replication claim.","UNRESOLVED","SHARED_CONTROL_HOLD"),
]
UNITS = {"C21":"uM Trolox/uM tested compound", "M22":"uM TE/uM", "F22":"umol TE/umol","H21":"TE","H25":"TE"}


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def save(path, rows):
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def drawings():
    """Independent manual transcription of the published drawings, not a bottle analysis."""
    # Cardullo Fig 1, parent 1. Ring traversed from the upper carbon via upper left.
    # Standardized drawing coordinates in page orientation, with y inverted for RDKit.
    parent = Chem.MolFromSmiles("C1(O)(C(=O)O)CC(OC(=O)/C=C/c2ccc(O)c(O)c2)C(O)C(O)C1")
    xy = [(313,76),(305,58),(335,55),(327,35),(355,62),(286,92),(286,123),(264,135),
          (233,121),(233,102),(207,136),(181,122),(153,138),(153,168),(126,184),(99,168),
          (78,180),(99,138),(79,126),(126,123),(313,138),(313,161),(339,123),(359,135),(339,92)]
    conf = Chem.Conformer(len(xy))
    conf.Set3D(False)
    for idx, (x,y) in enumerate(xy):
        conf.SetAtomPosition(idx,(x,-y,0))
    parent.AddConformer(conf)
    for i,j,style in [(0,1,"BEGINWEDGE"), (0,2,"BEGINDASH"), (6,7,"BEGINDASH"),
                      (20,21,"BEGINWEDGE"), (22,23,"BEGINWEDGE")]:
        parent.GetBondBetweenAtoms(i,j).SetBondDir(getattr(Chem.BondDir,style))
    Chem.AssignChiralTypesFromBondDirs(parent,replaceExistingTags=True)
    Chem.AssignStereochemistry(parent,cleanIt=True,force=True)
    return {("C21","AFF-0076"):parent,
            ("H25","AFF-0069"):Chem.MolFromSmiles("O=C(O)/C=C/c1ccc(O)c(O)c1"),
            ("H25","AFF-0070"):Chem.MolFromSmiles("O=C(O)/C=C/c1ccc(O)c(OC)c1")}


def build(local=None):
    pdfs = {r["doi"]:r for r in read(PDF / "01_Local_PDF_Scope.csv") if r["extraction_priority"]=="NUMERIC_PRIORITY"}
    original = {(r["doi"],r["compound_as_scoped"]):r for r in read(PDF / "02_ORAC_Extraction_Leads.csv") if r["doi"] in pdfs}
    profiles = {r["candidate_id"]:r for r in read(TAB_EVIDENCE / "candidate_evidence_profiles.csv")}
    names = {(r["doi"],r["compound_as_scoped"]):r["comparison_id"] for r in read(PDF/"04_Lead_to_Profile_Review.csv")}
    assert len(original)==len(CHECKS)==12 and {p[0] for p in PROTOCOLS.values()}==set(pdfs)
    assert len({(key, label) for key,label,*_ in CHECKS}) == 12
    if local:
        import pymupdf
        for key, (doi,*_) in PROTOCOLS.items():
            r=pdfs[doi]
            stem = r["pmid"] if r["verified_key"]=="PMID" else doi.replace("/","")
            path = local / (stem+".pdf")
            assert hashlib.sha256(path.read_bytes()).hexdigest() == r["pdf_sha256"], doi
            with pymupdf.open(path) as doc:
                assert doi in re.sub(r"\s+", "", doc[0].get_text().lower())
                page={"C21":10,"H21":15,"H25":12,"F22":12,"M22":3}[key]
                assert "ORAC" in doc[page-1].get_text()
    structures=drawings()
    rows=[]
    for n, (key,label,value,error,kind,cid,identity,food,route) in enumerate(CHECKS,1):
        doi,date,loc,conditions,dose,auc,quality,independence=PROTOCOLS[key]
        raw=original[doi,label]
        assert (raw["reported_value"],raw["reported_plus_minus"],raw["error_type"],raw["reported_unit"]) == (value,error,kind,UNITS[key])
        assert raw["model_use"]=="HOLD" and names[doi,label]==cid
        structure=structures.get((key,cid))
        inchi=Chem.MolToInchiKey(structure) if structure else ""
        profile=profiles.get(cid,{})
        if structure:
            assert inchi==profile["inchi_key"] and "?" not in dict(Chem.FindMolChiralCenters(structure,includeUnassigned=True)).values()
        rows.append(dict(source_id=f"ORAC-P3-{n:02d}", candidate_id=cid, doi=doi,
            first_public_date=date, assay="ORAC-FL",value=value,unit=UNITS[key], direction="Higher",
            error_definition=kind, independent_n="3" if key in {"H21","H25"} else "",
            protocol_block=key, locator="PDF p"+raw["pdf_page"]+", "+raw["locator"],
            source_locator=loc, material=label, identity_review="PENDING", food_review="PENDING",
            original_review="PENDING", protocol_review="PENDING", independence_review="PENDING",
            quality_review="PENDING", decision="PENDING", model_disposition="HOLD",
            model_mean_molar="", model_conversion_basis="", human_review_status="NOT_REVIEWED",
            final_eligibility="PENDING", change_applied="NO", route=route, reported_error=error,
            date_basis="Publisher online or publication date on PDF p1. Earlier versions unresolved.",
            pmid=pdfs[doi]["pmid"], pdf_sha256=pdfs[doi]["pdf_sha256"],
            comparison_profile=profile.get("compound_name",""), comparison_cid=profile.get("pubchem_cid",""),
            drawing_smiles=Chem.MolToSmiles(structure) if structure else "", drawing_inchikey=inchi,
            identity_note=identity,food_context=food,original_note="Direct numeric result, "+raw["check_mode"],
            protocol=conditions,dose_notes=dose,calculation=auc,replication=raw["replication"],
            quality_note=quality,independence_note=independence))
    with (ID/"inputs/templates/evidence_update_intake.csv").open(encoding="utf-8-sig") as f:
        assert list(rows[0])[:24]==next(csv.reader(f))
    save(PDF/"05_Priority_ORAC_Review.csv",rows)
    print("12 held measurements | 5 reports | 3 structures matched | 0 releases", "| local hashes checked" if local else "")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pdfs",type=Path,help="Private directory with the five article PDFs")
    build(p.parse_args().pdfs)
