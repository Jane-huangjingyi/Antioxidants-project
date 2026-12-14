"""Optional public metadata refresh. Keep responses in ignored download_raw. No evidence promotion."""
import csv, json, os, subprocess, sys, time, concurrent.futures as cf
from pathlib import Path
import requests
ROOT=Path(__file__).resolve().parents[2]
T=ROOT/'06_manuscript/result/table/evidence'
C=ROOT/'download_raw/12_target_update_2026-12-12'
C.mkdir(parents=True,exist_ok=True)
skills=Path(os.environ.get('DB_SKILLS',Path.home()/'.codex/plugins/cache/openai-curated-remote/life-sciences-databases/0.1.5/skills'))
records=json.loads((T/'audit/Target_Database_Discovery_2026-12-07.json').read_text(encoding='utf8'))['records']
activity=[a for r in records for a in r['chembl']['activities']]
evidence=list(csv.DictReader((T/'Redox_Target_Evidence.csv').open(encoding='utf-8-sig')))
def fetch(tag,request):
    path=C/(tag+'.json')
    if path.exists():return json.loads(path.read_text(encoding='utf8'))
    for attempt in range(2):
        try:
            if isinstance(request,tuple):
                url,params=request
                response=requests.get(url,params=params,timeout=35)
                response.raise_for_status()
                data=response.json()
            else:
                skill=request['skill']
                code=skills/(skill+'-skill')/'scripts'/('ncbi_entrez.py' if skill=='ncbi-entrez' else 'rest_request.py')
                p=subprocess.run([sys.executable,'-X','utf8',str(code)],input=json.dumps({**{k:v for k,v in request.items() if k!='skill'},'timeout_sec':35}),capture_output=True,encoding='utf8',timeout=50)
                data=json.loads(p.stdout)
                if not data.get('ok'):raise ValueError(str(data.get('error'))[:160])
            path.write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
            print(tag,'OK',flush=True)
            return data
        except Exception as exc:
            print(tag,str(exc)[:180],flush=True)
            time.sleep(2)
    return {}
def db():
    for kind,key,fields in [('document','document_chembl_id','doi,pubmed_id,title,year,doc_type'),('target','target_chembl_id','target_type,target_components,organism,pref_name')]:
        ids=sorted({a[key] for a in activity if a[key]})
        for start in range(0,len(ids),60):
            fetch(kind+str(start),dict(skill='chembl',base_url='https://www.ebi.ac.uk/chembl/api/data',path=kind+'.json',params={key+'__in':','.join(ids[start:start+60]),'only':key+','+fields,'limit':60},record_path=kind+'s',max_items=60,max_depth=9))
def compounds():
    for r in records:
        cid=r['pubchem_cid']
        fetch('pc'+cid,dict(skill='pubchem-pug',base_url='https://pubchem.ncbi.nlm.nih.gov/rest/pug',path=f'compound/cid/{cid}/assaysummary/JSON',max_items=10,max_depth=5))
def indexed():
    for r in records:
        name=r['compound']
        alias={'L-Ascorbic acid':'"ascorbic acid" OR ascorbate OR "vitamin C"','p-Coumaric acid':'"p-coumaric acid" OR "4-hydroxycinnamic acid"','Chlorogenic acid':'"chlorogenic acid" OR "5-caffeoylquinic acid"','Catechin':'"catechin" OR "(+)-catechin"'}.get(name,'"'+name+'"')
        q=f'({alias}) AND (redox OR antioxidant OR ferroptosis OR "oxidative stress" OR ROS) AND (CETSA OR DARTS OR "surface plasmon resonance" OR knockdown OR silencing OR knockout OR siRNA OR "directly binds" OR "target engagement" OR proteomics)'
        cid=r['pubchem_cid']
        fetch('pm'+cid,dict(skill='ncbi-entrez',endpoint='esearch',params={'db':'pubmed','term':q+' AND 2024/01/01:2026/12/12[dp]','retmode':'json','retmax':500},max_items=500))
        fetch('geo'+cid,dict(skill='ncbi-entrez',endpoint='esearch',params={'db':'gds','term':'('+alias+') AND (Homo sapiens[Organism] OR Mus musculus[Organism] OR Rattus norvegicus[Organism])','retmode':'json','retmax':500},max_items=500))
def epmc():
    for r in records:
        n=r['compound']
        search={'L-Ascorbic acid':'"ascorbic acid" OR ascorbate OR "vitamin C"','p-Coumaric acid':'"p-coumaric acid" OR "4-hydroxycinnamic acid"','Chlorogenic acid':'"chlorogenic acid" OR "5-caffeoylquinic acid"'}.get(n,'"'+n+'"')
        q=f'TITLE_ABS:({search}) AND TITLE_ABS:(redox OR antioxidant OR ferroptosis OR "oxidative stress" OR ROS) AND TITLE_ABS:(CETSA OR DARTS OR "surface plasmon resonance" OR knockdown OR silencing OR knockout OR siRNA OR "directly binds" OR "target engagement" OR proteomics) AND FIRST_PDATE:[2024-01-01 TO 2026-12-12] NOT PUB_TYPE:review'
        fetch('ep'+r['pubchem_cid'],('https://www.ebi.ac.uk/europepmc/webservices/rest/search',dict(query=q,format='json',pageSize=1000,resultType='core')))
    baseline=[e for e in evidence if e['Review batch']!='2026-12-12 update']
    for i in range(0,len(baseline),8):
        q=' OR '.join('DOI:"'+e['Primary DOI']+'"' for e in baseline[i:i+8])
        fetch('review'+str(i),('https://www.ebi.ac.uk/europepmc/webservices/rest/search',dict(query=q,format='json',pageSize=50,resultType='core')))
if __name__=='__main__':
    tasks=[db,compounds,indexed,epmc]
    with cf.ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda f:f(),[f for f in tasks if not sys.argv[1:] or f.__name__ in sys.argv[1:]]))
