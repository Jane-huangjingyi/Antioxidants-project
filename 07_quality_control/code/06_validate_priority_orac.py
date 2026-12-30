"""Independent cross-checks for the five priority papers and the isolated rank comparisons."""
from collections import defaultdict, Counter
from pathlib import Path
import csv
import math
import sys
from xml.etree import ElementTree as ET
import numpy as np
from PIL import Image

if not __debug__:
    raise RuntimeError("Enable Python assertions.")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "00_project"))
from project_paths import TAB_EVIDENCE, TAB_SELECTION, FIG_SELECTION, MODEL

PDF = TAB_EVIDENCE / "audit/pdf_review"
TABLE = TAB_SELECTION / "priority_orac_v1"
DETAIL = MODEL / "priority_orac_v1"
FIG = FIG_SELECTION / "priority_orac_v1/01_ORAC_Sensitivity"
KEEP = "RETAIN_STABLE_WITHIN_10"


def read(p):
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def check_evidence():
    ledger=read(PDF/"05_Priority_ORAC_Review.csv")
    raw={(r["doi"],r["compound_as_scoped"]):r for r in read(PDF/"02_ORAC_Extraction_Leads.csv")}
    assert len({r["source_id"] for r in ledger})==len(ledger)==12
    assert len({r["doi"] for r in ledger})==len({r["pdf_sha256"] for r in ledger})==5
    assert Counter(r["error_definition"] for r in ledger)=={"SD":4,"SEM":5,"UNRESOLVED":3}
    assert sum(bool(r["drawing_inchikey"]) for r in ledger)==3
    for r in ledger:
        src=raw[r["doi"],r["material"]]
        assert (r["value"],r["reported_error"],r["error_definition"],r["unit"])==(
            src["reported_value"],src["reported_plus_minus"],src["error_type"],src["reported_unit"])
        assert r["decision"]==r["final_eligibility"]=="PENDING" and not r["model_mean_molar"]
        assert (r["model_disposition"],r["human_review_status"],r["change_applied"])==("HOLD","NOT_REVIEWED","NO")
        assert all(r[g+"_review"]=="PENDING" for g in ("identity","food","original","protocol","independence","quality"))
    old=read(ROOT/"03_candidate_selection/01_activity_model/results/Analysis_Set_Decisions.csv")
    ext=read(TAB_SELECTION/"audit/External_ORAC_Diagnostic.csv")
    assert any(x["analysis_record_id"]=="CAPACITY-071" and x["candidate_id"]=="AFF-0024" and
               x["doi"]=="10.3390/pharmaceutics14102141" and x["allowed_analysis_role"]=="NO_MODEL_USE" for x in old)
    assert any(x["candidate_id"]=="AFF-0013" and x["doi"]=="10.1016/j.enzmictec.2022.110111"
               and x["observed_mol_te_per_mol"]=="12.17" for x in ext)
    return ledger


def independent_fit(obs):
    # Separate constrained normal equations with a free parameter per block.
    ids=sorted({t[0] for t in obs})
    blocks=sorted({t[2] for t in obs})
    n=len(ids)
    k=n+len(blocks)
    X=np.zeros((len(obs),k))
    y=[]; w=[]
    counts=Counter(t[1] for t in obs)
    for i,(cid,doi,b,mu,se,err) in enumerate(obs):
        X[i,ids.index(cid)]=X[i,n+blocks.index(b)]=1
        y.append(math.log(float(mu)))
        cv=float(se)/float(mu) if err in ("SD","SD_TRIPLICATE_EXPERIMENTS") and se else 0
        w.append(max(.10,1/(1+(cv/.25)**2))/counts[doi])
    wt=np.asarray(w)/np.mean(w)
    a=np.zeros((k+1,k+1))
    a[:k,:k]=X.T@(X*wt[:,None])+np.diag([0]*n+[10]*len(blocks))
    a[k,n:k]=1
    a[n:k,k]=1
    vals=np.linalg.solve(a,np.r_[X.T@(wt*y),0])[:n]
    return dict(zip(ids,np.exp(vals))),dict(zip(ids,[1+int((vals>v+1e-10).sum()) for v in vals]))


def check_models(ledger):
    base=[(x["candidate_id"],x["doi"],x["source_block"],x["mean_mol_te_per_mol"],x["error_mol_te_per_mol"],x["error_type"])
          for x in read(TAB_SELECTION/"01_connected_model_input.csv")]
    base+=[(x["candidate_id"],x["doi"],x["doi"],x["mean_mol_te_per_mol"],x["sd_mol_te_per_mol"],x["error_definition"])
           for x in read(TAB_SELECTION/"02_harmonized_observations.csv") if x["usage"]=="CONDITIONAL"]
    assert len(base)==125 and len({r[1] for r in base})==14 and len({r[0] for r in base})==51
    assert not ({r[1] for r in base}&{r["doi"] for r in ledger})
    ranked=read(TABLE/"01_Rank_Comparison.csv")
    assert len(ranked)==len({r["candidate_id"] for r in ranked})==51
    ref={r["candidate_id"]:r for r in read(TAB_SELECTION/"08_stability_ranking_with_values.csv") if r["conditional_rank"]}
    for r in ranked:
        old=ref[r["candidate_id"]]
        assert (old["conditional_rank"],old["status"],old["model_orac_mol_te_per_mol"])==(
            r["first_rank"],r["first_status"],r["first_estimate"])
    diag=read(TABLE/"02_Scenario_Diagnostics.csv")
    detail=read(DETAIL/"01_Stability_Detail.csv")
    omissions=read(DETAIL/"03_Protocol_Omissions.csv")
    pred=read(DETAIL/"02_Common_Holdouts.csv")
    assert (len(detail),len(omissions),len(pred))==(204,51*64,420)
    predkeys=set()
    retained=[]
    for d in diag:
        tag=d["test"]
        prefix="first" if tag=="REF" else tag
        keys=set() if tag=="REF" else set(tag)
        additions=[x for x in ledger if ("A" in keys and x["protocol_block"]=="C21") or
                   ("B" in keys and x["protocol_block"]=="H25" and x["candidate_id"])]
        assert len(additions)==2*len(keys)
        obs=base+[(r["candidate_id"],r["doi"],r["doi"],r["value"],r["reported_error"],r["error_definition"]) for r in additions]
        estimate,order=independent_fit(obs)
        assert len(obs)==int(d["conditional_rows"])==int(d["deletion_rows"])-5
        assert len({x[1] for x in obs})==int(d["conditional_dois"])==int(d["deletion_dois"])-1
        det={r["candidate_id"]:r for r in detail if r["test"]==tag}
        assert len(det)==51
        kept=set()
        for row in ranked:
            c=row["candidate_id"]
            assert order[c]==int(row[prefix+"_rank"])
            assert abs(estimate[c]-float(row[prefix+"_estimate"]))<.00000051
            if tag!="REF":
                assert int(row[prefix+"_delta"])==order[c]-int(row["first_rank"])
            z=det[c]
            scenario=[int(z[k]) for k in ("prior","plus_2021_conditionally","plus_both_sensitivity","only_add_2022_sensitivity","empirical_cv_q75_sensitivity")]
            deleted=[r for r in omissions if r["candidate_id"]==c and r["test"]==tag]
            assert len({r["omitted_doi"] for r in deleted})==int(d["deletion_dois"])
            if any(r["lost"]=="True" for r in deleted):
                status="HOLD_RANK_UNAVAILABLE_AFTER_DOI_DELETION"
                if tag!="REF": assert not row[prefix+"_max_shift"]
            else:
                low=min(scenario+[int(r["low"]) for r in deleted])
                high=max(scenario+[int(r["high"]) for r in deleted])
                shift=max(order[c]-low,high-order[c])
                status=KEEP if shift<=10 else "HOLD_RANK_SHIFT_OVER_10"
                if tag!="REF": assert [int(row[prefix+"_"+k]) for k in ("best","worst","max_shift")]==[low,high,shift]
            assert row[prefix+"_status"]==status==z["protocol_rule"]
            if status==KEEP: kept.add(c)
        retained.append(kept)
        assert len(kept)==int(d["protocol_retained"])
        rows=[r for r in pred if r["test"]==tag]
        original={(r["evidence_id"],r["omitted_doi"],r["observed_log"]) for r in rows}
        if not predkeys:predkeys=original
        assert len(original)==105 and original==predkeys
        sq=defaultdict(list)
        for r in rows:
            sq[r["omitted_doi"]].append((float(r["observed_log"])-float(r["predicted_log"]))**2)
        assert len(sq)==14
        assert abs(math.sqrt(np.mean(sum(sq.values(),[])))-float(d["matched_log_rmse"]))<1e-10
        assert abs(math.sqrt(np.mean([np.mean(v) for v in sq.values()]))-float(d["matched_doi_balanced_rmse"]))<1e-10
    assert [d["test"] for d in diag]==["REF","A","B","AB"]
    ref_set,a,b,ab=retained
    assert len(ref_set)==12 and a==ref_set and b==ref_set-{"AFF-0071"}|{"AFF-0070"} and ab==ref_set|{"AFF-0070"}
    scale=read(TABLE/"04_Scale_Check.csv")
    assert len(scale)==102
    ca=next(r for r in scale if r["background"]=="REF" and r["candidate_id"]=="AFF-0069")
    assert [int(ca[k]) for k in ("without_B","B_ratio_only","B_assumed_molar")]==[10,13,23]
    pairs=read(TABLE/"03_Paired_Contrasts.csv")
    assert len(pairs)==8 and all(abs(float(r["printed_ratio"])-float(r["numerator_value"])/float(r["denominator_value"]))<.00000051 for r in pairs)
    return diag


def check_figure(diag):
    tree=ET.parse(FIG.with_suffix(".svg")).getroot()
    labels=[r.text for r in tree.findall(".//{*}text")]
    assert not tree.findall(".//{*}image") and labels.count("/")==28
    assert all(f'{float(d["matched_log_rmse"]):.5f}' in labels for d in diag)
    assert all(v in labels for v in ("Caffeic acid","Ferulic acid","Ratio only","Molar assumption"))
    with Image.open(FIG.with_suffix(".png")) as pic:
        assert pic.size==(3540,2700)
        pic.verify()


if __name__=="__main__":
    check_figure(check_models(check_evidence()))
    print("PASS | 12 holds | 204 independently fitted estimates and ranks | 3264 deletion bounds | 420 paired predictions | PNG and SVG")
