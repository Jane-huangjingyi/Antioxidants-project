"""Reproduce the archived rank rule without writing to manuscript directories."""
from pathlib import Path
import csv, json, sys, math
from importlib import import_module
from collections import Counter,defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'00_project'))
import panel_paths
ROOT=panel_paths.ROOT
E=panel_paths.TAB_EVIDENCE
S=panel_paths.TAB_SELECTION
OUT=panel_paths.PATH['selection_tables']
RAW=panel_paths.PATH['class_cache']
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f,delimiter='\t' if p.suffix=='.tsv' else ','))
def write(p,rows):
    p.parent.mkdir(exist_ok=True,parents=True)
    with p.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def deletion_drivers(model,rows,base):
    """Repeat the parent routine to retain which omitted reports drive a change."""
    np=model.np
    out=defaultdict(list)
    for doi in sorted({r['doi'] for r in rows}):
        ids,x,_,beta=model.fit([r for r in rows if r['doi']!=doi],'CV')
        null=np.eye(x.shape[1])-np.linalg.pinv(x,rcond=1e-12)@x
        for i,r in base.items():
            ref=int(r['conditional_rank'])
            if i not in ids:
                out[i].append((1,len(base),doi,'lost'))
                continue
            j=ids.index(i)
            comparable=np.linalg.norm(null[:,:len(ids)]-null[:,j:j+1],axis=0)<1e-8
            delta=beta[:len(ids)][comparable]-beta[j]
            best=1+int((delta>1e-10).sum())
            worst=len(base)-int((delta< -1e-10).sum())
            out[i].append((best,worst,doi,'shift' if max(ref-best,worst-ref)>10 else 'pass'))
    return out

def replay():
    sys.path.insert(0,str(ROOT/'03_candidate_selection/code'))
    model=import_module('02_validate_and_rank')
    profiles={r['candidate_id']:r for r in read(E/'candidate_evidence_profiles.csv')}
    prior=[dict(evidence_id=r['evidence_id'],candidate_id=r['candidate_id'],doi=r['doi'],
                mean=r['mean_mol_te_per_mol'],reported_error=r['error_mol_te_per_mol'],
                error_type=r['error_type'], source_block=r['source_block'],locator=r['locator']) for r in read(S/'01_connected_model_input.csv')]
    def block(tag):
        return [dict(evidence_id=r['id'],candidate_id=r['candidate_id'],doi=r['doi'],
                     mean=r['mean_mol_te_per_mol'],reported_error=r['sd_mol_te_per_mol'],error_type=r['error_definition'],
                     source_block=r['doi']+'|TABLE_PURE_ORAC_FL',locator=r['locator'])
                for r in read(S/'02_harmonized_observations.csv') if r['usage']==tag]
    cond,protocol=block('CONDITIONAL'),block('PROTOCOL_SENSITIVITY')
    data=prior+cond
    assert (len(profiles),len(prior),len(data),len(set(x['doi'] for x in data)),len(protocol))==(193,119,125,14,5)
    ranked,diag,q=model.ranking(prior,cond,protocol,profiles)
    ref={r['candidate_id']:r for r in read(S/'03_rank_sensitivity.csv')}
    assert len(ref)==len(ranked)==51
    for r in ranked:
        for k in ['prior','plus_2021_conditionally','plus_both_sensitivity','only_add_2022_sensitivity',
                  'empirical_cv_q75_sensitivity','best_doi_deletion_both','worst_doi_deletion_both','missing_in_any_doi_deletion_both']:
            assert str(r[k])==ref[r['candidate_id']][k],(r,k,ref[r['candidate_id']][k])
    ids,_,_,beta=model.fit(data,'CV')
    val=dict(zip(ids,map(math.exp,beta)))
    display={r['candidate_id']:r for r in read(S/'08_stability_ranking_with_values.csv') if r['conditional_rank']}
    assert set(display)==set(ids)
    diff={i:round(val[i]-float(display[i]['model_orac_mol_te_per_mol']),7) for i in ids
          if abs(val[i]-float(display[i]['model_orac_mol_te_per_mol']))>.00000051}
    assert not diff, diff
    assert all(display[i]['conditional_rank']==ref[i]['plus_2021_conditionally'] for i in ids)
    assert sum(int(r['n_obs']) for r in display.values())==len(data)
    primary,b,w,m=model.metrics_and_deletion(data,'CV',include_best=True)
    baseline={r['candidate_id']:r for r in read(S/'04_figure1_candidate_ranks.csv') if r['conditional_rank']}
    assert set(baseline)==set(ids)
    alt=deletion_drivers(model,data,baseline)
    historic=deletion_drivers(model,data+protocol,baseline)
    sensitivity=[]
    for i in ids:
        r=baseline[i]
        rank=int(r['conditional_rank'])
        new=max(rank-b[i],w[i]-rank,rank-int(r['best_rank_across_fit_scenarios']),int(r['worst_rank_across_fit_scenarios'])-rank)
        assert rank==int(ref[i]['plus_2021_conditionally'])
        bounds=lambda z:(min(x[0] for x in z),max(x[1] for x in z))
        drivers=lambda z:', '.join(x[2]+' ('+x[3]+')' for x in z if x[3]!='pass')
        assert bounds(alt[i])==(b[i],w[i])
        assert bounds(historic[i])==(int(ref[i]['best_doi_deletion_both']),int(ref[i]['worst_doi_deletion_both']))
        fitlo=int(r['best_rank_across_fit_scenarios'])
        fithi=int(r['worst_rank_across_fit_scenarios'])
        historic_pass=r['validation_review_status'].startswith('RETAIN')
        alternative=i not in m and new<=10
        assert historic_pass==(not drivers(historic[i]) and max(rank-fitlo,fithi-rank)<=10)
        assert alternative==(not drivers(alt[i]) and max(rank-fitlo,fithi-rank)<=10)
        impact=('Both retain' if historic_pass else 'Both hold') if historic_pass==alternative else ('Only original' if historic_pass else 'Only alternative')
        sensitivity.append(dict(id=i,name=r['compound'],rank=rank,fit_mol_TE_per_mol=round(val[i],6),
           historic_rule=r['validation_review_status'],primary_deletion_lower=b[i],primary_deletion_upper=w[i],
           primary_deletion_missing=i in m,primary_deletion_plus_scenarios_pass=alternative,impact=impact,
           original_range=r['best_rank_across_fits_and_deletions']+' to '+r['worst_rank_across_fits_and_deletions'] if r['max_absolute_rank_shift'] else 'Lost',
           alt_range=f'{min(b[i],fitlo)} to {max(w[i],fithi)}' if i not in m else 'Lost',
           scenario_range=f'{fitlo} to {fithi}',omissions_15=drivers(historic[i]),omissions_14=drivers(alt[i])))
    audit={'primary':primary,'model_snapshots':diag,'q75':q,'rank_reproduction':len(ranked),
           'published_value_differences_over_rounding':diff,
           'retained':sum(r['historic_rule'].startswith('RETAIN') for r in sensitivity),
           'alternative_retained':sum(bool(r['primary_deletion_plus_scenarios_pass']) for r in sensitivity)}
    audit['by_deletion_rule']=dict(Counter(v['impact'] for v in sensitivity))
    assert audit['retained']==12 and audit['by_deletion_rule']=={'Both retain':10,'Only original':2,'Only alternative':2,'Both hold':37}
    return data,{i['id']:i for i in sensitivity},audit
if __name__=='__main__':
    print(json.dumps(replay()[2],indent=2))
