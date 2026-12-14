"""Check priority publications and obtain available public abstracts and OA XML."""
import importlib, csv,json,concurrent.futures as cf
a=importlib.import_module('18_fetch_target_sources')
retrieve=importlib.import_module('21_retrieve_open_target_text').retrieve
def load(path):return json.loads(path.read_text(encoding='utf8'))
ids={i for r in csv.DictReader((a.T/'Redox_Target_Database_Review_Queue.csv').open(encoding='utf-8-sig')) for i in r['document_chembl_ids'].split(';')}
docs=[r for p in sorted(a.C.glob('document*.json')) for r in load(p)['records'] if r['document_chembl_id'] in ids]
def pubs():
    queries=sorted({('EXT_ID:'+str(r['pubmed_id'])+' AND SRC:MED') if r['pubmed_id'] else 'DOI:"'+r['doi']+'"' for r in docs if r['pubmed_id'] or r['doi']})
    for i in range(0,len(queries),25):
        q=' OR '.join('('+s+')' for s in queries[i:i+25])
        data=a.fetch('priority'+str(i),('https://www.ebi.ac.uk/europepmc/webservices/rest/search',dict(query=q,format='json',pageSize=100,resultType='core')))
    for p in a.C.glob('priority*.json'):
        for r in load(p)['resultList']['result']:
            if r.get('pmcid') and r.get('isOpenAccess')=='Y': retrieve(r['pmcid'])
def extra():
    for tax,names in {'9606':['HSPB1','ACSL4','CISD2','SPEN','CASP1','NLRP3','IL18','IL1B','ESR1','SSB','AQP5'],'10116':['Dpp4','Hmox1','Gpx4','Slc7a11','Nfe2l2','Sirt3','Sod2'],'10090':['Hmox1','Gpx4','Slc7a11','Prdm9','Nfe2l2']}.items():
        q='reviewed:true AND organism_id:'+tax+' AND ('+' OR '.join('gene_exact:'+n for n in names)+')'
        a.fetch('uni'+tax+'_extra',dict(skill='uniprot',base_url='https://rest.uniprot.org',path='uniprotkb/search',params=dict(query=q,fields='accession,gene_primary,organism_id',size=100,format='json'),record_path='results',max_items=100,max_depth=8))
    for p in sorted(a.C.glob('geo*.json')):
        if len(load(p)['records'])==500:
            r=next(r for r in a.records if r['pubchem_cid']==p.stem[3:])
            n=r['compound']
            alias={'L-Ascorbic acid':'"ascorbic acid" OR ascorbate OR "vitamin C"'}.get(n,'"'+n+'"')
            a.fetch('all'+p.stem,dict(skill='ncbi-entrez',endpoint='esearch',params={'db':'gds','term':'('+alias+') AND (Homo sapiens[Organism] OR Mus musculus[Organism] OR Rattus norvegicus[Organism])','retmode':'json','retmax':10000},max_items=10000))
def refresh():
    found={r.get('doi','').lower() for p in a.C.glob('review*.json') for r in load(p)['resultList']['result']}
    new=sorted({e['Primary DOI'] for e in a.evidence if e['Primary DOI'].lower() not in found})
    for doi in new:
        a.fetch('cr'+doi.split('/')[-1],('https://api.crossref.org/works/'+doi,{}))
if __name__=='__main__':
    with cf.ThreadPoolExecutor(3) as pool:list(pool.map(lambda f:f(),[pubs,extra,refresh]))
