"""Cache public article XML and PubMed summaries locally for citation checks."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests, time,json,xml.etree.ElementTree as ET
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'00_project'))
import panel_paths
RAW=panel_paths.PATH['cache']
RAW.mkdir(parents=True,exist_ok=True)
def pull(p):
    file=RAW/(p+'.xml')
    if file.exists():return
    for url in ['https://www.ebi.ac.uk/europepmc/webservices/rest/'+p+'/fullTextXML','https://www.ncbi.nlm.nih.gov/research/bionlp/RESTful/pmcoa.cgi/BioC_xml/'+p+'/unicode']:
        try:
            r=requests.get(url,timeout=19)
            if r.ok and ET.fromstring(r.content).tag in ('article','collection'):
                file.write_bytes(r.content)
                print(p,len(r.content),flush=True)
                return
        except Exception:pass
    print('No XML',p,flush=True)
def records():
    ids=sorted(set(i for f in RAW.glob('pm*.json') for i in json.loads(f.read_text(encoding='utf8'))['data']['esearchresult']['idlist']))
    for j in range(0,len(ids),100):
        batch=','.join(ids[j:j+100])
        import hashlib
        fp=RAW/('pubmed_'+hashlib.sha256(batch.encode()).hexdigest()[:10]+'.xml')
        if fp.exists():continue
        try:
            r=requests.get('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi',params=dict(db='pubmed',id=batch,retmode='xml'),timeout=32)
            if r.ok and ET.fromstring(r.content).tag=='PubmedArticleSet':fp.write_bytes(r.content)
        except Exception:pass
        time.sleep(.6)
if __name__=='__main__':
    with ThreadPoolExecutor(3) as workers:
        f=workers.submit(records)
        list(workers.map(pull,['PMC'+str(p) for p in [12666825,12756546,6164239,13135117,8421986,11547899,13516749,13399620,12082743,11980313,13640141,11861589,12382760,9116398,5707671,8466808]]))
        f.result()
