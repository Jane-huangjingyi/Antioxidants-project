"""Condense permitted identifiers, excluding full text and abstracts."""
from pathlib import Path
import json,csv,collections,re,hashlib,xml.etree.ElementTree as ET
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'00_project'))
import panel_paths
raw=panel_paths.PATH['cache']
def read(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def write(name,rows):
    with panel_paths.asset(name+'.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,rows[0].keys(),lineterminator='\n');w.writeheader();w.writerows(rows)
def get(t):return json.loads((raw/(t+'.json')).read_text(encoding='utf8'))
def pub(files):
    hits={}
    for f in files:
        for a in ET.parse(f).findall('PubmedArticle'):
            i=a.findtext('MedlineCitation/PMID')
            doi=a.findtext('.//ArticleId[@IdType="doi"]','').lower()
            title=''.join(a.find('MedlineCitation/Article/ArticleTitle').itertext())
            hits[i]=(doi,title)
    return hits
pm=pub(raw.glob('pubmed*.xml'))
panel=read(panel_paths.PANEL)
summary=[];entries=[];screen=[];logs=[];db=[]
for x in panel:
    if x['model_status']=='Stable' and x['id']!='NEW-GSH':continue
    c=x['CID'];name=x['compound']
    for kind in ('pm','ep','ch','act','bind','struct','pc'):
        file=kind+c;d=get(file)
        logs.append(dict(compound=name,source=kind,retrieved=d['time'],query=d['url'],sha256=hashlib.sha256((raw/(file+'.json')).read_bytes()).hexdigest()))
    a=get('pm'+c)['data']['esearchresult'];b=get('ep'+c)['data']
    assert len(a['idlist'])==int(a['count']) and b['hitCount']==len(b['resultList']['result'])
    records={}
    def register(i,doi,title,source):
        key=doi.lower() or i
        if key in records:records[key]['route']+=' + '+source
        else:records[key]=dict(compound=name,identifier=key,pmid=i if i.isdigit() else '',title=title,route=source)
    for i in a['idlist']:register(i,*pm[i],'PubMed')
    for r in b['resultList']['result']:
        register(r.get('pmid') or r['source']+r['id'],r.get('doi',''),r.get('title',''),'Europe PMC')
    entries+=list(records.values())
    pc=get('pc'+c)['data']['Table'];cnt=collections.Counter(t['Cell'][4] for t in pc['Row'])
    ch=get('act'+c)['data'];assert ch['page_meta']['total_count']==len(ch['activities'])
    assert get('ch'+c)['data']['molecule_structures']['standard_inchi_key']==x['key']==get('struct'+c)['data']['PropertyTable']['Properties'][0]['InChIKey']
    bd=next(iter(get('bind'+c)['data'].values()))
    for t in ch['activities']:
        if re.search('oxidase|reductase|peroxidase|oxygenase|superoxide|glutathione|thioredoxin|sirtuin|lipoxygenase|NRF2|KEAP1|catalase',t.get('target_pref_name','') or '',re.I):
            db.append(dict(compound=name,source='ChEMBL',target=t['target_pref_name'],species=t['target_organism'],identifier=str(t['activity_id']),document=t['document_chembl_id'],assay=t['assay_chembl_id'],status='Check form, assay, source and direction'))
    for t in bd['bdb.affinities']:
        db.append(dict(compound=name,source='BindingDB',target=t['bdb.target'],species=t['bdb.species'],identifier=str(t['bdb.monomerid']),document='',assay=t['bdb.affinity_type'],status='Structure search hit only'))
    summary.append(dict(compound=name,cid=c,pubmed_ids=int(a['count']),europepmc_hits=b['hitCount'],merged=len(records),chembl_activities=len(ch['activities']),pubchem_rows=len(pc['Row']),active=cnt['Active'],bindingdb_hits=int(bd['bdb.hit'])))
write('discovery',summary);write('search_ledger',entries);write('target_leads',db);write('query_log',logs)
pathway=raw/'pathways'
abstract=pub(pathway.glob('*.xml'))
for f in sorted(pathway.glob('*.json')):
    r=json.loads(f.read_text());ids=r['ids']
    screen.append(dict(cid=r['cid'],path=r['u'],hits=r['total'],pmids=' '.join(ids),retrieved=len(ids),metadata=sum(i in abstract for i in ids),time=r['time'],query=r['term']))
if screen:write('path_search',screen)
if abstract:write('path_identifiers',[dict(pmid=i,doi=d,title=t) for i,(d,t) in sorted(abstract.items())])
print(len(entries),len(db),len(screen),len(abstract))
