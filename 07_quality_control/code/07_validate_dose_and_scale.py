"""Recompute the 18 dose/scale tests with explicit block effects and graph components."""
from collections import Counter, defaultdict
import csv
import itertools
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
from xml.etree import ElementTree as ET

import numpy as np
from PIL import Image

if not __debug__:
    raise RuntimeError("Enable assertions to validate results.")
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"00_project"))
from project_paths import TAB_EVIDENCE, TAB_SELECTION, MODEL, FIG_SELECTION

PDF=TAB_EVIDENCE/"audit/pdf_review"
TAB=TAB_SELECTION/"priority_orac_v1"
OUT=MODEL/"priority_orac_v1"
FIG=FIG_SELECTION/"priority_orac_v1/02_Dose_and_Scale"
DOI="10.3390/antiox11091784"
H25="10.1016/j.ejmech.2025.118068"
KEEP="RETAIN_STABLE_WITHIN_10"


def read(p):
    with p.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def peptides():
    queue=read(PDF/"07_Figure_and_Control_Review.csv")
    fig={r["doi"]:r for r in read(PDF/"01_Local_PDF_Scope.csv")
         if r["extraction_priority"]=="FIGURE_OR_CONTROL_PENDING"}
    assert len(queue)==7 and len(fig)==6 and set(fig)=={r["doi"] for r in queue}
    for r in queue:
        assert r["pdf_sha256"]==fig[r["doi"]]["pdf_sha256"]
        assert (r["decision"],r["model_disposition"],r["human_review_status"],r["change_applied"])==(
            "PENDING","HOLD","NOT_REVIEWED","NO")
        assert bool(r["value"])==(r["record_type"]=="EXACT_READING")
    hits=[r for r in queue if r["value"]]
    assert len(hits)==2 and {r["doi"] for r in hits}=={"10.1039/d2fo00729k"}
    assert [(r["sequence_as_published"],r["value"],r["reported_error"],r["calculated_free_formula"]) for r in hits]==[
        ("WLP","2.72","0.47","C22H30N4O4"),("ISW","1.93","0.01","C20H28N4O5")]
    assert all(r["error_definition"]=="SD" and r["reported_n"]=="3" and not r["independent_n"] for r in hits)
    # Independent residue formula calculation. Each tuple counts C, H, N, O
    # in the peptide-bound residue. No molecular toolkit used in this check.
    formulas=dict(W=(11,10,2,1),L=(6,11,1,1),I=(6,11,1,1),P=(5,7,1,1),
                  S=(3,5,1,2),G=(2,3,1,1),F=(9,9,1,1),V=(5,9,1,1))
    atom=(12,1.00782503223,14.00307400443,15.99491461957)
    residue={s:sum(a*b for a,b in zip(atom,counts)) for s,counts in formulas.items()}
    proton=1.0072764665789
    water=2*atom[1]+atom[3]
    def mz(seq,ion):
        n=int(ion[1])
        part=seq[:n] if ion[0]=="b" else seq[-n:]
        return sum(residue[s] for s in part)+proton+(water if ion[0]=="y" else 0)
    ions=read(PDF/"08_Peptide_Ion_Check.csv")
    assert len(ions)==len({(r["locator"],r["ion"]) for r in ions})==21
    labels=["FGF","LGF","LFV","VFL","WLP","ISW"]
    for code,caption,label,best in zip("ABCDEF",["VFL","LFV","LGF","FGF","WLP","ISW"],labels,labels[:4]+["ISW","WLP"]):
        obs=[r for r in ions if r["locator"].endswith("Fig 2"+code)]
        assert len(obs)>=3
        diffs={s:max(abs(mz(s,r["ion"])-float(r["printed_mz"])) for r in obs) for s in labels}
        assert min(diffs,key=diffs.get)==best and diffs[best]<.0001
        for r in obs:
            assert (r["caption_sequence"],r["panel_sequence"],r["closest_sequence_among_six"])==(caption,label,best)
            near(float(r["predicted_mz_closest"]),mz(best,r["ion"]),1e-6)
            near(float(r["predicted_mz_panel"]),mz(label,r["ion"]),1e-6)
            near(float(r["table3_MW_as_printed_for_panel_label"]),mz(label,"y3"),.0051)
    return hits


def evidence():
    a=read(PDF/"05_Priority_ORAC_Review.csv")
    b=read(PDF/"06_Remaining_ORAC_Review.csv")
    orig=read(PDF/"02_ORAC_Extraction_Leads.csv")
    source={(r["doi"],r["compound_as_scoped"]):r for r in orig}
    assert len(orig)==len(source)==len(a+b)==37
    assert len({r["doi"] for r in a+b})==len({r["pdf_sha256"] for r in a+b})==21
    assert len({r["source_id"] for r in a+b})==len({(r["doi"],r["material"]) for r in a+b})==37
    assert len({r["doi"] for r in b})==16 and sum(r["window"]=="2016_2019_EXTENSION" for r in b)==1
    assert Counter(r["error_definition"] for r in b)==dict(SD=11,SEM=3,UNRESOLVED=6,NO_NUMERICAL_ERROR=5)
    assert Counter(r["candidate_id"] for r in b if r["comparison_in_first_51"]=="YES")=={
        "AFF-0009":1,"AFF-0069":1,"AFF-0076":1}
    assert {r["protocol_block"] for r in b if r["free_control_after_formulation_exclusion"]=="YES"}=={"CUR20","CAF25","HT26"}
    for r in a+b:
        lead=source[r["doi"],r["material"]]
        assert (r["value"],r["unit"],r["reported_error"],r["error_definition"])==(
            lead["reported_value"],lead["reported_unit"],lead["reported_plus_minus"],lead["error_type"])
        assert r["locator"]==f"PDF p{lead['pdf_page']}, {lead['locator']}"
        assert r["decision"]==r["final_eligibility"]=="PENDING" and r["human_review_status"]=="NOT_REVIEWED"
        assert all(r[g+"_review"]=="PENDING" for g in ("identity","food","original","protocol","independence","quality"))
        assert (r["change_applied"],r["model_disposition"],r["model_mean_molar"],r["model_conversion_basis"])==("NO","HOLD","","")
    for r in b:
        if r["error_definition"]=="SD":
            near(float(r["relative_sd"]),float(r["reported_error"])/float(r["value"]),1e-8)
        else:
            assert not r["relative_sd"]
        mw={"CGA22":354.31,"QUE25":302.23}.get(r["protocol_block"])
        if mw:
            near(float(r["diagnostic_only_mol_te_per_mol"]),float(r["value"])*mw/1e6)
            near(float(r["diagnostic_only_scaled_plus_minus"]),float(r["reported_error"])*mw/1e6)
        else:
            assert not r["diagnostic_only_factor"] and not r["diagnostic_only_mol_te_per_mol"]
    intake=a+b+peptides()
    assert len({r["doi"] for r in intake})==22 and len({r["source_id"] for r in intake})==39
    assert all(r[g+"_review"]=="PENDING" for r in intake
               for g in ("identity","food","original","protocol","independence","quality"))
    # Exercise only the admission logic of the legacy intake, in a temporary location.
    with tempfile.TemporaryDirectory() as tmp:
        f=Path(tmp)/"intake.csv"
        dest=Path(tmp)/"check"
        with f.open("w",encoding="utf8",newline="") as fh:
            w=csv.DictWriter(fh,list(dict.fromkeys(k for r in intake for k in r)))
            w.writeheader()
            w.writerows(intake)
        subprocess.run([sys.executable,"-B","-X","utf8",str(ROOT/"03_candidate_selection/code/03_update_evidence.py"),
                        "--intake",str(f),"--out",str(dest)],check=True,capture_output=True)
        check=json.loads((dest/"Evidence_Change_Report.json").read_text())
        assert not check["released"] and not check["changed_rank_rows"]
        assert check["automatic_tier_changes"]==check["added_observations"]==check["added_model_rows"]==0
        assert len(check["holds"])==39 and {r["source_id"] for r in check["holds"]}=={r["source_id"] for r in intake}
    return a


def near(x,y,tolerance=1e-9):
    assert abs(x-y)<tolerance,(x,y)


def inputs(a):
    # (compound, report, protocol, log mean, CV if SD)
    def pack(r,block,v,e,t):
        cv=float(e)/float(v) if e and t in {"SD","SD_TRIPLICATE_EXPERIMENTS"} else None
        return r["candidate_id"],r["doi"],block,math.log(float(v)),cv
    old=read(TAB_SELECTION/"01_connected_model_input.csv")
    prior=[pack(r,r["source_block"],r["mean_mol_te_per_mol"],r["error_mol_te_per_mol"],r["error_type"]) for r in old]
    parts=defaultdict(list)
    for r in read(TAB_SELECTION/"02_harmonized_observations.csv"):
        if r["usage"] not in {"CONDITIONAL","PROTOCOL_SENSITIVITY"}:
            continue
        parts[r["usage"]].append(pack(r,r["doi"],r["mean_mol_te_per_mol"],r["sd_mol_te_per_mol"],r["error_definition"]))
    base=prior+parts["CONDITIONAL"]
    ext=parts["PROTOCOL_SENSITIVITY"]
    assert (len(prior),len(base),len(ext))==(119,125,5)
    pair=[pack(r,r["doi"],r["value"],r["reported_error"],r["error_definition"]) for r in a
          if r["protocol_block"] in ("C21","H25") and r["candidate_id"]]
    assert len(pair)==4 and sum(t[1]==H25 for t in pair)==2
    doses=read(TAB/"05_Dose_Readings.csv")
    assert len(doses)==10
    for r in doses:
        for suffix,d in (("2_5",2.5),("5",5)):
            c=next(t for t in old if t["evidence_id"]==r["source_"+suffix])
            assert c["candidate_id"]==r["candidate_id"] and c["doi"]==DOI and c["source_block"].endswith(f"_{d:g}_UM")
            near(float(c["mean_mol_te_per_mol"]),float(r["uM_TE_at_"+suffix])/d)
            near(float(c["error_mol_te_per_mol"]),float(r["plus_minus_"+suffix])/d)
    return prior,base,ext,pair


def solve(rows,ratio,cvscale=.25,tied=False):
    # Keep both H25 observations. Give them an explicit, unconstrained free
    # offset in ratio mode. No contrast formula from the analysis is reused.
    ids=sorted({r[0] for r in rows})
    blocks=sorted({r[2] for r in rows})
    free=H25 if ratio and H25 in blocks else None
    k=len(ids)+len(blocks)
    m=np.zeros((k+1,k+1))
    rhs=np.zeros(k+1)
    graph=defaultdict(set)
    count=Counter(t[1] for t in rows)
    weights=np.array([(max(.1,1/(1+(r[4]/cvscale)**2)) if r[4] is not None else 1)/count[r[1]] for r in rows])
    weights/=np.mean([w for r,w in zip(rows,weights) if r[1]!=free])
    if tied and DOI in count:
        # One observed column, original total weight. The coincident protocol
        # offsets collapse into one term with double penalty and centering mass.
        assert count[DOI]==10 and not ratio
        weights*=(len(rows)+10)/len(rows)
    for j,block in enumerate(blocks,len(ids)):
        if block!=free:
            factor=2 if tied and block.startswith(DOI+"|") else 1
            m[j,j]=10*factor
            m[j,k]=m[k,j]=factor
    for (c,_,block,v,_),w in zip(rows,weights):
        i=ids.index(c)
        j=len(ids)+blocks.index(block)
        m[i,i]+=w
        m[j,j]+=w
        m[i,j]+=w
        m[j,i]+=w
        rhs[i]+=w*v
        rhs[j]+=w*v
        graph[c].add(block)
        graph[block].add(c)
    fitted=dict(zip(ids,np.linalg.solve(m,rhs)))
    comp={}
    for first in ids:
        if first in comp:
            continue
        todo=[first]
        while todo:
            v=todo.pop()
            if v not in comp:
                comp[v]=first
                todo.extend(graph[v])
    bounds={}
    for c,v in fitted.items():
        peers=[b for j,b in fitted.items() if comp[j]==comp[c]]
        bounds[c]=(1+sum(b>v+1e-10 for b in peers),51-sum(b<v-1e-10 for b in peers))
    return fitted,bounds,len(set(comp.values()))


def check_fixed(prior,base,ext,q,groups):
    control=read(TAB/"07_Fixed_Design_Diagnostic.csv")
    assert len(control)==len({(r["selected_dose_uM"],r["candidate_id"]) for r in control})==102
    for d in ("2.5","5"):
        def sample(seq):
            return [t for t in seq if t[1]!=DOI or t[2].endswith("_"+d+"_UM")]
        wide=sample(base+ext)
        fits=[solve(sample(seq),False,q if i==4 else .25,tied=True)[1]
              for i,seq in enumerate((prior,base,base+ext,prior+ext,base+ext))]
        folds={doi:solve([t for t in wide if t[1]!=doi],False,tied=True)[1] for doi in {r[1] for r in wide}}
        for r in (t for t in control if t["selected_dose_uM"]==d):
            c=r["candidate_id"]
            original=groups["omit","omit","both"][c]
            single=groups["omit","omit",d][c]
            assert (r["first_rank"],r["first_shift"])==(original["test_rank"],original["max_shift"])
            assert (r["single_block_rank"],r["single_block_shift"])==(single["test_rank"],single["max_shift"])
            point=fits[1][c][0]
            assert point==int(r["fixed_design_rank"])
            missing={doi for doi,fold in folds.items() if c not in fold}
            if missing:
                assert not r["fixed_shift"] and r["fixed_status"]=="HOLD_RANK_UNAVAILABLE_AFTER_DOI_DELETION"
                continue
            bounds=[v for fit in fits+list(folds.values()) for v in fit[c]]
            low,high=min(bounds),max(bounds)
            shift=max(point-low,high-point)
            assert (low,high,shift)==tuple(int(r[k]) for k in ("fixed_best","fixed_worst","fixed_shift"))
            assert (r["fixed_status"]==KEEP)==(shift<=10)


def test():
    prior,base,ext,pair=inputs(evidence())
    summary=read(TAB/"06_Dose_and_Scale_Summary.csv")
    details=read(OUT/"04_Dose_and_Scale_Ranks.csv")
    archive=read(TAB_SELECTION/"08_stability_ranking_with_values.csv")
    ids={r["candidate_id"] for r in archive if r["conditional_rank"]}
    q=np.quantile([t[4] for t in base+ext if t[4] is not None],.75)
    keys=("C21","H25","dose_uM")
    key=lambda r:tuple(r[k] for k in keys)
    groups=defaultdict(dict)
    for r in details:
        groups[key(r)][r["candidate_id"]]=r
    grid=set(itertools.product(("include","omit"),("omit","ratio","assume_molar"),("both","2.5","5")))
    assert len(summary)==18 and len(details)==918 and set(groups)=={key(r) for r in summary}==grid
    frequency=Counter()
    matched=None
    labels=("prior","conditional","extended","protocol_only","empirical_cv")
    deleted=0
    for record in summary:
        a,b,dose=key(record)
        ratio=b=="ratio"
        group=groups[key(record)]
        assert set(group)==ids and len(ids)==51
        selected=[r for r in pair if (b!="omit" if r[1]==H25 else a=="include")]
        def subset(vals):
            return [r for r in vals if r[1]!=DOI or dose=="both" or r[2].endswith("_"+dose+"_UM")]+selected
        early,main=subset(prior),subset(base)
        wide=main+ext
        assert len(main)-2*int(ratio)==int(record["level_rows"])
        assert len({r[1] for r in main})==int(record["primary_dois"])
        for run,rows in zip(labels,(early,main,wide,early+ext,wide)):
            vals,bounds,n=solve(rows,ratio,q if run=="empirical_cv" else .25)
            assert n==1
            for c,r in group.items():
                assert bounds[c][0]==bounds[c][1]==int(r[run])
                if run=="conditional":
                    near(math.exp(vals[c]),float(r["estimate"]),1e-8)
                    assert r[run]==r["test_rank"]
        folds={doi:solve([t for t in wide if t[1]!=doi],ratio)[1] for doi in {r[1] for r in wide}}
        assert len(folds)==int(record["deletion_dois"])
        deleted+=len(folds)
        retained=lost=0
        for c,r in group.items():
            missing={doi for doi,x in folds.items() if c not in x}
            if missing:
                assert r["status"]=="HOLD_RANK_UNAVAILABLE_AFTER_DOI_DELETION"
                assert missing==set(r["limiting_or_lost_doi"].split("|"))
                assert not (r["max_shift"] or r["best"] or r["worst"])
                lost+=1
                continue
            vals=[int(r[n]) for n in labels]+[v for x in folds.values() for v in x[c]]
            low,high=min(vals),max(vals)
            rank=int(r["test_rank"])
            shift=max(high-rank,rank-low)
            assert (low,high,shift)==tuple(int(r[k]) for k in ("best","worst","max_shift"))
            drivers={d for d,m in folds.items() if max(abs(x-rank) for x in m[c])==shift}
            assert drivers==set(filter(None,r["limiting_or_lost_doi"].split("|")))
            assert r["status"]==(KEEP if shift<=10 else "HOLD_RANK_SHIFT_OVER_10")
            if shift<=10:
                frequency[c]+=1
                retained+=1
        assert [retained,lost,51-retained-lost]==[int(record[n]) for n in ("retained","lost","shift_over_10")]
        errors={}; simple=[]; by_doi=defaultdict(list)
        for omit in {t[1] for t in base}:
            train=[t for t in main if t[1]!=omit]
            fit,_,n=solve(train,ratio)
            for c,d,block,v,_ in base:
                if d!=omit or c not in fit or n!=1:
                    continue
                errors[c,block]=v-fit[c]
                by_doi[d].append(v-fit[c])
                simple.append(v-np.mean([r[3] for r in train if r[0]==c and not (ratio and r[1]==H25)]))
        assert len(errors)==int(record["matched_n"])==105 and len(by_doi)==14
        if matched is None:
            matched=set(errors)
        assert matched==set(errors)
        def error(e):
            return math.sqrt(sum(v*v for v in e)/len(e))
        near(error(list(errors.values())),float(record["matched_log_rmse"]))
        near(error(simple),float(record["simple_log_mean_rmse"]))
        near(error([error(e) for e in by_doi.values()]),float(record["balanced_log_rmse"]))
        near(error(by_doi[DOI]),float(record["dose_holdout_rmse"]))
        near(error([v for d,lst in by_doi.items() if d!=DOI for v in lst]),float(record["outside_dose_report_rmse"]))
    assert len(frequency)==16 and sum(v==18 for v in frequency.values())==10
    check_fixed(prior,base,ext,q,groups)
    assert [frequency[c] for c in ("AFF-0052","AFF-0071","AFF-0069","AFF-0070")]==[15,17,9,9]
    svg=ET.parse(FIG.with_suffix(".svg"))
    texts=[e.text for e in svg.findall(".//{*}text")]
    assert not svg.findall(".//{*}image") and texts.count("18/18")==10
    assert all(r["compound"] in texts for c,r in group.items() if frequency[c])
    with Image.open(FIG.with_suffix(".png")) as im:
        assert im.size==(3960,2976)
        im.verify()
    print("PASS | 37 + 2 held leads | 21 ion labels | 90 fits | 918 records |",deleted,"whole-report omissions | 1890 predictions | 102 design checks | PNG and SVG")


if __name__=="__main__":
    test()
