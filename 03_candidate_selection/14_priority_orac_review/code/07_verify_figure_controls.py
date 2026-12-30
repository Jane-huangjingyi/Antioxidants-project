"""Audit the six figure/control holds separately from the 37 initial leads.

Compare the printed fragment labels in Ma et al. Fig 2 with the six sequences
in Table 3. This is an internal consistency check, not a spectrum search.
"""
from importlib import import_module
from pathlib import Path
import argparse
import hashlib
import math
import re
import unicodedata

from rdkit import Chem
from rdkit.Chem import rdMolDescriptors

review=import_module("01_verify_priority")
PDF, read, save = review.PDF, review.read, review.save
MA="10.1039/d2fo00729k"
PROTON=1.0072764665789  # 2022 CODATA, in u
WATER=rdMolDescriptors.CalcExactMolWt(Chem.MolFromSmiles("O"))
# DOI, first online date from page 1, locator, scope, method, assignment, follow-up.
STUDIES={
 "10.1016/j.fitote.2021.104915":(
    "2021-05-06","p4 sections 2.2.6 and 2.3, p9 section 3.5 and S3 references",
    "Cannabinoids, acidic and neutral forms",
    "FL/AAPH, 75 mM phosphate pH 7.0, 37 C, 60 min. Methanolic test solution. Five independent measurements, SD.",
    "SUPPLEMENT_REQUIRED","Main text gives ordinal comparisons. Obtain Fig S3 with data. A/B compare with Trolox, C/D with OL and E compares forms. Check food eligibility."),
 "10.1016/j.foodchem.2021.130605":(
    "2021-07-16","p4 section 2.6 and Fig 1, p5 Fig 2, p6 Table 2",
    "Eleven isolated citrus flavonoids including naringin (2) and rhoifolin (3)",
    "Huang method cited. Isolates use umol TE/umol. Collection results use umol TE/mg dry extract.",
    "ISOLATE_DATA_REQUIRED","Obtain the Fig 2 source values. Naringin and rhoifolin share the top letter group. Compound 2 matches naringin by name only. Table 2 reports knockout collections, not pure standards."),
 MA:(
    "2022-05-09","p1 abstract, p3 method and synthesis, p4 Table 3, p5 Fig 2, p6 Fig 3C, p7 text",
    "Synthetic sequences after identification in Halocynthia roretzi tissues",
    "Peptides >95% by LC-MS. FL/AAPH, 20 uL sample in 200 uL, 37 C for 15 min before initiation, 90 min monitoring, Trolox 0.10 to 40 uM.",
    "PEPTIDE_IDENTITY_HOLD","p7 gives two exact results, also on p1. Fig 3 SD n=3. Check independent n, concentration, solvent, pH, integration and signal mode. Fig 2 sequence labels conflict with ion labels. Obtain raw spectra, S2 and plate map. No GSH number transcribed."),
 "10.3390/foods13010029":(
    "2023-12-20","p1 online date, p2 reagents, p3 section 2.3.3, p5 Fig 1, p6 text",
    "Resveratrol, purity at least 99%, isomer unresolved",
    "AAPH, 37 C, 485/538 nm every 2 min until baseline. Net area ratio times Trolox/sample concentration.",
    "FORMULA_AXIS_CONFLICT","Fig 1 uses umol/L TE at five sample doses from 40 to 200 uM. The formula is concentration-normalized. Obtain numeric values and clarify the plotted scale and probe."),
 "10.1016/j.ijbiomac.2024.131304":(
    "2024-04-01","p2 ORAC method, p5 Fig 3B, p6 results",
    "Beta-lactoglobulin, mixture and conjugate",
    "FL/ABAP, preincubation 37 C for 20 min, 485/538 nm, 35 cycles every 3.5 min.",
    "MATRIX_ONLY","Fig 3B compares carrier materials. The 2541.39 umol TE/g value belongs to the conjugate condition. No isolated resveratrol comparator in this panel."),
 "10.1016/j.archoralbio.2025.106395":(
    "2025-09-15","p2 ORAC method and p4 Table 2",
    "Resveratrol gels with and without sodium fluoride",
    "FL/AAPH, 37 C, 485/528 nm every min for 90 min. Values per gram of gel.",
    "MATRIX_ONLY","All four rows contain gel. The fluoride-free gels still contain a matrix. Do not divide by label percentages to infer free material activity."),
}
# ion order is b1, b2, y1, y2. Only numbered b/y labels are transcribed.
# Each tuple stores the caption, the in-panel label and observed m/z values.
PANELS={
 "A":("VFL","FGF",(None,205.0971,166.0863,223.1077)),
 "B":("LFV","LGF",(114.0913,171.1128,166.0863,223.1077)),
 "C":("LGF","LFV",(None,261.1597,118.0863,265.1547)),
 "D":("FGF","VFL",(None,247.1441,132.1019,279.1703)),
 "E":("WLP","WLP",(114.0913,201.1234,205.0972,292.1292)),
 "F":("ISW","ISW",(187.0866,300.1706,116.0706,229.1547)),
}
TABLE3={"FGF":370.18,"LGF":336.19,"LFV":378.24,"VFL":378.24,"WLP":415.23,"ISW":405.21}
READINGS={"WLP":("Trp-Leu-Pro","2.72","0.47"),"ISW":("Ile-Ser-Trp","1.93","0.01")}


def mass(sequence):
    return rdMolDescriptors.CalcExactMolWt(Chem.MolFromSequence(sequence))


def theoretical(seq):
    return [mass(seq[:i])-WATER+PROTON for i in (1,2)]+[mass(seq[-i:])+PROTON for i in (1,2)]


def audit_ions():
    calc={s:theoretical(s) for s in TABLE3}
    out=[]
    for panel,(caption,printed,observed) in PANELS.items():
        def errors(s):
            return [abs(a-b) for a,b in zip(observed,calc[s]) if a is not None]
        candidates=sorted(calc,key=lambda s:max(errors(s)))
        best=candidates[0]
        assert max(errors(best))<.0001 and max(errors(candidates[1]))>1
        assert round(mass(printed)+PROTON,2)==TABLE3[printed]
        for i,v in enumerate(observed):
            if v is None:
                continue
            out.append(dict(doi=MA,locator=f"PDF p5 Fig 2{panel}",caption_sequence=caption,
                panel_sequence=printed,ion=["b1","b2","y1","y2"][i],printed_mz=v,
                predicted_mz_panel=round(calc[printed][i],6),closest_sequence_among_six=best,
                predicted_mz_closest=round(calc[best][i],6),absolute_difference_Da=round(abs(calc[best][i]-v),7),
                largest_difference_in_panel_Da=round(max(errors(best)),7),
                next_smallest_maximum_difference_Da=round(max(errors(candidates[1])),6),
                table3_MW_as_printed_for_panel_label=TABLE3[printed],
                neutral_mass_for_panel_label_Da=round(mass(printed),6),
                MH_plus_for_panel_label=round(mass(printed)+PROTON,6),
                finding="CAPTION_DISAGREES" if printed==best else "ION_LABELS_DISAGREE",
                interpretation="Unmodified free termini, singly charged ions. No spectrum reassignment or activity relabeling.",
                human_review_status="NOT_REVIEWED",change_applied="NO"))
    assert len(out)==21 and {r["locator"][-1]:r["closest_sequence_among_six"] for r in out}==dict(
        A="FGF",B="LGF",C="LFV",D="VFL",E="ISW",F="WLP")
    return out


def replay(folder,scope):
    import pymupdf
    for doi,r in scope.items():
        assert r["verified_key"]=="PMID"
        data=(folder/(r["pmid"]+".pdf")).read_bytes()
        assert hashlib.sha256(data).hexdigest()==r["pdf_sha256"]
        with pymupdf.open(stream=data,filetype="pdf") as doc:
            def plain(n):
                s=unicodedata.normalize("NFKC",doc[n-1].get_text()).lower()
                return re.sub(r"\s+","",s.replace("\xad",""))
            assert doi in plain(1) and "orac" in plain(int(r["anchor_pdf_page"]))
            if doi==MA:
                assert "fig.2" in plain(5) and "mean±sd(n=3)" in plain(6)
                assert "95%" in plain(3) and "gsh" in plain(7)
                for seq,val in TABLE3.items():
                    assert f"{seq.lower()}{val:.2f}" in plain(4)
                for seq,(_,value,error) in READINGS.items():
                    for page in (1,7):
                        assert seq.lower() in plain(page) and f"{value}±{error}" in plain(page)


def build(folder=None):
    scope={r["doi"]:r for r in read(PDF/"01_Local_PDF_Scope.csv") if r["extraction_priority"]=="FIGURE_OR_CONTROL_PENDING"}
    assert set(scope)==set(STUDIES) and len(scope)==6
    if folder:
        replay(folder,scope)
    for src in (PDF/"02_ORAC_Extraction_Leads.csv",prior_table(),review.TAB_SELECTION/"01_connected_model_input.csv",
                review.TAB_SELECTION/"02_harmonized_observations.csv",review.TAB_EVIDENCE/"chemical_observation_index.csv"):
        assert not set(scope)&{r["doi"].lower() for r in read(src)}
    out=[]
    for doi,(stamp,loc,material,method,route,check) in STUDIES.items():
        r=scope[doi]
        for seq,(name,value,error) in (READINGS.items() if doi==MA else [("",(material,"",""))]):
            out.append(dict(source_id=f"ORAC-FIG-{len(out)+1:02d}",candidate_id="",doi=doi,
                first_public_date=stamp,assay="ORAC" if doi.endswith(("130605","13010029")) else "ORAC-FL",
                value=value,unit="uM TE/uM peptide" if seq else "",direction="Higher",
                error_definition="SD" if seq else "",independent_n="",protocol_block="MA22" if seq else "",
                locator="PDF p7 text, p6 Fig 3C" if seq else loc,source_locator=loc,material=name,
                identity_review="PENDING",food_review="PENDING",original_review="PENDING",protocol_review="PENDING",
                independence_review="PENDING",quality_review="PENDING",decision="PENDING",model_disposition="HOLD",
                model_mean_molar="",model_conversion_basis="",human_review_status="NOT_REVIEWED",
                final_eligibility="PENDING",change_applied="NO",reported_error=error,route=route,
                record_type="EXACT_READING" if seq else "SCOPE_ONLY",sequence_as_published=seq,
                relative_sd=round(float(error)/float(value),8) if seq else "",reported_n="3" if seq else "",
                calculated_free_formula=rdMolDescriptors.CalcMolFormula(Chem.MolFromSequence(seq)) if seq else "",
                material_context=material,method=method,open_question=check,
                pmid=r["pmid"],pdf_sha256=r["pdf_sha256"]))
    ions=audit_ions()
    save(PDF/"07_Figure_and_Control_Review.csv",out)
    save(PDF/"08_Peptide_Ion_Check.csv",ions)
    print("6 source checks | 2 new peptide leads in one report | 21 fragment labels | no releases")


def prior_table():
    return review.ROOT/"03_candidate_selection/08_capacity_review_validation/Capacity_Row_Review.csv"


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions.")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdfs",type=Path,help="Private folder of original articles")
    build(parser.parse_args().pdfs)
