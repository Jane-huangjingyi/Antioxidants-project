"""Isolated sensitivity analysis. Never modifies released observations or rank fields."""
from collections import defaultdict
from importlib import import_module
from pathlib import Path
import math
import sys

review = import_module("01_verify_priority")
sys.path.insert(0, str(review.ROOT/"03_candidate_selection/code"))
model = import_module("01_fit_orac_fl")
validation = import_module("02_validate_and_rank")
from project_paths import MODEL, TAB_SELECTION

read, save, np = review.read, review.save, model.np
OUT = TAB_SELECTION / "priority_orac_v1"
AUDIT = MODEL / "priority_orac_v1"
ROUTES = {"A":"A_MOLAR_PROTOCOL_TEST", "B":"B_SCALE_ASSUMPTION_TEST"}
KEEP = "RETAIN_STABLE_WITHIN_10"
LOST = "HOLD_RANK_UNAVAILABLE_AFTER_DOI_DELETION"
SHIFT = "HOLD_RANK_SHIFT_OVER_10"


def sources():
    reference = model.conditional_rows(TAB_SELECTION)
    protocol = [dict(evidence_id=r["id"], candidate_id=r["candidate_id"], doi=r["doi"],
                     mean=r["mean_mol_te_per_mol"], reported_error=r["sd_mol_te_per_mol"],
                     error_type=r["error_definition"], source_block=r["doi"]+"|TABLE_PURE_ORAC_FL")
                for r in read(TAB_SELECTION/"02_harmonized_observations.csv") if r["usage"]=="PROTOCOL_SENSITIVITY"]
    assert len(protocol)==5
    rows = read(review.PDF/"05_Priority_ORAC_Review.csv")
    assert len(rows)==12 and all(r["model_disposition"]=="HOLD" and not r["model_mean_molar"]
                                  and r["change_applied"]=="NO" and r["human_review_status"]=="NOT_REVIEWED" for r in rows)
    additions = {}
    for tag,route in ROUTES.items():
        source=[r for r in rows if r["route"]==route]
        expected = {"A":{"AFF-0009","AFF-0076"},"B":{"AFF-0069","AFF-0070"}}[tag]
        assert {r["candidate_id"] for r in source} == expected <= {r["candidate_id"] for r in reference}
        assert len(source)==2 and len({r["doi"] for r in source})==1
        assert all(r["protocol_block"]=={"A":"C21","B":"H25"}[tag] and r["unit"]==review.UNITS[r["protocol_block"]] for r in source)
        # For B only, read the printed TE number AS IF molar to stress the model.
        # No converted value goes back to the source ledger.
        additions[tag]=[dict(evidence_id=r["source_id"],candidate_id=r["candidate_id"],doi=r["doi"],
            source_block=r["doi"]+"|TEST_"+tag, mean=r["value"],reported_error=r["reported_error"],
            error_type=r["error_definition"]) for r in source]
        assert all(model.cv(x) is None for x in additions[tag])
    all_rows=reference+protocol+additions["A"]+additions["B"]
    assert len({r["evidence_id"] for r in all_rows})==134
    assert len({r["doi"] for r in all_rows})==17 and all(r["doi"]!=review.PROTOCOLS["H21"][0] for r in all_rows)
    return reference, protocol, additions


def fit(rows,scale=.25,mode="CV"):
    ids,x,_,beta=model.fit(rows,mode,scale)
    assert len(ids)==51 and np.linalg.matrix_rank(x)==x.shape[1], "Unconnected full scenario"
    return model.positions(ids,beta[:len(ids)]), {c:float(math.exp(b)) for c,b in zip(ids,beta)}


def bounds(ref,scenario_ranks,lo,hi,lost):
    low,high=min(*scenario_ranks,lo),max(*scenario_ranks,hi)
    if lost:
        return "","","",LOST
    shift=max(ref-low, high-ref)
    return low,high,shift,KEEP if shift<=10 else SHIFT


def rmse(values):
    return float(np.sqrt(np.mean(np.square(values))))


def scale_check(rows, pair, tag):
    """Fit a free study intercept for B by eliminating it algebraically.

    The two equally weighted errors reduce to one log contrast. This keeps
    the weights and offsets for the existing studies on their original scale.
    """
    ids,x,y,_=model.fit(rows,"CV")
    assert len(pair)==2 and pair[0]["doi"]==pair[1]["doi"]
    a,b=sorted(pair,key=lambda r:r["candidate_id"])
    assert (a["candidate_id"],b["candidate_id"])==("AFF-0069","AFF-0070")
    wt=model.weights(rows,"CV")
    unnormalized=sum(model.dispersion_multiplier(model.cv(r),.25) /
                     sum(t["doi"]==r["doi"] for t in rows) for r in rows)
    # Each row has half a DOI before normalization. Eliminating the free
    # intercept gives one fourth of a DOI for the squared log difference.
    k=math.sqrt(len(rows)/(4*unnormalized))
    diff=np.zeros(x.shape[1])
    diff[ids.index(a["candidate_id"])]=1
    diff[ids.index(b["candidate_id"])]=-1
    def solve(factor):
        value=math.log(factor*float(a["mean"]))-math.log(factor*float(b["mean"]))
        return model.fit_shrunk_paper_effects(np.vstack([np.sqrt(wt)[:,None]*x,k*diff]),
                    np.r_[np.sqrt(wt)*y,k*value],len(ids),10)
    coef=solve(1)
    assert all(np.allclose(coef,solve(mult),atol=1e-10,rtol=0) for mult in (.01,100))
    relative=model.positions(ids,coef[:len(ids)])
    without=fit(rows)[0]
    absolute=fit(rows+pair)[0]
    return [dict(background=tag,candidate_id=c,without_B=without[c],
                 B_ratio_only=relative[c],B_assumed_molar=absolute[c],
                 ratio_shift=relative[c]-without[c],assumed_molar_shift=absolute[c]-without[c],
                 interpretation="POINT_RANK_DIAGNOSTIC_ONLY") for c in ids]


def omission_drivers(rows, ranks, tag, expected):
    """Identify the report responsible for each conservative rank boundary."""
    records=[]
    for doi in sorted({r["doi"] for r in rows}):
        ids,x,_,beta=model.fit([r for r in rows if r["doi"]!=doi],"CV")
        null=np.eye(x.shape[1])-np.linalg.pinv(x,rcond=1e-12)@x
        for c in ranks:
            low=high=""
            if c in ids:
                j=ids.index(c)
                comparable=np.linalg.norm(null[:,:len(ids)]-null[:,j:j+1],axis=0)<1e-8
                delta=beta[:len(ids)][comparable]-beta[j]
                low=1+int(sum(delta>1e-10))
                high=len(ranks)-int(sum(delta< -1e-10))
            records.append(dict(test=tag,omitted_doi=doi,candidate_id=c,rank=ranks[c],
                                low=low,high=high,lost=c not in ids))
    lo,hi,lost=expected
    for c in ranks:
        rr=[r for r in records if r["candidate_id"]==c]
        assert (c in lost)==any(r["lost"] for r in rr)
        if c not in lost:
            assert (lo[c],hi[c])==(min(r["low"] for r in rr),max(r["high"] for r in rr))
    return records


def contrasts(baseline,blocks,base_fit):
    pairs = {"A":("AFF-0009","AFF-0076"),"B":("AFF-0069","AFF-0070")}
    out=[]
    for tag,(a,b) in pairs.items():
        grouped=defaultdict(dict)
        for r in baseline+blocks[tag]:
            grouped[r["source_block"]][r["candidate_id"]]=r
        for block,rr in grouped.items():
            if a in rr and b in rr:
                ratio=float(rr[a]["mean"])/float(rr[b]["mean"])
                out.append(dict(test=tag,origin="PDF_LEAD" if rr[a] in blocks[tag] else "FIRST_ROUND",
                    numerator=a,denominator=b,doi=rr[a]["doi"],source_block=block,
                    numerator_value=rr[a]["mean"],denominator_value=rr[b]["mean"],
                    printed_ratio=round(ratio,6),first_fitted_ratio=round(base_fit[a]/base_fit[b],6),
                    interpretation="Same block only. No independent error or synergy inference."))
    save(OUT/"03_Paired_Contrasts.csv",out)


def compare():
    base,protocol,blocks=sources()
    names={r["candidate_id"]:r for r in read(TAB_SELECTION/"04_figure1_candidate_ranks.csv") if r["conditional_rank"]}
    archive={r["candidate_id"]:r for r in read(TAB_SELECTION/"03_rank_sensitivity.csv")}
    labels=("prior","plus_2021_conditionally","plus_both_sensitivity","only_add_2022_sensitivity","empirical_cv_q75_sensitivity")
    q=float(np.quantile([model.cv(r) for r in base+protocol if model.cv(r) is not None],.75))
    assert abs(q-.0599800558063)<1e-10
    reference_rank,reference_fit=fit(base)
    assert reference_rank=={c:int(r["conditional_rank"]) for c,r in names.items()}
    contrasts(base,blocks,reference_fit)
    scale=scale_check(base,blocks["B"],"REF")+scale_check(base+blocks["A"],blocks["B"],"A")
    for row in scale:
        row["compound"]=names[row["candidate_id"]]["compound"]
    save(OUT/"04_Scale_Check.csv",scale)
    pred0=validation.predictions_on_prior_rows(base,base)
    assert len(pred0)==105
    output=[]; diagnostics=[]; detail=[]; folds=[]; drivers=[]
    for cid in sorted(names,key=reference_rank.get):
        output.append(dict(candidate_id=cid,compound=names[cid]["compound"],first_rank=reference_rank[cid],
                           first_estimate=round(reference_fit[cid],6),first_status=names[cid]["validation_review_status"]))
    for tag,add in (("REF",[]),("A",blocks["A"]),("B",blocks["B"]),("AB",blocks["A"]+blocks["B"])):
        primary=base+add
        wide=primary+protocol
        # Add the same report set to each of the original five fits, holding the
        # empirical scale fixed. The printed SEMs and untyped errors do not enter CV.
        scenario=[fit(base[:119]+add)[0],fit(primary)[0],fit(wide)[0],
                  fit(base[:119]+protocol+add)[0],fit(wide,q)[0]]
        rank,estimate=fit(primary)
        no_cv=fit(primary,mode="DOI")[0]
        score,altlo,althi,altlost=model.metrics_and_deletion(primary,"CV",include_best=True)
        _,lo,hi,lost=model.metrics_and_deletion(wide,"CV",include_best=True)
        drivers.extend(omission_drivers(wide,rank,tag,(lo,hi,lost)))
        predictions=validation.predictions_on_prior_rows(primary,base)
        assert set(pred0)<=set(predictions)
        errors=[]; simple=[]
        by_report=defaultdict(list)
        for r in base:
            key,cid=r["evidence_id"],r["candidate_id"]
            if key not in pred0:
                continue
            y=math.log(float(r["mean"]))
            comp=[math.log(float(t["mean"])) for t in primary if t["candidate_id"]==cid and t["doi"]!=r["doi"]]
            avg=float(np.mean(comp))
            errors.append(y-predictions[key])
            by_report[r["doi"]].append(y-predictions[key])
            simple.append(y-avg)
            folds.append(dict(test=tag,evidence_id=key,candidate_id=cid,omitted_doi=r["doi"],
                observed_log=y,predicted_log=predictions[key],simple_train_log_mean=avg))
        retained=set(); alt_kept=set()
        for out in output:
            c=out["candidate_id"]
            values=[s[c] for s in scenario]
            best,worst,shift,status=bounds(rank[c],values,lo[c],hi[c],c in lost)
            _,_,_,alt=bounds(rank[c],values,altlo[c],althi[c],c in altlost)
            if status==KEEP: retained.add(c)
            if alt==KEEP: alt_kept.add(c)
            if tag=="REF":
                assert values==[int(archive[c][k]) for k in labels]
                assert status==out["first_status"] and str(shift)==names[c]["max_absolute_rank_shift"]
                assert lo[c]==int(archive[c]["best_doi_deletion_both"]) and hi[c]==int(archive[c]["worst_doi_deletion_both"])
            else:
                for k,v in dict(rank=rank[c],delta=rank[c]-out["first_rank"],best=best,worst=worst,
                                max_shift=shift,status=status,estimate=round(estimate[c],6)).items():
                    out[tag+"_"+k]=v
            detail.append(dict(test=tag,candidate_id=c,compound=names[c]["compound"],**dict(zip(labels,values)),
                no_cv_rank=no_cv[c],protocol_deletion_low=lo[c],protocol_deletion_high=hi[c],
                protocol_deletion_lost=c in lost,protocol_rule=status,
                primary_deletion_low=altlo[c],primary_deletion_high=althi[c],
                primary_deletion_lost=c in altlost,primary_rule=alt,
                n_doi=len({r["doi"] for r in primary if r["candidate_id"]==c}),
                source_ids="|".join(r["evidence_id"] for r in add if r["candidate_id"]==c)))
        first={c for c in names if names[c]["validation_review_status"]==KEEP}
        mse={doi:rmse(errors_)**2 for doi,errors_ in by_report.items()}
        if tag=="REF":
            ref_mse=mse
        assert set(mse)==set(ref_mse)
        listing=lambda ids:" | ".join(names[c]["compound"] for c in sorted(ids,key=reference_rank.get))
        diagnostics.append(dict(test=tag,conditional_rows=len(primary),conditional_dois=len({r["doi"] for r in primary}),
            deletion_rows=len(wide),deletion_dois=len({r["doi"] for r in wide}),scored_all=score["scored"],
            all_log_rmse=score["rmse"],all_simple=score["matched_baseline"],matched_n=len(errors),
            matched_log_rmse=rmse(errors),matched_simple=rmse(simple),protocol_retained=len(retained),
            matched_folds=len(mse),matched_doi_balanced_rmse=math.sqrt(sum(mse.values())/len(mse)),
            folds_improved=sum(mse[d]<ref_mse[d]-1e-12 for d in mse),
            folds_worse=sum(mse[d]>ref_mse[d]+1e-12 for d in mse),
            retained_from_original=len(retained&first),entered=listing(retained-first),exited=listing(first-retained),
            primary_only_deletion_retained=len(alt_kept),maximum_point_shift=max(abs(rank[c]-reference_rank[c]) for c in rank),
            no_cv_max_shift=max(abs(rank[c]-no_cv[c]) for c in rank),cv_q75=q,
            interpretation="FIRST_ROUND" if not add else "ISOLATED_STRESS_TEST_NO_RELEASE"))
    save(OUT/"01_Rank_Comparison.csv",output)
    save(OUT/"02_Scenario_Diagnostics.csv",diagnostics)
    save(AUDIT/"01_Stability_Detail.csv",detail)
    save(AUDIT/"02_Common_Holdouts.csv",folds)
    save(AUDIT/"03_Protocol_Omissions.csv",drivers)
    for r in diagnostics:
        print(r["test"],r["matched_n"],round(r["matched_log_rmse"],6),r["protocol_retained"],r["entered"],r["exited"])


if __name__=="__main__":
    compare()
