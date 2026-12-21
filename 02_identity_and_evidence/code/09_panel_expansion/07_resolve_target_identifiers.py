"""Lock public discovery counts, exact protein IDs, and title flags. No automatic target calls."""
import csv,json,hashlib,re
from collections import defaultdict
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'00_project'))
import panel_paths
C=panel_paths.PATH['cache']
def read(f):return list(csv.DictReader(panel_paths.asset(f+'.csv').open(encoding='utf8')))
def write(f,v):
    with panel_paths.asset(f+'.csv').open('w',encoding='utf8',newline='') as out:
        w=csv.DictWriter(out,v[0].keys(),lineterminator='\n');w.writeheader();w.writerows(v)
keys=defaultdict(set);index=[];om=[];records=[]
def load(p):
    data=json.loads(p.read_text(encoding='utf8'))
    index.append(dict(cache=p.name,url=data['url'],retrieved=data['time'],sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    return data['data']
for p in sorted(C.glob('reviewed*.json')):
    for x in load(p)['results']:
        if 'reviewed (Swiss-Prot)' not in x['entryType']:continue
        for g in x.get('genes',[]):
            for v in x.get('uniProtKBCrossReferences',[]):
                if v['database']=='GeneID':
                    keys[str(x['organism']['taxonId']),g.get('geneName',{}).get('value'),v['id']].add(x['primaryAccession'])
mapped=[]
for r in read('resolved_roles'):
    acc=keys[r['tax_id'],r['symbol_or_label'],r['entrez_gene_id']]
    mapped.append(dict(**r,reviewed_uniprot=next(iter(acc)) if len(acc)==1 else ''))
for x in read('discovery'):
    cid=x['cid']
    for tag in ['geo','array','pride']:
        p=C/(tag+cid+'.json')
        if tag=='pride' and not p.exists():p=C/('prideretry'+cid+'.json')
        full='';items=[];state='Timeout'
        if p.exists():
            obj=load(p)
            if tag=='geo':
                src=obj['esearchresult'];full=int(src['count']);items=[dict(accession=u) for u in src['idlist']]
            if tag=='array':full=obj['totalHits'];items=obj['hits']
            if tag=='pride':items=obj
            state='First page' if full=='' else ('Capped' if len(items)<full else 'Query returned')
            for item in items:
                records.append(dict(compound=x['compound'],source=tag,accession=item['accession'],title=item.get('title',''),status='Search lead only'))
        om.append(dict(compound=x['compound'],source=tag,total=full,retrieved=len(items) if p.exists() else '',status=state))
flags={}
for row in read('path_identifiers')+read('search_ledger'):
    if re.search('retract|withdrawn|expression of concern',row['title'],re.I):
        flags[row['pmid'] or row.get('identifier')]=dict(pmid=row['pmid'],identifier=row.get('doi') or row.get('identifier',''),title=row['title'],status='HOLD for integrity review')
write('protein_keys',mapped);write('context_queries',index);write('context_leads',records);write('context_coverage',om);write('title_flags',list(flags.values()))
print('Mapped',sum(bool(r['reviewed_uniprot']) for r in mapped),'of',len(mapped),'flags',len(flags),'leads',len(records))
print([r['compound'] for r in om if r['status']=='Timeout'])
