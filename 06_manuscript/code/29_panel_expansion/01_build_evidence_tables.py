"""Replay the class panel in memory. Generate two stand-alone evidence views."""
from pathlib import Path
import csv,json,sys,importlib,itertools,hashlib
from collections import Counter,defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'00_project'))
import panel_paths
R=panel_paths.ROOT
E=panel_paths.TAB_EVIDENCE
C=panel_paths.PATH['cache']
C.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(panel_paths.PATH['selection']/'code'))
b=importlib.import_module('02_build_class_panel')
read,write=b.read,b.write
old=b.build(publish=False)
# Validate the replay before using the original selection table as the canonical panel.
serialized=[{k:'' if v is None else str(v) for k,v in r.items()} for r in old['panel']]
assert serialized==read(panel_paths.PANEL), 'Run the class panel build first or review a changed ranking.'
P=old['panel']
people={r['CID']:r for r in P}
names={r['compound'].lower():r['compound'] for r in P}
def norm(s):return names[s.lower()]
def name(c):return people[c]['compound']
def collect(rows,field):return '; '.join(dict.fromkeys(str(r[field]) for r in rows if r[field]))
def fields(row,keys):return {k:row[k] for k in keys.split()}
def by(rows,k):return {r[k]:r for r in rows}
extra=[r for r in P if r['model_status']!='Stable']
assert len(P)==24 and len(extra)==12
added={r['CID'] for r in extra}
studies=by(read(panel_paths.asset('studies.tsv')),'ref')
keys=by(read(panel_paths.asset('figure_keys.tsv')),'cid')
assert set(keys)==set(people)
tax={'9606':'Homo sapiens','10090':'Mus musculus','10116':'Rattus norvegicus','6239':'Caenorhabditis elegans','10029':'Cricetulus griseus','9823':'Sus scrofa','0':'Unassigned'}
body=read(E/'04_candidate_in_vivo_mechanism_evidence.csv')
inventory=read(E/'05_compound_pathway_inventory.csv')
pdefs=by(read(E/'06_pathway_overlap_counts.csv'),'pathway_code')
matrix=read(E/'07_pathway_framework_matrix.csv')
udefs=by(matrix[:20],'pathway_code')
pcodes={'V01':'P9 P11','V02':'P1','V04':'P1','V05':'P1 P3 R2','V06':'P10','V07':'R2','V08':'P1 R2','V09':'R2','V10':'R1 R2','V11':'R2','V13':'R1 R2','V14':'R1','V15':'R1 R2','V16':'R3','M07':'P11'}
for code,u in [('P9','U15'),('P10','U16'),('P11','U18')]:
    pdefs[code]=dict(pathway_code=code,pathway_name=udefs[u]['pathway_name'],pathway_class='SIGNALING')
def status(r):
    if r['scope']=='Abstract':return 'ABSTRACT_ONLY'
    if r['ref']=='M07':return 'FUNCTIONAL'
    if r['level'] in ('Animal','Human'):return 'BODY_READOUT'
    return 'CELL_ONLY'
def core(r):return status(r) in ['FUNCTIONAL','BODY_READOUT'] and r['ref']!='V09'
def flag(r):return 'SAMPLE_AND_SOD_COMPARISON_PENDING' if r['ref']=='V09' else ('ABSTRACT_ONLY' if r['scope']=='Abstract' else '')
def fmt(d,src):return {k:d[k] for k in src}
for ref,r in studies.items():
    if r['level'] not in ('Animal','Human') or ref=='M17':continue
    cid=r['cid'];fn=ref=='M07'
    d=dict(observation_id=ref,candidate_id=people[cid]['id'],compound=name(cid),reported_material=name(cid),model_level=r['level'].upper()+'_IN_VIVO',species_or_population=tax[r['tax']],tissue=r['material'],challenge_or_context=r['context'],dose_as_reported=r['exposure'],route='See exposure',duration='See exposure',comparison=r['vs'],molecular_node=r['node'],pathway_or_process=r['context'],evidence_relation_type='GENETIC_PERTURBATION' if fn or ref=='V06' else 'MEASURED_RESPONSE',target_confirmation_class='REPAIR_MEDIATOR' if fn else 'MOVEMENT_MEDIATOR_LEAD' if ref=='V06' else 'READOUT_ONLY',redox_endpoint=r['response'],observed_direction=r['response'],doi=r['doi'],pmid=r['pmid'],source_url='https://doi.org/'+r['doi'],source_locator=r['site'],source_review_scope=r['scope'],interpretation_boundary=r['boundary'],human_review_status='NOT_REVIEWED',change_applied='NO')
    body.append(fmt(d,body[0]))
    for code in pcodes.get(ref,'').split():
        inventory.append(fmt(dict(d,**fields(pdefs[code],'pathway_code pathway_name pathway_class'),evidence_grade=status(r),solid_included='YES' if core(r) else 'NO',integrity_flag=flag(r),assignment_note='Study-specific mapping. Lipid oxidation alone does not identify ferroptosis.'),inventory[0]))
for p in extra:
    for code,u in udefs.items():
        hits=[r for r in studies.values() if r['cid']==p['CID'] and code[1:] in r['paths'].split(',')]
        hits.sort(key=lambda r:(not core(r),['FUNCTIONAL','BODY_READOUT','CELL_ONLY','ABSTRACT_ONLY'].index(status(r))))
        g=status(hits[0]) if hits else ''
        matrix.append(dict(candidate_id=p['id'],compound=p['compound'],**fields(u,'pathway_code pathway_name pathway_class'),cell_state=g or 'NOT_REPORTED_IN_CHECKED_SET',evidence_grade=g,solid_included='YES' if any(map(core,hits)) else 'NO',integrity_flag=flag(hits[0]) if hits else '',n_observations=len(hits),observations=collect(hits,'ref'),dois=collect(hits,'doi'),source_locators='; '.join(x['ref']+' '+x['site'] for x in hits),mapping_basis='; '.join(x['ref']+' '+x['node'] for x in hits)))
targets=[]
for r in read(E/'Redox_Target_Evidence.csv'):
    targets.append(dict(compound=norm(r['Compound']),ref=r['Evidence ID'],node=r['Protein or pathway'],response=r['Direction'],doi=r['Primary DOI'],site=r['Original source location'],scope=r['Grade'],level=r['Evidence type'],material=r['Protein location'],context=r['Experiment or model'],exposure='',vs='',boundary=r['Endpoint and limit'],additional=r['Additional sources']))
for r in studies.values():
    targets.append(dict(compound=name(r['cid']),**fields(r,'ref node response doi site scope level material context exposure vs boundary'),additional='ME12-16 cross-reference' if r['ref']=='M17' else ''))
def study_grade(t):
    if t['ref'] not in studies:return t['scope']
    if t['scope']=='Abstract':return 'P'
    return {'V03':'N','V09':'P','M01':'F','M06':'C','M07':'F','M10':'N','M11':'D','M17':'F','M19':'P','M20':'F'}.get(t['ref'],'R')
for t in targets:t['grade']=study_grade(t)
T=by(targets,'ref')
assert len(T)==len(targets)
genes=read(E/'Gene_Regulation_Inventory.csv');proteins=read(E/'Protein_Target_Inventory.csv')
legacy=read(E/'Redox_Target_Gene_Evidence.csv')
roles=[]
for v in legacy+read(panel_paths.asset('protein_keys.csv')):
    ref=v['evidence_id'];t=T[ref];g=v['entrez_gene_id']
    roles.append(dict(compound=t['compound'],evidence_id=ref,symbol=v['symbol_or_label'],tax_id=v['tax_id'],gene_id=g,role=v['role'],scope=t['scope'],grade=t['grade'],doi=t['doi'],locator=t['site']))
    if ref in studies:
        d=dict(compound=t['compound'],target=v['symbol_or_label'],organism=tax[v['tax_id']],gene_id=g,reviewed_uniprot=v['reviewed_uniprot'],role=v['role'],grade=t['grade'],evidence_id=ref,doi=t['doi'],study_direction=t['response'],scope=t['boundary'],locator=t['site'])
        genes.append(d)
        if v['role'] not in {'rna_context','readout','reference_reaction','orthology_candidate'}:proteins.append(d)
def pathway_summary(rows,defs):
    out=[]
    for code,d in defs.items():
        hit=[r for r in rows if r['pathway_code']==code and r['evidence_grade']]
        allc=list(dict.fromkeys(norm(r['compound']) for r in hit))
        strict=list(dict.fromkeys(norm(r['compound']) for r in hit if r['solid_included']=='YES'))
        out.append(dict(**fields(d,'pathway_code pathway_name pathway_class'),n_compounds_all_recorded=len(allc),compounds_all_recorded='; '.join(allc),n_compounds_solid=len(strict),compounds_solid='; '.join(strict)))
    return out
def strict(c):return {r['pathway_code'] for r in matrix if norm(r['compound'])==c and r['solid_included']=='YES'}
def match(c,role):
    return {(r['tax_id'],r['gene_id']):r['symbol'] for r in roles if r['compound']==c and r['gene_id'] and r['role']==role and r['scope']!='Abstract'}
def intersection(a,b,role):
    x=match(a,role);y=match(b,role)
    return '; '.join(x[k]+' ('+k[0]+')' for k in sorted(x.keys()&y.keys()))
pairs=[]
for r in old['pairs']:
    a,b1=r['a'],r['b']
    x,y=strict(a),strict(b1)
    pairs.append(dict(a=a,b=b1,coverage=r['coverage'],source_count=r['source_count'],shared_U=len(x&y) if x and y else None,jaccard=round(len(x&y)/len(x|y),5) if x and y else None,shared_codes=', '.join(sorted(x&y,key=lambda s:int(s[1:]))),shared_dependency=intersection(a,b1,'redox_dependency'),shared_binding=intersection(a,b1,'direct_interaction'),shared_readout=intersection(a,b1,'readout'),**fields(r,'planned_assay source_keys prior_observation held_rows common_ORAC_papers')))
pair_refs=[dict(a=norm(r['first']),b=norm(r['second']),ref=r['code'],doi=r['doi'],locator=r['locator'],finding=r['observed'],scope=r['review_scope'],alert=r['alert']) for r in read(E/'audit/Pair_Experiment_Locators.csv')]
for r in read(panel_paths.asset('pair_context.tsv')):
    pair_refs.append(dict(a=name(r['cid_1']),b=name(r['cid_2']),ref=r['key'],doi=r['reference'],locator=r['locator'],finding=r['finding'],scope=r['limit'],alert=''))
for r in old['mix']:
    pair_refs.append(dict(a=r['a'],b=r['b'],ref='BPAIR',doi=r['DOI'],locator=r['locator'],finding=f"{r['assay']} at nominal {r['dose']} uM. {r['observed']} {r['unit']}.",scope='See Mixtures for reference arithmetic.',alert=r['status']))
peptides=read(panel_paths.asset('peptide_checks.tsv'))
for item in peptides:
    if item['role']=='Co-administration':
        pair_refs.append(dict(a='Carnosine',b='Anserine',ref=item['key'],doi=item['reference'],locator=item['locator'],finding=item['finding'],scope=item['limit'],alert='Co-administration only'))
for pair in pairs:
    if {pair['a'],pair['b']}=={'Carnosine','Anserine'}:
        assert pair['source_count']==0
        pair.update(coverage='Co-administration',source_count=2,source_keys=', '.join(x['reference'] for x in peptides if x['role']=='Co-administration'),prior_observation='Human exposure and functional studies only. See PEP1 and PEP2 for study-specific formulations. No antioxidant additivity test.')
assert {frozenset([r['a'],r['b']]) for r in pair_refs}=={frozenset([r['a'],r['b']]) for r in pairs if r['source_count']}
prior=by(read(E/'Target_Coverage_Audit.csv'),'cid')
recent=by(read(panel_paths.asset('discovery.csv')),'cid')
coverage=[];overview=[]
for p in P:
    cid=p['CID'];c=p['compound'];key=keys[cid];target=T[key['ref']]
    assert target['compound']==c and target['doi'].startswith('10.'),(key,target)
    sub=[r for r in targets if r['compound']==c]
    info=recent[cid] if cid in recent else prior[cid]
    coverage.append(dict(compound=c,cid=cid,route='Refresh' if cid in recent else 'Legacy',**fields(info,'pubmed_ids europepmc_hits merged chembl_activities pubchem_rows active bindingdb_hits'),claims=len(sub),primary_dois=len({r['doi'].lower() for r in sub if r['doi']}),gene_roles=sum(r['compound']==c for r in roles),strict_dependencies=len(match(c,'redox_dependency')),solid_U=len(strict(c)),pair_contexts=sum(c in [r['a'],r['b']] and r['source_count']>0 for r in pairs)))
    overview.append(dict(compound=c,cohort='Added' if cid in added else 'Original',family=p['family'],rank=p['rank'],model_status=p['model_status'],solid_U=len(strict(c)),**key,doi=target['doi'],site=target['site'],boundary=target['boundary']))
assert len(matrix)==480 and len(set((r['candidate_id'],r['pathway_code']) for r in matrix))==480
assert len(pairs)==276 and len(genes)==len(roles)==269
assert all(not r['change_applied']=='YES' for r in body)
assert all(r['planned_assay']=='Untested' for r in pairs)
def table(mode,k,rows):
    assert rows,k
    number=int(k[:2])
    # Panel 21 and material checks 23 have a single authoritative file.
    # Every other simple added-panel subset is recreated directly from the all-panel rows.
    materialize=number not in (21,23) and (mode=='all_24' or number in panel_paths.LOCAL_SUMMARIES)
    if materialize:
        write(panel_paths.audit_dir(mode)/(k+'.csv'),rows)
    if '--export-views' in sys.argv:
        write(C/'views'/mode/(k+'.csv'),rows)
def numeric(r,keys):
    return {k:(float(v) if v!='' else None) if k in keys.split() else v for k,v in r.items()}
terms=read(panel_paths.asset('term_hits.csv'))
books={}
omics=read(panel_paths.asset('context_coverage.csv'))
for cid,r in prior.items():
    for key,col in [('geo','geo_uids'),('array','arrayexpress'),('pride','pride')]:
        omics.append(dict(compound=name(cid),source=key,total='',retrieved=r[col],status='Legacy snapshot'))
leadset=[dict(compound=name(r['cid']),target=r['target'],model=r['model'],role=r['role'],finding=r['finding'],doi=r['reference'],ref_match='; '.join(t['ref'] for t in targets if t['compound']==name(r['cid']) and t['doi'].lower()==r['reference'].lower()) or 'Prior lead only') for r in read(panel_paths.asset('mechanisms.tsv'))]
holds=read(panel_paths.asset('title_flags.csv'))
assert not {r['identifier'].lower() for r in holds}&{t['doi'].lower() for t in targets}
assert len(omics)==72
for mode,subset in [('added_12',extra),('all_24',P)]:
    cs={p['compound'] for p in subset};ids={p['id'] for p in subset}
    def single(rows):return [r for r in rows if norm(r['compound']) in cs]
    def both(rows):return [r for r in rows if r['a'] in cs and r['b'] in cs]
    def select(rows):return [r for r in rows if mode=='all_24' or r['cohort'].startswith('Added')]
    def reports(f):
        raw=by(read(E/(f+'.csv')),'candidate_id')
        return [raw[p['id']] if p['id'] in raw else {k:{'candidate_id':p['id'],'compound':p['compound'],'status':'Outside original index'}.get(k,'') for k in next(iter(raw.values()))} for p in subset]
    obs=single(old['observations']);dois={x['doi'] for x in obs}
    historic=by(read(E/'03_quantitative_report_crosswalk.csv'),'doi')
    assert dois-set(historic)=={'10.3390/polym13193262'}
    bridge=[]
    for doi in sorted(dois):
        selected=[r for r in obs if r['doi']==doi]
        src=historic.get(doi,dict(doi=doi,known_quantitative_assays='ORAC-FL',ranked_rows_v1='',connected_model_rows_increment='',study_independence='VERIFY_SOURCE_EXPERIMENT',source_use='REPLAY_ONLY_K21_TABLE_4'))
        bridge.append(dict(**src,observations_in_panel=len(selected),compounds_in_panel=collect(selected,'compound'),observation_ids=collect(selected,'observation')))
    inv=single(inventory);m=single(matrix);cov=single(coverage)
    for r in cov:r['pair_contexts']=sum(r['compound'] in [q['a'],q['b']] and q['source_count']>0 for q in both(pairs))
    bodyset=single(body)
    status_rows=pathway_summary(m,udefs)
    rawsets={'01_candidate_report_coverage':reports('01_candidate_report_coverage'),'02_candidate_evidence_role_leads':reports('02_candidate_evidence_role_leads'),'03_quantitative_report_crosswalk':bridge,'04_candidate_in_vivo_mechanism_evidence':bodyset,'05_compound_pathway_inventory':inv,'06_pathway_overlap_counts':pathway_summary(inv,pdefs),'07_pathway_framework_matrix':m,'08_framework_counts':status_rows,'09_figure_key':single(overview),'10_protein_inventory':single(proteins),'11_gene_inventory':single(genes),'12_mechanism_evidence':single(targets),'13_pairwise_evidence':both(pairs),'14_target_coverage':cov,'15_gene_roles':single(roles)}
    pathways=[numeric(r,'input_n annotated_n background_n tested_terms supported') for r in select(read(panel_paths.asset('pathway_coverage.csv')))]
    hits=[numeric(r,'term_size hit_n expected_hits fold_enrichment p_value bh_fdr') for r in select(terms) if r['bh_fdr'] and float(r['bh_fdr'])<=.05 and int(r['hit_n'])>=2]
    rawsets.update({'16_pathway_coverage':pathways,'17_supported_terms':hits,'18_pair_sources':both(pair_refs),'19_mixtures':both(old['mix']),'20_model_observations':obs,'21_panel':subset,'22_context_coverage':single(omics),'23_material_and_pair_checks':peptides,'24_prior_leads':single(leadset)})
    for k,rows in rawsets.items():table(mode,k,rows)
    assert len(both(pairs))==len(subset)*(len(subset)-1)//2
    print(mode,'model',len(obs),len(dois),'targets',len(single(targets)),len({x['doi'] for x in single(targets)}),'in vivo',len(bodyset),'genes',len(single(roles)),'proteins',len(single(proteins)),'states',Counter(r['cell_state'] for r in m),'solid',sum(r['solid_included']=='YES' for r in m),'sources',sum(r['source_count']>0 for r in both(pairs)),len(both(pair_refs)),len(both(old['mix'])))
    visible=[r for r in old['sources'] if any(c in r['compounds'].split(', ') for c in cs)]
    guide=[
    ('Panel','Original ranks are positions among 51 modeled compounds. Blank means outside model. Only the original twelve passed the historical stability rule.'),
    ('Figure key','One example per compound. Match the reference to Mechanisms for a precise source and boundary. No ranking by the number of targets.'),
    ('In vivo','Animal and human observations include null, adverse and abstract-only findings. M17 references original ME12-16.'),
    ('Pathways','U1 to U20 are prespecified. Solid cells require eligible organism-level evidence. Abstract, cell and held entries are leads. Empty cells have no assigned evidence in this pass.'),
    ('Inventory','P and R codes are bottom-up mappings from organism studies. They are separate from the U framework. P9 to P11 extend the reporting vocabulary.'),
    ('Mechanisms','D structure, B biophysical, C cellular engagement, E enzyme, F functional, N negative or context-dependent, P pending, R readout, X outside redox. New grades are proposals.'),
    ('Gene roles','A molecular role can indicate a readout, protein assay, perturbation or unresolved lead. Gene identification does not establish transcriptional regulation.'),
    ('Pathway test','Separate species and cohorts. Terms require two hits and BH q at most 0.05. Measured nodes include discovery leads and are exploratory. Empty lists can be ineligible.'),
    ('Pairs','Both compounds are in this workbook. Shared codes use only solid cells. A blank overlap means at least one set is empty. Pair evidence describes specific assays.'),
    ('Mixtures','Nominal concentrations in micromolar. The arithmetic check uses the half-sum of reported singles. An absolute discrepancy above 1 unit triggers a hold.'),
    ('Search coverage','Counts from different search routes are leads and may overlap. Full queries, identifiers and raw pathway term hits are in the companion inputs.'),
    ('Omics leads','GEO UIDs, ArrayExpress and PRIDE are discovery leads. A blank count on timeout is unknown. Older data for the initial 11 stay in the original coverage audit.'),
    ('Model papers','Count observations in panel for this subset. Legacy columns describe earlier snapshots. K21 is present in the replay but missing from the historic crosswalk.'),
    ('Peptide checks','Find PEP1 and PEP2 in Pair sources. PEP3 under Sources highlights the 2-oxo impurity issue for both peptide standards.'),
    ('Earlier leads','Reference crosswalk for the class expansion. An unmatched DOI remains a lead. Never sum earlier leads and mechanism rows.'),
    ('Integrity holds','Title-based integrity alerts across the discovery pool remain separate from the mapped evidence. The title screen alone cannot clear a report.'),
    ('Review','All additions await human review. No pair, material, ranking change or experiment is released.')]
    book={'Read first':[dict(sheet=x,interpretation=y) for x,y in guide],
    'Panel':[fields(r,'compound family route model_status rank best worst shift fit reports obs sd_dois alternative_pass aging next_check id') for r in subset],
    'Figure key':single(overview),'Identity':[fields(r,'compound form formula mass food food_key water_note water_key aging_key CID key XLogP') for r in subset],
    'Sources':visible+peptides,'ORAC observations':obs,'Model papers':bridge,'Sensitivity':[r for r in old['sensitivity'] if r['id'] in ids],
    'Mechanisms':single(targets),'Earlier leads':single(leadset),'In vivo':[fields(r,'compound observation_id molecular_node observed_direction doi source_locator source_review_scope model_level species_or_population tissue challenge_or_context dose_as_reported comparison interpretation_boundary human_review_status change_applied') for r in bodyset],
    'Role links':single(roles),'Proteins':single(proteins),'Gene roles':single(genes),'Pathways':m,'U counts':status_rows,
    'Inventory':[fields(r,'compound pathway_code pathway_name evidence_grade solid_included molecular_node observed_direction doi source_locator observation_id interpretation_boundary') for r in inv],'PR counts':rawsets['06_pathway_overlap_counts'],
    'Pairs':both(pairs),'Pair sources':both(pair_refs),'Mixtures':both(old['mix']),
    'Search coverage':cov,'Omics leads':rawsets['22_context_coverage'],'Database leads':single(read(panel_paths.asset('target_leads.csv'))),
    'Pathway test':pathways,'Terms':hits,'Integrity holds':holds}
    books[mode]=book
(C/'sets.json').write_text(json.dumps(books,ensure_ascii=False),encoding='utf8')
