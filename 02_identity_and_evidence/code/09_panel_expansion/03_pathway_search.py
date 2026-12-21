"""Use the original U1–U20 term sets on the additional compounds. Keep leads apart from curated observations."""
import ast,sys,json,time,csv,requests,datetime
from pathlib import Path
import xml.etree.ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'00_project'))
import panel_paths
root=panel_paths.ROOT
cache=panel_paths.PATH['cache']/'pathways'
cache.mkdir(exist_ok=True,parents=True)
original=root/'02_identity_and_evidence/code/08_expand_pathway_search.py'
rules=next(ast.literal_eval(n.value) for n in ast.parse(original.read_text(encoding='utf-8-sig')).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)=='PATHWAY')
panel=list(csv.DictReader(panel_paths.PANEL.open(encoding='utf8')))
client=requests.Session()
def api(endpoint,**kw):
    time.sleep(.41)
    res=client.get('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'+endpoint+'.fcgi',params=dict(db='pubmed',**kw),timeout=9)
    res.raise_for_status()
    return res
def main():
    for r in panel:
        if r['model_status']=='Stable':continue
        for u,words in rules.items():
            f=cache/(r['CID']+'_'+u+'.json')
            if f.exists():continue
            term='"'+r['compound']+'" AND ('+' OR '.join(words)+')'
            if r['CID']=='72277':term+=' NOT ("epigallocatechin gallate"[Title] OR EGCG[Title])'
            if r['CID']=='689043':term+=' NOT "caffeic acid phenethyl ester"[Title]'
            term+=' AND ("1900/01/01"[dp] : "2026/12/12"[dp])'
            try:
                x=api('esearch',term=term,retmode='json',retmax=15).json()['esearchresult']
                assert 'count' in x and not x.get('errorlist')
                out=dict(cid=r['CID'],u=u,term=term,total=int(x['count']),ids=x['idlist'],time=datetime.datetime.now(datetime.timezone.utc).isoformat())
                f.write_text(json.dumps(out),encoding='utf8')
            except Exception as e:print(r['CID'],u,str(e)[:52],flush=True)
        print(r['compound'],len(list(cache.glob('*.json'))),flush=True)
    ids=sorted({i for f in cache.glob('*.json') for i in json.loads(f.read_text())['ids']})
    known={r.findtext('MedlineCitation/PMID') for f in cache.glob('*.xml') for r in ET.parse(f).findall('PubmedArticle')}
    ids=sorted(set(ids)-known)
    for j in range(0,len(ids),110):
        v=ids[j:j+110]
        try:
            res=api('efetch',id=','.join(v),retmode='xml')
            assert ET.fromstring(res.content).tag=='PubmedArticleSet'
            (cache/('batch_'+v[0]+'_'+v[-1]+'.xml')).write_bytes(res.content)
        except Exception as e:print(str(e)[:42])
if __name__=='__main__':main()
