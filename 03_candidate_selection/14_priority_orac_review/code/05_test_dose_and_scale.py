"""Cross the dose blocks from one 2022 report with the two held protocol tests.

Every run has the original 51 compounds. No new intake row is released.
The contrast-only fit gives the H25 block its own unpenalized intercept.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
from importlib import import_module
import math
from pathlib import Path
from xml.etree import ElementTree as ET

study=import_module("02_compare_scenarios")
model, np, read, save = study.model, study.np, study.read, study.save
TAB, DETAIL, ROOT = study.OUT, study.AUDIT, study.review.ROOT
DOI = "10.3390/antiox11091784"
H25 = "10.1016/j.ejmech.2025.118068"
XML = ROOT/"02_identity_and_evidence/01_systematic_supplement/fulltext_xml/PMC9495677.xml"
DOSES = ("both", "2.5", "5")
MODES = ("omit", "ratio", "assume_molar")
SCENARIOS = ("prior","conditional","extended","protocol_only","empirical_cv")
OLD = {(False,"omit"):"REF",(True,"omit"):"A",(False,"assume_molar"):"B",(True,"assume_molar"):"AB"}


def verify_doses(base,xml):
    original=[r for r in read(ROOT/"03_candidate_selection/08_capacity_review_validation/Capacity_Row_Review.csv")
              if r["doi"]==DOI]
    assert len(original)==len({r["evidence_id"] for r in original})==20
    data={r["evidence_id"]:r for r in base if r["doi"]==DOI}
    assert set(data)=={r["evidence_id"] for r in original}
    if xml:
        assert {hashlib.sha256(xml.read_bytes()).hexdigest()}=={r["source_sha256"] for r in original}
        table=ET.parse(xml).find(".//table-wrap[@id='antioxidants-11-01784-t002']")
        content=[["".join(e.itertext()).strip() for e in row] for row in table.findall(".//tr")]
        assert content[0][-1]=="ORAC (µM TE)" and content[1][-2:]==["2.5 µM","5 µM"]
        raw={row[0].lower():row[-2:] for row in content[2:] if len(row)==6}
        assert len(raw)==10
    pairs=defaultdict(dict)
    for r in original:
        k=r["evidence_id"]
        row=data[k]
        d=k.split("-")[-1]
        assert d in DOSES[1:] and row["source_block"].endswith("_"+d+"_UM")
        assert r["error_definition"]==row["error_type"]=="PLUS_MINUS_STATISTIC_UNRESOLVED"
        assert r["raw_units"]=="micromolar TE" and model.cv(row) is None
        if xml:
            assert raw[r["compound"].lower()][DOSES.index(d)-1].split(" ± ")==[r["raw_mean"],r["raw_error"]]
        for a,b in (("mean","raw_mean"),("reported_error","raw_error")):
            assert math.isclose(float(row[a])*float(d),float(r[b]))
        cid=r["candidate_id"]
        assert cid==row["candidate_id"] and d not in pairs[cid]
        pairs[cid][d]=(r,row)
    assert len(pairs)==10
    result=[]
    for cid,bydose in pairs.items():
        a,b=bydose["2.5"],bydose["5"]
        result.append(dict(candidate_id=cid,compound=a[0]["compound"],doi=DOI,locator="Table 2, two ORAC columns",
            source_2_5=a[0]["evidence_id"],source_5=b[0]["evidence_id"],
            uM_TE_at_2_5=a[0]["raw_mean"],plus_minus_2_5=a[0]["raw_error"],
            uM_TE_at_5=b[0]["raw_mean"],plus_minus_5=b[0]["raw_error"],
            conditional_ratio_2_5=a[1]["mean"],conditional_ratio_5=b[1]["mean"],
            ratio_percent_change=round(100*(float(b[1]["mean"])/float(a[1]["mean"])-1),4),
            uncertainty="Unspecified +/- statistic. Three replicates. Independent n unresolved.",
            interpretation="Same report, different nominal doses. Matched concentration basis assumed."))
    save(TAB/"05_Dose_Readings.csv", result)


def estimate(rows,ratio,scale=.25,full=False,fixed_dose=None):
    ids, x, y, beta=model.fit(rows,"CV",scale)
    n=len(ids)
    if fixed_dose:
        # The ridge fit is linear in the log response for fixed weights and
        # design. Propagate the within-compound log difference through this
        # operator. No observations are imported, deleted or reclassified.
        assert not ratio and fixed_dose in DOSES[1:]
        index=defaultdict(dict)
        for j,r in enumerate(rows):
            if r["doi"]==DOI:
                assert model.cv(r) is None
                index[r["candidate_id"]][r["evidence_id"].split("-")[-1]]=j
        if index:
            assert len(index)==10
            off="5" if fixed_dose=="2.5" else "2.5"
            delta=np.zeros(len(rows))
            for ix in index.values():
                delta[ix[off]]=y[ix[fixed_dose]]-y[ix[off]]
            w=np.sqrt(model.weights(rows,"CV",scale))
            beta=beta+model.fit_shrunk_paper_effects(w[:,None]*x,w*delta,n,10)
    if ratio:
        # In original units each row in the extra report would get 1/2.
        # Minimizing over its intercept leaves (residual1 - residual2)^2 / 4.
        assert len(ratio)==2 and {r["doi"] for r in ratio}=={H25}
        counts=Counter(r["doi"] for r in rows)
        assert H25 not in counts
        total=sum(model.dispersion_multiplier(model.cv(r),scale)/counts[r["doi"]] for r in rows)
        w=np.sqrt(model.weights(rows,"CV",scale))
        a,b=ratio
        contrast=np.zeros(x.shape[1])
        contrast[ids.index(a["candidate_id"])]=1
        contrast[ids.index(b["candidate_id"])]=-1
        delta=math.log(float(a["mean"])/float(b["mean"]))
        k=math.sqrt(len(rows)/(4*total))
        beta=model.fit_shrunk_paper_effects(np.vstack((w[:,None]*x,k*contrast)),np.r_[w*y,k*delta],n,10)
        x=np.vstack((x,contrast))
    if full:
        assert n==51 and np.linalg.matrix_rank(x)==x.shape[1]
    return ids, x, beta[:n]


def intervals(rows,ratio,universe,fixed_dose=None):
    """Store all estimability-aware whole-report bounds, including H25 omission."""
    by_id=defaultdict(list)
    for doi in sorted({r["doi"] for r in rows+ratio}):
        train=[r for r in rows if r["doi"]!=doi]
        ids,x,b=estimate(train,[] if doi==H25 else ratio,fixed_dose=fixed_dose)
        null=np.eye(x.shape[1])-np.linalg.pinv(x,rcond=1e-12)@x
        for c in universe:
            if c not in ids:
                by_id[c].append((doi,None,None))
                continue
            j=ids.index(c)
            mask=np.linalg.norm(null[:,:len(ids)]-null[:,j:j+1],axis=0)<1e-8
            diffs=b[mask]-b[j]
            by_id[c].append((doi,1+int(sum(diffs>1e-10)),len(universe)-int(sum(diffs< -1e-10))))
    return by_id


def common_predictions(primary,ratio,targets):
    # Fix the original holdout set even for a single-dose training policy.
    # For the 2022 fold all training doses of that DOI are removed.
    folds=defaultdict(list)
    for r in targets:
        folds[r["doi"]].append(r)
    assert len(folds)==14 and H25 not in folds
    errors=[]; simple=[]; fold_errors=[]; other=[]; target_fold=[]
    for doi,observed in folds.items():
        train=[r for r in primary if r["doi"]!=doi]
        ids,x,b=estimate(train,ratio)
        null=np.eye(x.shape[1])-np.linalg.pinv(x,rcond=1e-12)@x
        err=[]
        for row in observed:
            cid=row["candidate_id"]
            j=ids.index(cid)
            assert np.linalg.norm(null[:,j])<1e-8
            y=math.log(float(row["mean"]))
            err.append(y-b[j])
            avg=np.mean([math.log(float(r["mean"])) for r in train if r["candidate_id"]==cid])
            simple.append(y-avg)
        errors.extend(err)
        fold_errors.append(study.rmse(err)**2)
        (target_fold if doi==DOI else other).extend(err)
    assert len(errors)==105 and len(target_fold)>0
    return dict(matched_n=len(errors),matched_log_rmse=study.rmse(errors),
                balanced_log_rmse=math.sqrt(np.mean(fold_errors)),
                simple_log_mean_rmse=study.rmse(simple),outside_dose_report_n=len(other),
                outside_dose_report_rmse=study.rmse(other),dose_holdout_rmse=study.rmse(target_fold))


def fixed_design(base,protocol,details,q):
    """Separate a dose contrast from dropping ten rows and one protocol effect."""
    reference={(r["dose_uM"],r["candidate_id"]):r for r in details if r["C21"]==r["H25"]=="omit"}
    out=[]
    for dose in DOSES[1:]:
        ranks=[]
        wide=base+protocol
        for i,rows in enumerate((base[:119],base,wide,base[:119]+protocol,wide)):
            ids,_,b=estimate(rows,[],q if i==4 else .25,full=True,fixed_dose=dose)
            ranks.append(model.positions(ids,b))
        om=intervals(wide,[],ranks[1],fixed_dose=dose)
        for c in sorted(ids,key=lambda c:int(reference["both",c]["first_rank"])):
            original,single=reference["both",c],reference[dose,c]
            point=ranks[1][c]
            missing=[d for d,lo,hi in om[c] if lo is None]
            lows=[lo for d,lo,hi in om[c] if lo is not None]
            highs=[hi for d,lo,hi in om[c] if hi is not None]
            vals=[r[c] for r in ranks]
            lo,hi,shift,status=study.bounds(point,vals,min(lows),max(highs),bool(missing))
            limiting=missing or [d for d,l,h in om[c] if max(point-l,h-point)==shift]
            out.append(dict(compound=original["compound"],candidate_id=c,selected_dose_uM=dose,
                first_rank=original["first_rank"],first_shift=original["max_shift"],
                fixed_design_rank=point,fixed_best=lo,fixed_worst=hi,fixed_shift=shift,fixed_status=status,
                fixed_limiting_or_lost_doi="|".join(limiting),single_block_rank=single["test_rank"],
                single_block_shift=single["max_shift"],single_block_status=single["status"],
                rank_delta_dose_at_fixed_design=point-int(original["first_rank"]),
                rank_delta_reduced_design=single["test_rank"]-point,
                interpretation="ALLOCATION_DIAGNOSTIC_ONLY"))
    save(TAB/"07_Fixed_Design_Diagnostic.csv",out)


def run(xml=None):
    base,protocol,blocks=study.sources()
    verify_doses(base,xml)
    q=float(np.quantile([model.cv(r) for r in base+protocol if model.cv(r) is not None],.75))
    assert math.isclose(q,.0599800558063)
    ref={r["candidate_id"]:r for r in read(TAB/"01_Rank_Comparison.csv")}
    oldtest={(r["test"],r["candidate_id"]):r for r in read(DETAIL/"01_Stability_Detail.csv")}
    oldrmse={r["test"]:float(r["matched_log_rmse"]) for r in read(TAB/"02_Scenario_Diagnostics.csv")}
    oldratio={(r["background"],r["candidate_id"]):int(r["B_ratio_only"]) for r in read(TAB/"04_Scale_Check.csv")}
    first={c for c in ref if ref[c]["first_status"]==study.KEEP}
    predictions=study.validation.predictions_on_prior_rows(base,base)
    targets=[r for r in base if r["evidence_id"] in predictions]
    summary=[]; details=[]; holdout={}; members={}
    for use_a in (False,True):
        for mode in MODES:
            ratio=blocks["B"] if mode=="ratio" else []
            add=(blocks["A"] if use_a else [])+(blocks["B"] if mode=="assume_molar" else [])
            old=OLD.get((use_a,mode))
            for dose in DOSES:
                def subset(rows):
                    return [r for r in rows if dose=="both" or r["doi"]!=DOI or r["source_block"].endswith("_"+dose+"_UM")]
                main=subset(base)+add
                early=subset(base[:119])+add
                wide=main+protocol
                assert len(main)==(125 if dose=="both" else 115)+len(add)
                ranks=[]; estimated={}
                for ix,rows in enumerate((early,main,wide,early+protocol,wide)):
                    ids,_,coef=estimate(rows,ratio,q if ix==4 else .25,full=True)
                    ranks.append(model.positions(ids,coef))
                    if ix==1:
                        estimated=dict(zip(ids,np.exp(coef)))
                om=intervals(wide,ratio,ref)
                sc=common_predictions(main,ratio,targets)
                assert abs(sc["dose_holdout_rmse"]-holdout.setdefault((use_a,mode),sc["dose_holdout_rmse"]))<1e-10
                if dose=="both" and old:
                    assert math.isclose(sc["matched_log_rmse"],oldrmse[old])
                tag=dict(C21="include" if use_a else "omit",H25=mode,dose_uM=dose)
                statuses=Counter()
                passed=set()
                for cid,r in ref.items():
                    point=ranks[1][cid]
                    seq=[s[cid] for s in ranks]
                    lost=[doi for doi,low,high in om[cid] if low is None]
                    lo=min(low for _,low,_ in om[cid] if low is not None)
                    hi=max(high for _,_,high in om[cid] if high is not None)
                    low,high,shift,status=study.bounds(point,seq,lo,hi,bool(lost))
                    statuses[status]+=1
                    if status==study.KEEP:
                        passed.add(cid)
                    if dose=="both":
                        if old:
                            prior=oldtest[old,cid]
                            assert status==prior["protocol_rule"] and point==int(prior["plus_2021_conditionally"])
                            if not lost:
                                assert (lo,hi)==(int(prior["protocol_deletion_low"]),int(prior["protocol_deletion_high"]))
                        else:
                            assert point==oldratio["A" if use_a else "REF",cid]
                    drivers=lost or [d for d,l,h in om[cid] if max(point-l,h-point)==shift]
                    binding=[] if lost else [s for s,v in zip(SCENARIOS,seq) if abs(point-v)==shift]
                    details.append(dict(**tag,candidate_id=cid,compound=r["compound"],first_rank=r["first_rank"],
                        test_rank=point,delta_from_first=point-int(r["first_rank"]),estimate=round(estimated[cid],8),
                        best=low,worst=high,max_shift=shift,status=status,
                        limiting_or_lost_doi="|".join(drivers),limiting_fit="|".join(binding),
                        **dict(zip(SCENARIOS,seq))))
                members[use_a,mode,dose]=passed
                def show(group):
                    return " | ".join(ref[c]["compound"] for c in ref if c in group)
                row=dict(**tag,level_rows=len(main),contrast_rows=int(bool(ratio)),
                    primary_dois=len({r["doi"] for r in main+ratio}),deletion_dois=len({r["doi"] for r in wide+ratio}),
                    retained=len(passed),shift_over_10=statuses[study.SHIFT],lost=statuses[study.LOST],
                    overlap_first=len(passed&first),entered=show(passed-first),exited=show(first-passed),
                    **sc,interpretation="SENSITIVITY_ONLY")
                summary.append(row)
                print(*tag.values(),row["retained"],round(sc["matched_log_rmse"],5),"+",row["entered"],"-",row["exited"])
    assert len(details)==918 and len(summary)==18
    for use_a in (False,True):
        for mode in MODES:
            print("Dose intersection",use_a,mode,len(set.intersection(*(members[use_a,mode,d] for d in DOSES))))
    print("Common across all tests:",show(set.intersection(*members.values())))
    save(TAB/"06_Dose_and_Scale_Summary.csv",summary)
    save(DETAIL/"04_Dose_and_Scale_Ranks.csv",details)
    fixed_design(base,protocol,details,q)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions.")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xml",type=Path,nargs="?",const=XML,help="Also verify the local PMC9495677 XML and Table 2")
    run(parser.parse_args().xml)
