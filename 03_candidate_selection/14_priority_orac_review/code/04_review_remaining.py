"""Follow up the 25 remaining numerical leads without changing the discovery screen.

The study notes below are targeted readings of the original articles. Each row
inherits the exact lead and its error label. A comparison ID is a search key.
All six sign-off fields and both formal conversion fields stay untouched.
"""
import argparse
import csv
import hashlib
from importlib import import_module
from pathlib import Path
import re
import unicodedata
import zipfile
from collections import Counter
from datetime import date
from rdkit import Chem

prior = import_module("01_verify_priority")
read, save, PDF = prior.read, prior.save, prior.PDF
LOCAL = prior.ROOT / "download_raw/pdf_review_v1"
SUPP = "https://pmc-oa-opendata.s3.amazonaws.com/PMC12943838.1/pharmaceutics-18-00143-s001.zip"
ARCHIVE = "17c52e8932429cf92b0be1f52a9086724749bee2b93060bf387a5b39ba391c5c"
SUPP_HASH = "25bc09e46c987952428bcea3e24d9aa0beee65bfda1a43ddba96c3dff9460b82"
TRANS = "Oc1ccc(/C=C/c2cc(O)cc(O)c2)cc1"
# DOI, first printed online date, supporting pages, method check (page, phrase),
# route, assay, nominal dose, transformation, unresolved checks, overlap.
REPORTS = {
 "CWC19": (
    "10.1007/s10989-019-09926-z", "2019-08-29", "p1 dates, pp2-3 synthesis and method, p5 purity, p6 Fig 3",
    (3, "Zheng et al."), "EXTENSION_PEPTIDE", "ORAC",
    "Modified cited procedure. The paper does not establish the ORAC probe, pH, temperature or acquisition window here.",
    "The ABTS dilution series belongs to a different assay. ORAC dose unresolved.",
    "Direct micromole TE per micromole ratio in the text. Obtain the inherited method and changes.",
    "Online in 2019, journal issue in 2020. Route by online date to the extension window. Check sequence and oxidation state.",
    "One synthetic peptide comparison in four independent experiments. Other endpoints do not add ORAC replicates."),
 "CGA22": (
    "10.3390/plants11020144", "2022-01-06", "p10 Table 4 and reagents, pp12-13 section 3.5.3",
    (12, "8.8"), "DRY_MASS_CHECK", "ORAC-FL",
    "FL/AAPH, 75 mM phosphate pH 7.4, preincubation 37 C for 10 min, 485/520 nm for 40 min.",
    "8.8 uM positive control in buffer, 20 uL in 270 uL nominal total. Trolox solutions 12.5 to 75 uM.",
    "Net AUC regression per g dry matter. Check dry standard mass only. The compound dose is not a Trolox response.",
    "Confirm the standard mass basis, assay-level dilution and error type. Do not import DPPH dose, extract DMSO or bud dry mass.",
    "Only one single-compound ORAC standard of interest. Rutin is the historical search label. The other rows are extracts."),
 "CUR20": (
    "10.3390/molecules25132991", "2020-06-30", "p11 Fig 10 and materials, pp14-15 Eq 2",
    (15, "dilution factor"), "PAIRED_TIMEPOINTS", "ORAC-FL",
    "FL 12 nM, AAPH 100 mM, pH 7.0, 37 C, 540/570 nm as printed, 24 h monitoring.",
    "Ethanolic free compound and Trolox both reported at 12.5 uM. Final solvent fraction unresolved.",
    "Dilution factor times net area ratio. Trolox set to one. Confirm K and the integration window for each bar.",
    "Numerical errors unavailable. Three measurements per Methods. The bars track time and cannot supply independent variance.",
    "One time course. Compare free material at 0 and 24 h separately from blank and loaded lipid particles. Never average the two times."),
 "VAN20": (
    "10.1016/j.bmcl.2020.127505", "2020-08-19", "p3 antioxidant methods and Table 1 footnote b",
    (3, "slopes"), "SLOPE_BASIS_PENDING", "ORAC-FL",
    "Fluorescein, black 96-well plate. Huang method cited. Radical generator, buffer, temperature and timing require confirmation.",
    "10 mM DMSO stocks. At most 1% DMSO per well, with solvent control. Final ORAC series unresolved.",
    "Analyte and Trolox calibration slope comparison. Confirm concentration axes and fitted range before inferring a molar divisor.",
    "The DPPH IC50 and the FRAP result are separate readouts.",
    "One parent in a series of derivatives. Vanillic acid in the first round is chemically distinct."),
 "RSV20": (
    "10.3390/antiox9090787", "2020-08-25", "p6 section 2.4.1, p12 Table 3, p14 Table 4",
    (6, "95 min"), "MOLAR_OTHER_PROTOCOL", "ORAC-FL",
    "FL/AAPH, 75 mM phosphate pH 7.4, 40 C, every 55 s for 95 min at 480/520 nm.",
    "20 uL in 200 uL. Verify printed FL 1.17 mM and Trolox 0.2 to 2 nM. Sample dose unresolved.",
    "Direct molar unit in Table 3. Check integration and calibration before comparison.",
    "Triplicate. A separate assay describes SD. Do not transfer that definition to ORAC.",
    "Table 4 repeats the comparator at 8.08 +/- 1.2. Count once pending confirmation of separate runs. Keep RSV23 separate."),
 "HT20": (
    "10.3390/antiox9090851", "2020-09-10", "p3 sections 2.1-2.2, p5 Table 2",
    (3, "dilution factor"), "CONFLICTING_MASS_UNITS", "ORAC-FL",
    "Fluorescein area specified. Inherited hydrophilic assay. Radical generator, pH, temperature, dose and duration unresolved.",
    "Dilutions in triplicate. The burger fortification concentration is not the ORAC dose.",
    "Table 2 uses umol TE/g. Methods give uM TE/g extract and area times dilution factor divided by mass.",
    "Resolve the volume and Trolox calibration before conversion. Preserve 70,542 as printed.",
    "Do not pool the synthetic material, olive extract and rosemary. HT26 measures a separate preparation."),
 "LUT22": (
    "10.3390/ijms23062914", "2022-03-08", "p2 material, p3 section 2.4, p5 Table 1 footnote C, p7 text",
    (3, "ORAC"), "CONFLICTING_MASS_UNITS", "ORAC",
    "Cited method with modifications. Probe, buffer, temperature, generator, acquisition and integration unresolved.",
    "The cell doses and cell culture conditions do not specify the chemical assay.",
    "Table 1 gives uM TE/g but the discussion gives umol Trolox/g. A volume term separates these dimensions.",
    "Confirm the calculation sheet and volume. Preserve the table SEM. BHT is a different material.",
    "The screen concerns luteolin. The measured glycoside cannot extend the aglycone series."),
 "GLY22": (
    "10.3390/molecules27248695", "2022-12-08", "p6 isolation, p7 Fig 4D and text, pp17-18 section 3.4.1",
    (18, "120 min"), "UNLINKED_MASS_PAIR", "ORAC-FL",
    "FL/AAPH, 10 mM phosphate pH 7.4, 37 C for 30 min before initiation, 485/520 nm for up to 120 min.",
    "2 mg/mL ethanol stock, 10, 20 and 30 ug/mL solutions. 25 uL sample in 200 uL. Trolox 12.5 to 200 uM.",
    "Net AUC and Trolox regression per gram. Within-report mass comparison only. Recover the dose aggregation rule.",
    "Triplicates without numerical errors for the two summary values. Confirm assay batches and residual ethanol.",
    "Two different glycosides from one isolation study. Neither is a shared first-round compound."),
 "RSV23": (
    "10.1002/cmdc.202200629", "2023-01-09", "p2 Fig 1, p4 Table 1, p6 results, p13 formula, p15 dates",
    (13, "test sample concentration"), "RATIO_FORMULA_UNLINKED", "ORAC-FL",
    "FL/AAPH, PBS blank pH 7.4, preincubation 37 C for 15 min, 485/535 nm. Duration unresolved.",
    "20 uL of 10 uM sample in 200 uL implies 1 uM in well. Check the Trolox preparation and concentration basis.",
    "Net area ratio times Trolox concentration divided by test concentration. Supports a relative ratio if concentrations share units.",
    "Accepted manuscript online 9 January, version of record 24 January 2023. Control uncertainty and independent n unresolved.",
    "One parent comparator among analogues. No evidence of a shared protocol with RSV20 or RSV26."),
 "LPG23": (
    "10.3390/molecules28031219", "2023-01-26", "p3 Table 2, pp10-11 sections 3.1 and 3.3.2",
    (10, "80 min"), "SOLUTION_VOLUME_ONLY", "ORAC-FL",
    "FL/AAPH, 75 mM phosphate pH 7.4, 37 C for 10 min before initiation, 485/528 nm every min for 80 min.",
    "20 uL per 200 uL. Trolox 1 to 8 uM final. Free lycopene molarity and vehicle unresolved.",
    "Blank-normalized trapezoid net AUC regression. Reported per mL. No dose matched to that volume.",
    "Do not infer free assay concentration from the cell doses, formulation or a cited per-gram result.",
    "Separate free LPG from nanoLPG at 2924.68 +/- 234.80 per mL and from cited values."),
 "CAF25": (
    "10.3390/antiox14070829", "2025-07-05", "p3 reagents, p5 section 2.4.4, p9 Table 5 footnote c, p10 text",
    (5, "gram of powder"), "CONFLICTING_MASS_IDENTITY", "ORAC-FL",
    "FL/AAPH, preincubation 37 C for 30 min, 480/520 nm every 2 min for 120 min. pH unresolved.",
    "45 uL sample, 175 uL FL and 50 uL AAPH. Sample concentration and vehicle unresolved.",
    "Method says per g powder, table footnote per g MSN-CAF, discussion per g for free CAF. No conversion.",
    "Confirm the mass divisor for free CAF, calibration, trans form and uncertainty type. Do not silently repair the footnote.",
    "Separate the free row from conjugate 219.6 +/- 4.8. Table and narrative refer to the same experiment."),
 "QUE25": (
    "10.1016/j.jtemb.2025.127709", "2025-07-31", "p2 antioxidant methods, p6 Table 1 and section 3.2",
    (2, "90 min at 37"), "PARENT_MASS_CHECK", "ORAC-FL",
    "FL/AAPH, 37 C for 90 min, 485/528 nm. Buffer pH and net area subtraction unresolved.",
    "0.1 mg/mL in methanol. Check free-control preparation and in-well vehicle. All analyses described as triplicate.",
    "AUC against a Trolox curve, per gram. Check anhydrous parent assumption diagnostically.",
    "Confirm powder hydration, purity, weighing and dilution correction. Do not treat three readings as independent preparations.",
    "One free positive control. SK, SKQ, SKAu and SKAuQ do not add parent measurements."),
 "CAR25": (
    "10.1016/j.foodchem.2025.146338", "2025-09-10", "p2 section 2.1, p4 section 2.5.4, p7 Table 2",
    (4, "3.5 h"), "CONCENTRATION_PER_MASS", "ORAC-FL",
    "FL/AAPH, 75 mM phosphate pH 7.0, 37 C preincubation 30 min, 493/515 nm every 2 min, 3.5 h.",
    "Standards 0.8 to 25.6 ug/mL dissolved in 99% ethanol. Final ethanol and well volumes unresolved.",
    "Net AUC calibration. Both method and table use uM TE/g. Do not substitute umol TE/g.",
    "Three independent experiments in triplicate, SD. Obtain volume and mass normalization and individual isomer certificates.",
    "Eight CaroteNature standards share one report. Exclude extracts. Keep individual stereoisomers and technical wells separate."),
 "MEL25": (
    "10.3390/molecules30193930", "2025-09-30", "p5 Table 1 footnote b, p14 ORAC-FL methods",
    (14, "60 min"), "REFERENCE_SCALE_PENDING", "ORAC-FL",
    "FL/AAPH, preincubation 37 C for 15 min, 485/535 nm every min for 60 min.",
    "ORAC concentration and buffer unresolved. Do not import the enzyme screen doses.",
    "Trolox equivalents with no explicit amount divisor. Table footnote b specifies SEM and n=3.",
    "Methods specify at least three independent assays in triplicate. Check dose and calibration.",
    "Melatonin is a control here. Neither the historical curcumin search nor H21/H25 melatonin values add replications."),
 "HT26": (
    "10.1016/j.foodchem.2026.148414", "2026-02-13", "p2 materials, p4 Eqs 4-5, p9 Table 1 footnote a",
    (4, "6.25"), "CALIBRATION_RANGE_CHECK", "ORAC-FL",
    "FL/AAPH, PBS blank pH 7.4, 37 C, 495/535 nm every min through cycle 45.",
    "80 uL sample (10 uM) or Trolox (6.25 to 50 uM) plus 800 uL FL and 300 uL AAPH. Check reporting basis.",
    "Trolox regression on blank-subtracted normalized area. 62.95 uM exceeds the stated 50 uM upper standard on the nominal basis.",
    "Retrieve any dilution or extrapolation record and confirm equivalent sample and calibrant bases before division.",
    "Three independent observations, duplicate reads. Free compound, empty particles and loaded particles are different conditions."),
 "RSV26": (
    "10.3390/pharmaceutics18020143", "2026-01-23", "p8 ORAC, pp18-19 Fig 7, p24 S5 legend, p25 glossary, supplement p3 Fig S5",
    (8, "OxiSelect"), "CALIBRATION_PLOT_CONFLICT", "ORAC-FL",
    "OxiSelect FL/AAPH, 480/520 nm, 60 min. Buffer and read temperature unresolved.",
    "Free-RSV and RSV-NE at 1.25 uM in text. S5D and F include this concentration. S5E is drug-free emulsion in uL/mL.",
    "Fig 7B gives net AUC = 0.0453 x uM TE + 0.0196. Printed 58.34 implies 2.6624 while Fig 7C free point at 1.25 lies near 5.",
    "Reconcile calibration runs and dose labels. Fig 7 mean +/- SD n=2, S5 curves n=3. No numerical error for 58.34.",
    "S5A/B show two independent assays. Their overlap with Fig 7 is unresolved. Do not sum n or use 103.45 for the free drug."),
}

# The names are exact transcription keys. A new stereochemical comparison is
# allowed only for an explicit drawing in the parent compound's article.
MATERIALS = {
 "CWC19": {"Cys-Trp-Cys":"Synthetic CWC above 95% after identification in baijiu. No equivalent profile."},
 "CGA22": {"Chlorogenic acid":"5-O-caffeoylquinic acid, 99%, Acros. Neo-chlorogenic acid is separately named."},
 "CUR20": {f"Free curcumin ({h} h)":f"Free parent at {h} h. Printed MW 368.38. Fig 10 supplies the bar label." for h in (0,24)},
 "VAN20": {"Vanillin":"Parent reference. Exclude numbered derivatives. Grade unresolved."},
 "RSV20": {"Resveratrol":"Table 3 depicts trans-resveratrol. Material isomer composition and purity unresolved."},
 "HT20": {"Synthetic hydroxytyrosol":"99.2% HXT and 0.3% acetate. Not the 7% leaf preparation."},
 "LUT22": {"Luteolin 7-O-glucoside":"Lut7, at least 95% purity. Keep apart from luteolin."},
 "GLY22": {"Pectolinarin":"Compound 2, purity 97.39% in p6 text.", "Linarin":"Compound 1, purity 96.65% in p6 text."},
 "RSV23": {"Resveratrol":"Fig 1 depicts the trans parent. Confirm material identity and assay lot."},
 "LPG23": {"Lycopene (LPG)":"Crystallized red-guava lycopene. Isomer composition unresolved. No forced all-trans match."},
 "CAF25": {"Caffeic acid":"Free CAF reagent at least 98%. No assigned stereochemistry from the label."},
 "QUE25": {"Quercetin":"Free quercetin positive control. Hydration and lot purity unresolved."},
 "CAR25": {"Lutein":"Lutein named. Verify all isomer specifications.",
           "meso-Zeaxanthin":"Meso isomer. Do not map by the zeaxanthin family name.",
           "(3R,3R')-Astaxanthin":"3R,3'R. Distinct stereoisomer. No family-level assignment.",
           "(3R,3S')-Astaxanthin":"3R,3'S. Distinct stereoisomer. No family-level assignment.",
           "(3S,3S')-Astaxanthin":"3S,3'S. Distinct stereoisomer. Confirm register stereochemistry.",
           "Torularhodin":"Keep the acid distinct from torulene. No equivalent profile.",
           "Torulene":"Keep distinct from torularhodin. No equivalent profile.",
           "beta-Carotene":"Geometric isomer unspecified. Keep separate from all-trans and cis profiles."},
 "MEL25": {"Melatonin":"Comparator in Table 1. No registered parent profile."},
 "HT26": {"Free hydroxytyrosol":"Free HTyr from vegetation water and olive leaves. Check purity."},
 "RSV26": {"FD-RSV":"Glossary defines FD-RSV as free drug. S5D specifies Free-RSV. Isomer unresolved."},
}
REPEATS = {"CUR20":"Triplicate per p14. Independent preparations unresolved.",
           "QUE25":"All analyses in triplicate per p2. Independent preparations unresolved.",
           "MEL25":"Table 1 n=3. Methods report at least three independent assays in triplicate.",
           "HT26":"Three independent observations per Table 1. Duplicate measurements per p4.",
           "RSV26":"Fig 7 n=2, S5 n=3, two independent assays in S5A/B. Point-specific n unresolved."}
N = {"CWC19":"4","VAN20":"3","LUT22":"3","CAR25":"3","MEL25":"3","HT26":"3"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check_local(folder, scope, cache=LOCAL):
    import pymupdf
    def plain(page):
        text = unicodedata.normalize("NFKC",page.get_text()).lower()
        return re.sub(r"\s+", "", text.replace("\xad",""))
    for key,(doi,stamp,_,(page,phrase),*_) in REPORTS.items():
        item = scope[doi]
        fname = item["pmid"] if item["verified_key"]=="PMID" else doi.replace("/","")
        data = (folder / (fname+".pdf")).read_bytes()
        assert digest(data)==item["pdf_sha256"], doi
        with pymupdf.open(stream=data,filetype="pdf") as doc:
            assert doi in plain(doc[0]) and len(doc)==int(item["pdf_pages"]), doi
            assert phrase.lower().replace(" ","") in plain(doc[page-1]), (doi,page,phrase)
            day = date.fromisoformat(stamp)
            fragment = f"{day:%B}{day.day},{day.year}" if key=="RSV23" else f"{day.day}{day:%B}{day.year}"
            assert fragment.lower() in plain(doc[-1 if key=="RSV23" else 0]), doi
            if key=="RSV26":
                assert "free-drugresveratrol" in plain(doc[24])
            if key=="CGA22":
                assert "5-o-caffeoylquinicacid" in plain(doc[9]) and "drymatter" in plain(doc[12])
            if key=="CAF25":
                assert "msn-caf" in plain(doc[8]) and "2083.6" in plain(doc[9])
    z=cache / "PMC12943838.1_pharmaceutics-18-00143-s001.zip"
    assert digest(z.read_bytes())==ARCHIVE
    with zipfile.ZipFile(z) as f:
        pdf=f.read("pharmaceutics-4042018-supplementary.pdf")
    assert digest(pdf)==SUPP_HASH
    with pymupdf.open(stream=pdf,filetype="pdf") as doc:
        assert "free-rsv(d),df-ne(e),andrsv-ne(f)" in plain(doc[2])
    print("16 article hashes, method anchors, publisher dates and S5 archive/PDF checked")


def build(folder=None,cache=LOCAL):
    index = {r["doi"]:r for r in read(PDF/"01_Local_PDF_Scope.csv") if r["extraction_priority"]=="NUMERIC_WITH_HOLD"}
    assert len(index)==len(REPORTS)==16 and set(index)=={v[0] for v in REPORTS.values()}
    if folder:
        check_local(folder,index,cache)
    raw = {(r["doi"],r["compound_as_scoped"]):r for r in read(PDF/"02_ORAC_Extraction_Leads.csv") if r["doi"] in index}
    links = {(r["doi"],r["compound_as_scoped"]):r for r in read(PDF/"04_Lead_to_Profile_Review.csv")}
    prof = {r["candidate_id"]:r for r in read(prior.TAB_EVIDENCE/"candidate_evidence_profiles.csv")}
    first = {r["candidate_id"]:r for r in read(prior.TAB_SELECTION/"08_stability_ranking_with_values.csv") if r["conditional_rank"]}
    screen = prior.ID/"inputs/reference_collection/data/h_orac_stage25b/stage25b"
    history = [r for r in read(screen/"Stage25B_HORAC_Publication_Screening.csv") if r["DOI"].lower() in index]
    excluded = {(r["DOI"].lower(),r["candidate_id"]) for r in read(screen/"Stage25B_HORAC_Exclusion_Log.csv")
                if r["exclusion_reason"]=="MATRIX_FORMULATION_OR_NON_PURE_COMPOUND"}
    for evidence in (prior.TAB_EVIDENCE/"chemical_observation_index.csv",
                     prior.ROOT/"03_candidate_selection/08_capacity_review_validation/Capacity_Row_Review.csv",
                     prior.ROOT/"03_candidate_selection/01_activity_model/results/Analysis_Set_Decisions.csv",
                     prior.TAB_SELECTION/"01_connected_model_input.csv",prior.TAB_SELECTION/"02_harmonized_observations.csv",
                     PDF/"05_Priority_ORAC_Review.csv"):
        assert not {r["doi"].lower() for r in read(evidence)} & set(index), evidence
    assert len(prof)==193 and len(first)==51
    out=[]
    for key,(doi,stamp,loc,_,route,assay,protocol,dose,calc,quality,independence) in REPORTS.items():
        assert len(MATERIALS[key])==int(index[doi]["lead_rows"])
        past=[r for r in history if r["DOI"].lower()==doi]
        for label,identity in MATERIALS[key].items():
            lead=raw[doi,label]
            assert lead["model_use"]=="HOLD"
            link=links[doi,label]
            cid=link["comparison_id"]
            smiles=ik=""
            if key in {"RSV20","RSV23"}:
                assert not cid
                cid="AFF-0089"
                structure=Chem.MolFromSmiles(TRANS)
                ik=Chem.MolToInchiKey(structure)
                smiles=Chem.MolToSmiles(structure)
                assert ik==prof[cid]["inchi_key"] and ik!=prof["AFF-0090"]["inchi_key"]
            ref=prof.get(cid,{})
            result=first.get(cid,{})
            value,error=lead["reported_value"],lead["reported_plus_minus"]
            cv=round(float(error)/float(value),8) if error and lead["error_type"]=="SD" else ""
            scale=scaled=unc=position=""
            if key in {"CGA22","QUE25"}:
                assert lead["reported_unit"] in {"umol TE/g","umol Trolox eq/g"} and result
                scale=float(ref["molecular_weight_g_mol"])*1e-6
                scaled=round(float(value)*scale,8)
                unc=round(float(error)*scale,8)
                position=("BELOW" if scaled<float(result["observed_min"]) else
                          "ABOVE" if scaled>float(result["observed_max"]) else "WITHIN")
            old_screen="|".join(r["canonical_name"]+" / "+r["method_screen_status"] for r in past)
            out.append(dict(source_id=f"ORAC-P3-{len(out)+13:02d}",candidate_id=cid,doi=doi,
                first_public_date=stamp,assay=assay,value=value,unit=lead["reported_unit"],direction="Higher",
                error_definition=lead["error_type"],independent_n=N.get(key,""),protocol_block=key,
                locator=f"PDF p{lead['pdf_page']}, {lead['locator']}",source_locator=loc,material=label,
                identity_review="PENDING",food_review="PENDING",original_review="PENDING",protocol_review="PENDING",
                independence_review="PENDING",quality_review="PENDING",decision="PENDING",model_disposition="HOLD",
                model_mean_molar="",model_conversion_basis="",human_review_status="NOT_REVIEWED",
                final_eligibility="PENDING",change_applied="NO",route=route,reported_error=error,
                date_basis="Accepted manuscript online p15" if key=="RSV23" else "Publisher online or publication date p1",
                window="2016_2019_EXTENSION" if stamp<"2020-01-01" else "2020_2026_PRIMARY",
                pmid=index[doi]["pmid"],pdf_sha256=index[doi]["pdf_sha256"],
                comparison_profile=ref.get("compound_name",""),comparison_cid=ref.get("pubchem_cid",""),
                drawing_smiles=smiles,drawing_inchikey=ik,identity_note=identity,
                food_context=ref.get("food_occurrence_status","UNLINKED"),
                original_note="Source page and numeric label checked. See locator for assay and unit context.",
                protocol=protocol,dose_notes=dose,calculation=calc,replication=REPEATS.get(key,lead["replication"]),
                quality_note=quality,independence_note=independence,
                historical_screen=old_screen or "NO_DOI_MATCH_IN_STAGE25B_SCREEN",
                free_control_after_formulation_exclusion="YES" if (doi,cid) in excluded else "NO",
                comparison_in_first_51="YES" if result else "NO",comparison_in_panel_24=link["panel_24_comparison"],
                relative_sd=cv,diagnostic_only_factor=scale,diagnostic_only_mol_te_per_mol=scaled,
                diagnostic_only_scaled_plus_minus=unc,first_observed_min=result.get("observed_min",""),
                first_observed_max=result.get("observed_max",""),diagnostic_vs_observed_range=position,
                diagnostic_assumption="Parent mass per g, no purity adjustment. Keep original error type." if scale else "",
                supplement_url=SUPP if key=="RSV26" else "",supplement_pdf_sha256=SUPP_HASH if key=="RSV26" else ""))
    assert len(out)==len(raw)==25 and Counter(r["doi"] for r in out)==Counter(k[0] for k in raw)
    assert sum(r["free_control_after_formulation_exclusion"]=="YES" for r in out)==4
    assert sum(r["comparison_in_first_51"]=="YES" for r in out)==3
    for key in REPORTS:
        group={r["candidate_id"] for r in out if r["protocol_block"]==key and r["candidate_id"] in first}
        assert len(group)<2
    with (prior.ID/"inputs/templates/evidence_update_intake.csv").open(encoding="utf-8-sig") as f:
        assert list(out[0])[:24]==next(csv.reader(f))
    save(PDF/"06_Remaining_ORAC_Review.csv",out)
    print("25 held readings, 16 reports, 0 paired blocks in first 51, 0 releases",Counter(r["error_definition"] for r in out))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions.")
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pdfs",type=Path,help="Optional private folder of original articles")
    cli.add_argument("--cache",type=Path,default=LOCAL,help="Supplement archive directory")
    args=cli.parse_args()
    build(args.pdfs,args.cache)
