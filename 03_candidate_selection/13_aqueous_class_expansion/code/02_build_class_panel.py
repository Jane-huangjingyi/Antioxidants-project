"""Run from repo root with project Python. Never edit the underlying evidence or release a pair."""
from importlib import import_module
from itertools import combinations
from collections import Counter,defaultdict
from pathlib import Path
import csv, json, math, statistics as stats, sys, hashlib
m=import_module('01_replay')
panel_paths=m.panel_paths
E,S,OUT,ROOT,RAW=m.E,m.S,m.OUT,m.ROOT,m.RAW
read,write=m.read,m.write
def index(rows,key):
    a={r[key]:r for r in rows}
    assert len(rows)==len(a)
    return a
def num(t):return int(t) if t else None
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def paths():
    sys.path.insert(0,str(ROOT/'06_manuscript/code'))
    g=import_module('15_profile_redox_target_pathways')
    ref=g.DEFAULT_REF
    react_file=ROOT/'download_raw/12_target_update_2026-12-12/NCBI2Reactome_All_Levels.txt'
    files=json.loads((E/'audit/Redox_Target_Pathway_Reference_Manifest.json').read_text(encoding='utf8'))['files']
    wanted=['Homo_sapiens.gene_info.gz',g.GO_ONTOLOGY_FILE,'HUMAN-uniprot.gaf.gz','kegg_hsa_links.tsv','kegg_hsa_names.tsv',react_file.name]
    tax='9606'
    def subset(filename):
        return [r for r in read(E/filename) if r['tax_id']==tax and r['cohort']=='redox_dependency']
    query={r['entrez_gene_id'] for r in read(E/'Redox_Target_Gene_Evidence.csv') if r['tax_id']==tax and r['role']=='redox_dependency' and r['grade']=='F'}
    assert len(query)==8 and '4780' in query
    leads=[r for r in read(panel_paths.asset('mechanisms.tsv')) if r['role']=='Redox dependency lead']
    assert len(leads)==1 and leads[0]['target']=='NFE2L2' and 'Human' in leads[0]['model']
    check=subset('Redox_Target_Pathway_Pilot.csv')
    local=[react_file if n==react_file.name else ref/n for n in wanted]
    if not all(p.is_file() for p in local):
        # Reuse the frozen cohort when reference caches are absent. Never label this a fresh run.
        keep=[]
        for row in check:
            if int(row['hit_n'])>=2 and float(row['bh_fdr'])<=.05:
                keep.append({k:int(v) if k in ('hit_n','term_size') else float(v) if k in
                             ('expected_hits','fold_enrichment','p_value','bh_fdr') else v for k,v in row.items()})
        coverage=subset('Redox_Target_Pathway_Coverage.csv')
        assert len(keep)==14 and len(coverage)==5
        return coverage,keep,'Frozen reference output reused'
    for path in local:
        assert digest(path)==next(x['sha256'] for x in files if x['file']==path.name)
    sym,genes=g.read_gene_info(ref/wanted[0])
    ont=g.go_ontology(ref/wanted[1])
    go,_=g.go_memberships(ref/wanted[2],tax,sym,ont)
    k,names=g.kegg_memberships(ref,'hsa',genes)
    react,labels=defaultdict(set),{}
    with react_file.open(encoding='utf8') as f:
        for gene,term,_,label,code,species in csv.reader(f,delimiter='\t'):
            if species=='Homo sapiens' and gene in genes:
                react[term].add(gene)
                labels[term]=(label,'Reactome')
    assert genes['4780']=='NFE2L2'
    cov,found=[],[]
    for channel,groups,terms in [(c,go,ont[0]) for c in g.BRANCHES.values()]+[('KEGG',k,names),('Reactome',react,labels)]:
        counts,hits=g.analyze(tax,channel,query,groups,terms,genes)
        refhits={r['term_id']:r for r in check if r['source']==channel}
        assert len(refhits)==len(hits)
        for r in hits:
            assert math.isclose(float(r['bh_fdr']),float(refhits[r['term_id']]['bh_fdr']),abs_tol=1e-10)
            if r['hit_n']>=2 and r['bh_fdr']<=.05:
                found.append(dict(source=channel,**r))
        cov.append(counts)
    assert len(found)==14
    return cov,found,'Recomputed from verified reference files'

def build(publish=True):
    data,replay,diag=m.replay()
    profiles={p['pubchem_cid'] or p['candidate_id']:p for p in read(E/'candidate_evidence_profiles.csv')}
    ranks=index(read(S/'04_figure1_candidate_ranks.csv'),'candidate_id')
    inc=index(read(S/'05_compound_evidence_inclusion.csv'),'candidate_id')
    active=index(read(panel_paths.asset('design.tsv')),'cid')
    ids=index(read(panel_paths.asset('identity.tsv')),'CID')
    lookup=index(read(panel_paths.asset('sources.tsv')),'key')
    assert ids.keys()==active.keys() and len(ids)==len({x['InChIKey'] for x in ids.values()})==24
    assert len(profiles)==len(inc)==193
    # Verify why the historical display sheet has different values.
    car=index(read(ROOT/'03_candidate_selection/12_evidence_expansion/run_carthamus_2026-11-27/Model_Positions.csv'),'candidate_id')
    hist=index(read(S/'08_stability_ranking_with_values.csv'),'candidate_id')
    assert all(abs(math.exp(float(car[i]['next_location']))-float(hist[i]['model_orac_mol_te_per_mol']))<.00051 for i in replay)
    assert len(diag['published_value_differences_over_rounding'])==51
    mapping={c:(profiles[c]['candidate_id'] if c in profiles else {'439224':'EXT-CAR','112072':'EXT-ANS'}[c]) for c in active}
    rank_names={mapping[c]:ids[c]['Title'] for c in active}
    rank_names.update({'AFF-0071':'p-Coumaric acid','NEW-GSH':'Glutathione','AFF-0104':'L-Ascorbic acid'})
    cn={c:rank_names[i] for c,i in mapping.items()}
    sources=defaultdict(list)
    extras={'72276':['AE2','NUL'],'370':['NUL','RET'],'72':['AP2'],'124886':['AG2'],'439224':['ACAR2','PEP'],'112072':['AANS2','PEP'],'5317750':['GLC']}
    qual={c['cid']:c for c in read(panel_paths.asset('design.tsv'))}
    for c,r in qual.items():
        keys=[r[k] for k in ('food_key','water_key','aging_key') if r[k]!='NONE']+extras.get(c,[])
        if r['class']=='Soy isoflavones':keys+=['ISO']+(['ISO2'] if c!='5317750' else [])+(['ISO3'] if c in ('5281708','107971') else [])
        if r['class']=='Soy isoflavones' and c!='107971':keys.append('ISOL')
        if c in ('72','637542','1794427'):keys.append('VEG')
        if r['class'] in ('Hydroxycinnamates','Hydroxybenzoates'):keys.append('BERRY')
        for key in keys:sources[key].append(cn[c])
    model_obs=[]
    for r in data:
        i=r['candidate_id']
        if i not in rank_names:continue
        model_obs.append(dict(compound=rank_names[i],id=i,doi=r['doi'],mol_TE_mol=float(r['mean']),
               error=float(r['reported_error']) if r['reported_error'] else None,statistic=r['error_type'],locator=r['locator'],
               block=r['source_block'].split('|',1)[-1],observation=r['evidence_id']))
    age=index(read(panel_paths.asset('aging_search.tsv')),'CID')
    assert age.keys()==ids.keys()
    for c in age:
        assert int(age[c]['returned'])==len(set(filter(None,age[c]['pmids'].split(','))))
        assert int(age[c]['returned'])==min(30,int(age[c]['total_hits']))
    active_rows=[]
    for c,x in ids.items():
        i=mapping[c]
        if c in profiles:
            assert x['InChIKey']==profiles[c]['inchi_key'] and x['MolecularFormula']==profiles[c]['molecular_formula']
        rr=ranks.get(i,{})
        row=active[c]
        observations=[v for v in model_obs if v['id']==i]
        dois={v['doi'] for v in observations}
        assert len(observations)==int(inc.get(i,{}).get('conditional_model_observations',0)) and dois==set(filter(None,rr.get('conditional_orac_dois','').split(';')))
        rank=num(rr.get('conditional_rank'))
        shift=num(rr.get('max_absolute_rank_shift'))
        r=replay.get(i,{})
        level=('Stable' if shift is not None and shift<=10 else 'Shift >10' if shift is not None else 'Rank lost' if rank else 'Outside model')
        ag=lookup[row['aging_key']]['role'] if row['aging_key']!='NONE' else 'Open'
        if row['class']=='Short peptides':
            assert ag in ['Senescence','Function','Mixed'] and (observations or row['water_key']=='WPE')
        mass=float(x['MolecularWeight'])
        # Only water-specific evidence can waive the size preference.
        water=row['water_key']
        if mass>350 and water!='WCGA': route='Reserve'
        elif row['class']=='Reference':route='Reference'
        elif water in {'WPC','WCA','WFA','WCGA','WGA','WSY','WP','WCT'}:route='Water data'
        elif water=='WPE' or water=='WG':route='Peptide review'
        else:route='Check water'
        active_rows.append(dict(compound=cn[c],family=row['class'],route=route,model_status=level,rank=rank,shift=shift,
           fit=r.get('fit_mol_TE_per_mol'),reports=len(dois),obs=len(observations),aging=ag,mass=mass,
           next_check=row['check'],id=i,formula=x['MolecularFormula'],CID=c,form=row['form'],key=x['InChIKey'],XLogP=float(x['XLogP']),
           food=row['food'],food_key=row['food_key'],water_key=water,water_note=lookup[water]['finding'],aging_key=row['aging_key'],
           best=num(rr.get('best_rank_across_fits_and_deletions')) if shift is not None else None,
           worst=num(rr.get('worst_rank_across_fits_and_deletions')) if shift is not None else None,
           sd_dois=num(rr.get('typed_sd_doi_reports')),alternative_pass='Yes' if r and r['primary_deletion_plus_scenarios_pass'] else 'No' if r else 'Unranked',
           search_hits=int(age[c]['total_hits']),search_returned=int(age[c]['returned'])))
    assert {r['id'] for r in active_rows if r['model_status']=='Stable'}=={i for i in ranks if ranks[i]['validation_review_status'].startswith('RETAIN')}
    # Use a planning order, never adjust capacity estimates with a biological endpoint.
    group_order=list(dict.fromkeys(r['class'] for r in active.values()))
    def order(x):
        age_order={'Senescence':0,'Lifespan':0,'Function':1,'Marker':2,'Mixed':3}
        return (group_order.index(x['family']),x['route']=='Reserve',x['model_status']!='Stable',
          age_order.get(x['aging'],4),-x['reports'],x['shift'] if x['shift'] is not None else 99,x['rank'] or 999,x['compound'])
    active_rows.sort(key=order)
    within=Counter()
    for r in active_rows:
        within[r['family']]+=1
        r['class_order']=within[r['family']]
    assert list(within.values())==[3,3,3,4,4,3,3,1]
    if publish:
        write(OUT/'01_class_panel.csv',active_rows)
        write(panel_paths.PATH['model']/'deletion_sensitivity.csv',list(replay.values()))
    old_names={profiles[c]['compound_name']:cn[c] for c in cn if c in profiles}
    old_names.update({x:x for x in cn.values()})
    assert len({r['compound'] for r in active_rows})==24
    targets=[]
    for r in read(E/'Redox_Target_Evidence.csv'):
        targets.append(dict(compound=old_names[r['Compound']],target=r['Protein or pathway'],role='Legacy '+r['Grade'],
            model=r['Experiment or model'],finding=r['Direction'],reference=r['Primary DOI'],locator=r['Original source location'],limit=r['Endpoint and limit']))
    for r in read(panel_paths.asset('mechanisms.tsv')):
        targets.append(dict(compound=cn[r['cid']],**{k:v for k,v in r.items() if k!='cid'},locator={'10.3390/ijms19092751':'Results, HK-2 experiments','10.1155/2018/9765027':'Fig. 4k–l and Results'}.get(r['reference'],'Primary abstract'),
           limit='Screening lead. Verify the full experiment and chemical form before curation.'))
    assert set(x['compound'] for x in targets)==set(cn.values())
    pairs={}
    for r in read(E/'Pairwise_Mechanism_Evidence.csv'):
        key=tuple(sorted(old_names[r[k]] for k in ['compound_1','compound_2']))
        pairs[key]=r
    assert len(pairs)==55
    for extra in read(panel_paths.asset('pair_context.tsv')):
        key=tuple(sorted(cn[extra[k]] for k in ('cid_1','cid_2')))
        code=extra['key']
        assert code not in lookup and not pairs.get(key,{}).get('pair_dois')
        pairs[key]=dict(pair_dois=extra['reference'],observations=extra['locator']+'. '+extra['finding']+' '+extra['limit'])
        lookup[code]=dict(key=code,role='Pair',**{k:extra[k] for k in ('reference','locator','finding','limit')})
        sources[code]=list(key)
    mix=read(panel_paths.asset('mixtures.tsv'))
    details=[]
    for r in mix:
        a,b=cn[r['cid_1']],cn[r['cid_2']]
        theo=(float(r['mean_1'])+float(r['mean_2']))/2
        flag=abs(float(r['printed_reference'])-theo)>1
        v=float(r['printed_diff_pct'])
        details.append(dict(a=a,b=b,assay=r['assay'],dose=int(r['nominal_uM']),unit=r['unit'],observed=r['experimental'],
            printed=int(r['printed_reference']),check=theo,printed_pct=v,
            status='Hold arithmetic' if flag else 'Above reference' if v>5 else 'Below reference' if v< -5 else 'Within 5%',
            DOI=lookup['BPAIR']['reference'],locator='Table '+r['table']+' / '+r['printed_row'],single1=float(r['mean_1']),single2=float(r['mean_2'])))
    assert len(details)==24 and sum(x['status']=='Hold arithmetic' for x in details)==3
    sources['BPAIR']=sorted({x[k] for x in details for k in ('a','b')})
    grid=[]
    for a,b in combinations(active_rows,2):
        names=tuple(sorted([a['compound'],b['compound']]))
        orig=pairs.get(names,{})
        comp=[r for r in details if tuple(sorted([r['a'],r['b']]))==names]
        refs=set(filter(None,orig.get('pair_dois','').split(';')))|{r['DOI'] for r in comp}
        directions={r['status'] for r in comp if not r['status'].startswith('Hold')}
        flags=('Direction varies' if {'Above reference','Below reference'}<=directions else 'See mixture rows') if comp else ('Other context' if refs else 'Open')
        if set(names)=={cn['5281672'],cn['5280863']}:flags='Direction varies'
        grid.append(dict(a=a['compound'],b=b['compound'],coverage=flags,source_count=len(refs),held_rows=sum(x['status'].startswith('Hold') for x in comp),
            common_ORAC_papers=len(set(r['doi'] for r in model_obs if r['id']==a['id'])&set(r['doi'] for r in model_obs if r['id']==b['id'])),
            planned_assay='Untested',source_keys=', '.join(sorted(refs)),prior_observation=orig.get('observations',''),
            review='Reserve involved' if 'Reserve' in (a['route'],b['route']) else 'Open'))
    assert len(grid)==276 and set(sources)==set(lookup)
    assert len({(x['a'],x['b']) for x in grid})==276 and sum(r['source_count']>0 for r in grid)==16
    refs=[dict(key=k,compounds=', '.join(sources[k]),**{f:v for f,v in r.items() if f!='key'}) for k,r in lookup.items()]
    # Log all 193 profiles and keep the two non-index peptide IDs distinct.
    screen=[]
    for c,p in profiles.items():
        i=p['candidate_id']
        status='Design panel' if c in active else 'Named alternate' if i in {'AFF-0013','AFF-0032','AFF-0063','AFF-0065','AFF-0057'} else 'Outside targeted design'
        screen.append(dict(id=i,compound=p['compound_name'],scope=status,rank=num(inc[i]['conditional_rank']),condition=inc[i]['rank_stability_status'],CID=p['pubchem_cid']))
    cov,hits,mode=paths()
    qc=dict(analysis='Aqueous class extension v1',historical=diag,base_profiles=len(screen),from_index=len(set(active)&set(profiles)),
            class_size=dict(within),by_route=dict(Counter(x['route'] for x in active_rows)),by_model=dict(Counter(x['model_status'] for x in active_rows)),
            observations=len(model_obs),reports=len(set(r['doi'] for r in model_obs)),literature_keys=len(refs),
            aging_hits=sum(int(r['total_hits']) for r in age.values()),aging_returned=sum(int(r['returned']) for r in age.values()),
            aging_unique=len({s for r in age.values() for s in r['pmids'].split(',') if s}),targets=len(targets),human_pathway_replay=cov,
            pairs=len(grid),linked_pairs=sum(x['source_count']>0 for x in grid),held_mixture_rows=sum(x['held_rows'] for x in grid),released_pairs=0,
            files={str(p.relative_to(ROOT).as_posix()):panel_paths.panel_text_sha256(p) for p in [*(panel_paths.asset(name) for name in panel_paths.CLASS_INPUTS),*sorted(S.glob('0[123458]_*.csv')),E/'candidate_evidence_profiles.csv',E/'Redox_Target_Evidence.csv',E/'Pairwise_Mechanism_Evidence.csv',E/'Redox_Target_Gene_Evidence.csv',E/'Redox_Target_Pathway_Pilot.csv']})
    qc['pathway_mode']=mode
    for path in (E/'Redox_Target_Pathway_Coverage.csv', E/'audit/Redox_Target_Pathway_Reference_Manifest.json',
                 ROOT/'03_candidate_selection/12_evidence_expansion/run_carthamus_2026-11-27/Model_Positions.csv'):
        qc['files'][path.relative_to(ROOT).as_posix()]=panel_paths.panel_text_sha256(path)
    if publish:
        panel_paths.PATH['qc'].mkdir(parents=True,exist_ok=True)
        (panel_paths.PATH['qc']/'replay.json').write_text(json.dumps(qc,default=int,indent=2)+'\n',encoding='utf8')
        RAW.mkdir(exist_ok=True,parents=True)
    payload=dict(sensitivity=sorted(replay.values(),key=lambda x:(not x['impact'].startswith('Only'),x['rank'])),panel=active_rows,sources=refs,observations=model_obs,targets=targets,pairs=grid,mix=details,screen=screen,hits=hits,search=list(age.values()))
    if not publish:
        return json.loads(json.dumps(payload,default=int))
    (RAW/'book.json').write_text(json.dumps(payload,ensure_ascii=False,default=int),encoding='utf8')
    print({k:v for k,v in qc.items() if k not in ['historical','files','human_pathway_replay']})
if __name__=='__main__':build()
