"""Recalculate from the original frozen backgrounds. Routine builds use deposited outputs."""
import sys,csv,json,hashlib,importlib,math
from pathlib import Path
from collections import defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'00_project'))
import panel_paths
R=panel_paths.ROOT
E=panel_paths.TAB_EVIDENCE
sys.path.insert(0,str(R/'06_manuscript/code'))
g=importlib.import_module('15_profile_redox_target_pathways')
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig'),delimiter='\t' if p.suffix=='.tsv' else ','))
def write(name,values):
    path=panel_paths.asset(name+'.csv')
    path.parent.mkdir(exist_ok=True,parents=True)
    with path.open('w',encoding='utf8',newline='') as out:
        w=csv.DictWriter(out,values[0].keys(),lineterminator='\n');w.writeheader();w.writerows(values)
ref=g.DEFAULT_REF
rt=R/'download_raw/12_target_update_2026-12-12/NCBI2Reactome_All_Levels.txt'
manifest=json.loads((E/'audit/Redox_Target_Pathway_Reference_Manifest.json').read_text())
for row in manifest['files']:
    f=rt if row['file']==rt.name else ref/row['file']
    assert hashlib.sha256(f.read_bytes()).hexdigest()==row['sha256'],f
maps={t:g.read_gene_info(ref/(v.replace(' ','_')+'.gene_info.gz')) for t,v in {**{k:v[0] for k,v in g.SPECIES.items()},'6239':'Caenorhabditis elegans'}.items()}
roles=dict(r='readout',f='pathway_mediator',a='abstract_dependency_lead',b='binding_construct_pending',i='inhibitor_context',e='cell_engagement',n='negative',d='redox_dependency')
genes=[]
for x in read(panel_paths.asset('studies.tsv')):
    if x['genes']=='-':continue
    for link in x['genes'].split(','):
        name,role=link.split(':')
        tax=x['tax']
        ids=maps[tax][0].get(name,[]) if tax in maps else []
        gid=next(iter(ids)) if len(ids)==1 else ''
        genes.append(dict(evidence_id=x['ref'],tax_id=tax,role=roles[role],symbol_or_label=name,entrez_gene_id=gid,doi=x['doi']))
write('resolved_roles',genes)
orig=read(E/'Redox_Target_Gene_Evidence.csv')
orig=[r for r in orig if r['role']=='redox_dependency' and r['grade']=='F' and r['entrez_gene_id']]
pool=[*orig,*[r for r in genes if r['role']=='redox_dependency' and r['entrez_gene_id']]]
assert set(x['evidence_id'] for x in pool[len(orig):])=={'M01'}
def ids(rows):return {x['entrez_gene_id'] for x in rows if x['entrez_gene_id']}
ont=g.go_ontology(ref/g.GO_ONTOLOGY_FILE)
results=[];coverage=[];drop=[]
for t,(species,keg,gaf) in g.SPECIES.items():
    sy,group=maps[t]
    go,_=g.go_memberships(ref/gaf,t,sy,ont)
    k,names=g.kegg_memberships(ref,keg,group)
    channels=[(c,go,ont[0]) for c in g.BRANCHES.values()]+[('KEGG',k,names)]
    if t=='9606':
        reacs,labels=defaultdict(set),{}
        for gene,term,_,label,code,org in csv.reader(rt.open(encoding='utf8'),delimiter='\t'):
            if org==species and gene in group:reacs[term].add(gene);labels[term]=(label,'Reactome')
        channels.append(('Reactome',reacs,labels))
    current=[x for x in pool if x['tax_id']==t]
    extra=[x for x in genes if x['tax_id']==t and x['evidence_id'] not in ('M17','M18') and x['entrez_gene_id']]
    sets={'All 24 dependencies':ids(current),'Added 12 dependencies':ids([x for x in extra if x['role']=='redox_dependency']),'Added 12 measured nodes':ids([x for x in extra if x['role'] in ['redox_dependency','readout','pathway_mediator','cell_engagement','abstract_dependency_lead']])}
    if t=='9606':
        sets['Add abstract leads']=ids(current)|ids([x for x in extra if x['role']=='abstract_dependency_lead'])
        sets['Protective sensitivity']=ids([x for x in current if x['evidence_id'] not in g.PRO_OXIDANT_HUMAN])
    for channel,members,terms in channels:
        def compute(query):return g.analyze(t,channel,query,members,terms,group)
        for label,q in sets.items():
            cov,hits=compute(q)
            support=[x for x in hits if x['hit_n']>=2 and x['bh_fdr']!='' and x['bh_fdr']<=.05]
            coverage.append(dict(cohort=label,species=species,**cov,supported=len(support)))
            for x in hits:results.append(dict(cohort=label,species=species,source=channel,**x))
            if label!='All 24 dependencies':continue
            if t=='9606':
                old={x['term_id']:x for x in read(E/'Redox_Target_Pathway_Pilot.csv') if x['tax_id']==t and x['cohort']=='redox_dependency' and x['source']==channel}
                assert len(old)==len(hits) and all(math.isclose(float(old[x['term_id']]['bh_fdr']),x['bh_fdr'],abs_tol=1e-9) for x in hits)
            if not support:continue
            for by in ['doi','entrez_gene_id']:
                for omission in sorted({x[by] for x in current}):
                    rest=ids([x for x in current if x[by]!=omission])
                    out={x['term_id']:x for x in compute(rest)[1]}
                    for x in support:
                        y=out.get(x['term_id'],{})
                        keep=y.get('hit_n',0)>=2 and y.get('bh_fdr','')!='' and y['bh_fdr']<=.05
                        drop.append(dict(species=species,source=channel,term=x['term_id'],omission=by,value=omission,genes_left=len(rest),hits=y.get('hit_n',0),q=y.get('bh_fdr',''),retained='Yes' if keep else 'No'))
write('pathway_coverage',coverage);write('term_hits',results);write('omissions',drop)
print(len(results),len(drop),len(genes),[x['symbol_or_label'] for x in genes if not x['entrez_gene_id']])
for s in coverage:
    if s['supported']:print(s['cohort'],s['species'],s['source'],s['supported'])
