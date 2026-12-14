"""Fetch OA PMC JATS. Never distribute full text with the derived data."""
import importlib,concurrent.futures as cf,json,requests,xml.etree.ElementTree as ET
a=importlib.import_module('18_fetch_target_sources')
C=a.C
def retrieve(pmc):
    dest=C/(pmc+'.xml')
    if dest.exists():return
    for url in [f'https://pmc-oa-opendata.s3.amazonaws.com/{pmc}.1/{pmc}.1.xml',f'https://www.ebi.ac.uk/europepmc/webservices/rest/{pmc}/fullTextXML']:
        try:
            res=requests.get(url,timeout=17)
            if res.ok and ET.fromstring(res.content).find('body') is not None:
                dest.write_bytes(res.content)
                print(pmc,'OK',flush=True)
                return
        except (requests.RequestException,ET.ParseError):pass
    print(pmc,'unavailable',flush=True)
def react():
    for suffix in ['NCBI2Reactome_All_Levels.txt','NCBI2Reactome.txt']:
        try:
            res=requests.get('https://reactome.org/download/current/'+suffix,timeout=50)
            if res.ok and b'R-HSA-' in res.content:
                (C/suffix).write_bytes(res.content)
                break
        except requests.RequestException:pass
if __name__=='__main__':
    papers=['PMC5841289','PMC13163912','PMC13024314','PMC13510337','PMC13629372','PMC12708275','PMC10807130','PMC11703029','PMC11487656','PMC11577236','PMC12924438']
    for p in list(C.glob('review*.json'))+list(C.glob('ep*.json')):
        for r in json.loads(p.read_text(encoding='utf8'))['resultList']['result']:
            if r.get('pmcid') and r.get('isOpenAccess')=='Y' and (p.name.startswith('review') or any(x['compound'].lower() in r.get('title','').lower() for x in a.records) and any(t in r.get('abstractText','').lower() for t in ['knockdown','cetsa','directly bind','surface plasmon','silencing','sirna'])):papers.append(r['pmcid'])
    with cf.ThreadPoolExecutor(3) as pool:
        pool.submit(react)
        list(pool.map(retrieve,dict.fromkeys(papers)))
