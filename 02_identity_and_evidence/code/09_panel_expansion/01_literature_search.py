"""Targeted public discovery. Frozen data in inputs take precedence for reproduction."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import csv,requests,json,time,datetime as dt,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'00_project'))
import panel_paths
RAW=panel_paths.PATH['cache']
RAW.mkdir(exist_ok=True,parents=True)
P=list(csv.DictReader(panel_paths.PANEL.open(encoding='utf8')))
targets=[r for r in P if r['model_status']!='Stable' or r['id']=='NEW-GSH']
assert len(targets)==13
def pull(kind,row,url,params=None):
    file=RAW/(kind+row['CID']+'.json')
    if file.exists():return json.loads(file.read_text(encoding='utf8'))['data']
    try:
        resp=requests.get(url,params=params,timeout=(7,85 if kind=="prideretry" else 23))
        resp.raise_for_status()
        result=resp.json()
        if 'error' in result or 'Fault' in result:raise ValueError(str(result)[:110])
        file.write_text(json.dumps(dict(time=dt.datetime.now(dt.timezone.utc).isoformat(),url=resp.url,data=result),ensure_ascii=False),encoding='utf8')
        print(kind,row['CID'],resp.status_code,len(resp.content),flush=True)
        return result
    except Exception as exc:
        print(kind,row['CID'],str(exc)[:94],flush=True)
        return {}
    finally:time.sleep(.45)
def go(kind):
    for x in targets:
        cid,n=x['CID'],x['compound']
        a={'124886':'"reduced glutathione" OR "oral glutathione" OR "glutathione supplementation"','72':'"protocatechuic acid" OR "3,4-dihydroxybenzoic acid"','112072':'anserine OR "L-anserine"','439224':'carnosine OR "L-carnosine"'}.get(cid,'"'+n+'"')
        red='(redox OR antioxidant OR ferroptosis OR "oxidative stress" OR ROS)'
        test='(CETSA OR DARTS OR "surface plasmon resonance" OR knockdown OR silencing OR knockout OR siRNA OR "directly binds" OR "target engagement" OR proteomics)'
        if kind=='pm':
            pull(kind,x,'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi',dict(db='pubmed',term=f'({a}) AND {red} AND {test} AND 2024/01/01:2026/12/12[dp]',retmode='json',retmax=500))
        if kind=='ep':
            q=f'TITLE_ABS:({a}) AND TITLE_ABS:{red} AND TITLE_ABS:{test} AND FIRST_PDATE:[2024-01-01 TO 2026-12-12] NOT PUB_TYPE:review'
            pull(kind,x,'https://www.ebi.ac.uk/europepmc/webservices/rest/search',dict(query=q,format='json',pageSize=1000,resultType='core'))
        if kind=='pc':
            pull(kind,x,'https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/'+cid+'/assaysummary/JSON')
        if kind=='ch':
            ep='https://www.ebi.ac.uk/chembl/api/data/'
            m=pull(kind,x,ep+'molecule/'+x['key']+'.json')
            if m.get('molecule_chembl_id') and m['molecule_structures']['standard_inchi_key']==x['key']:
                pull('act',x,ep+'activity.json',{'molecule_chembl_id':m['molecule_chembl_id'],'assay_type__in':'B,F','only':'activity_id,target_chembl_id,target_pref_name,target_organism,assay_type,assay_chembl_id,document_chembl_id,standard_type,standard_units,standard_value,standard_relation,data_validity_comment','limit':1000})
        if kind=='bind':
            pc=pull('struct',x,'https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/'+cid+'/property/SMILES,InChIKey/JSON')
            if pc:
                p=pc['PropertyTable']['Properties'][0]
                if p['InChIKey']==x['key']:
                    pull(kind,x,'https://bindingdb.org/rest/getTargetByCompound',dict(smiles=p['SMILES'],cutoff=1.0,response='application/json'))
if __name__=='__main__':
    with ThreadPoolExecutor(4) as pool:list(pool.map(go,sys.argv[1:] or ['pm','ep','pc','ch','bind']))
