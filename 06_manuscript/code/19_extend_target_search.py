"""Retrieve public supplemental assay, omics and study records. Cache hits resume."""
import importlib, json, requests, time, concurrent.futures as cf
api=importlib.import_module('18_fetch_target_sources')
C,fetch,records=api.C,api.fetch,api.records
def ligands():
    for r in records:
        cid=r['pubchem_cid']
        pub=dict(skill='pubchem-pug',base_url='https://pubchem.ncbi.nlm.nih.gov/rest/pug')
        prop=fetch('identity'+cid,dict(**pub,path=f'compound/cid/{cid}/property/SMILES,InChIKey/JSON',record_path='PropertyTable.Properties'))
        if prop.get('records'):
            p=prop['records'][0]
            if p['InChIKey']==r['full_inchikey']:
                fetch('bind'+cid,dict(skill='bindingdb',base_url='https://bindingdb.org',path='rest/getTargetByCompound',params={'smiles':p['SMILES'],'cutoff':1.0,'response':'application/json'},max_items=10))
        fetch('bio'+cid,dict(**pub,path=f'compound/cid/{cid}/assaysummary/JSON',record_path='Table.Row',max_items=30000,max_depth=5))
def omics():
    for r in records:
        cid,n=r['pubchem_cid'],r['compound']
        fetch('pride'+cid,('https://www.ebi.ac.uk/pride/ws/archive/v2/search/projects',dict(keyword=n,pageSize=100,page=0)))
        fetch('array'+cid,('https://www.ebi.ac.uk/biostudies/api/v1/search',dict(query='"'+n+'"',collection='arrayexpress',pageSize=100)))
def fulltext():
    papers=['PMC13024314','PMC11613825','PMC12069271','PMC13717484','PMC13609249','PMC12910742']
    for doi in ['10.1038/s41598-018-22388-5','10.1093/jn/132.7.1825','10.3390/foods15091511','10.1016/j.phymed.2025.157305','10.1007/s12035-026-06362-1','10.1038/s41467-025-64464-1']:
        doc=fetch('article'+doi.split('/')[-1],('https://www.ebi.ac.uk/europepmc/webservices/rest/search',dict(query='DOI:"'+doi+'"',format='json',resultType='core')))
        papers.extend([r['pmcid'] for r in doc.get('resultList',{}).get('result',[]) if r.get('pmcid')])
    for p in list(C.glob('review*.json'))+list(C.glob('ep*.json')):
        for r in json.loads(p.read_text(encoding='utf8'))['resultList']['result']:
            if r.get('pmcid') and r.get('isOpenAccess')=='Y' and (p.name.startswith('review') or any(x['compound'].lower() in r.get('title','').lower() for x in records) and any(t in r.get('abstractText','').lower() for t in ['knockdown','cetsa','directly bind','surface plasmon','silencing'])):papers.append(r['pmcid'])
    for pmc in dict.fromkeys(papers):
        dest=C/(pmc+'.xml')
        if dest.exists():continue
        try:
            res=requests.get(f'https://www.ebi.ac.uk/europepmc/webservices/rest/{pmc}/fullTextXML',timeout=22)
            if res.ok and b'<article' in res.content[:1000]:dest.write_bytes(res.content)
            print(pmc,res.status_code,flush=True)
        except requests.RequestException:pass
def combined():
    pmids=sorted({k for p in C.glob('pm*.json') for k in json.loads(p.read_text(encoding='utf8'))['records']})
    for i in range(0,len(pmids),65):
        query='EXT_ID:('+' OR '.join(pmids[i:i+65])+') AND SRC:MED'
        fetch('merged'+str(i),('https://www.ebi.ac.uk/europepmc/webservices/rest/search',dict(query=query,format='json',pageSize=100,resultType='core')))
if __name__=='__main__':
    with cf.ThreadPoolExecutor(4) as pool:list(pool.map(lambda f:f(),[ligands,omics,fulltext,combined]))
