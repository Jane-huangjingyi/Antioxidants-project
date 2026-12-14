"""Enrich mapped gene identities with reviewed UniProt names and pathway context."""
import importlib,csv,json,concurrent.futures as cf
a=importlib.import_module('18_fetch_target_sources')
rows=list(csv.DictReader((a.T/'Redox_Target_Gene_Evidence.csv').open(encoding='utf-8-sig')))
def protein():
    for tax in ['9606','10090','10116']:
        names=sorted({r['symbol_or_label'] for r in rows if r['tax_id']==tax and r['entrez_gene_id']}|({'ALOX5','SIRT6','AKT1','ACSL4','PPARG','AKT2','AKT3','AR','XIST','GPX4','HMOX1','NQO1','SLC7A11','SIRT1','PTGS2'} if tax=='9606' else set()))
        for i in range(0,len(names),25):
            q='reviewed:true AND organism_id:'+tax+' AND ('+' OR '.join('gene_exact:'+n for n in names[i:i+25])+')'
            data=a.fetch('uni'+tax+'_'+str(i),dict(skill='uniprot',base_url='https://rest.uniprot.org',path='uniprotkb/search',params=dict(query=q,fields='accession,gene_primary,organism_id',size=100,format='json'),record_path='results',max_items=100,max_depth=8))
            if tax!='9606':continue
            for p in data.get('records',[]):
                gene=p['genes'][0]['geneName']['value']
                if gene not in {r['symbol_or_label'] for r in rows if r['tax_id']==tax and r['role'] in {'redox_dependency','direct_interaction'}}|{'ALOX5','SIRT6'}:continue
                a.fetch('react'+gene,dict(skill='reactome',base_url='https://reactome.org/ContentService',path='data/pathways/low/entity/'+p['primaryAccession'],headers={'Accept':'application/json'},params={'species':'Homo sapiens'},max_items=200))
def links():
    ids=sorted({r['symbol_or_label'] for r in rows if r['tax_id']=='9606' and r['role'] in {'redox_dependency','direct_interaction'}}|{'ALOX5','SIRT6'})
    for mode in ['functional','physical']:
        a.fetch('string13'+mode,dict(skill='string',base_url='https://string-db.org/api/json',path='network',method='POST',form_body=dict(identifiers='\r'.join(ids),species=9606,required_score=400,add_nodes=0,network_type=mode,caller_identity='redox-evidence'),max_items=100))
def binding():
    for r in a.records:
        cid=r['pubchem_cid']
        p=a.C/('identity'+cid+'.json')
        if not p.exists():continue
        rec=json.loads(p.read_text())['records'][0]
        if rec['InChIKey']!=r['full_inchikey']:continue
        a.fetch('bdb'+cid,dict(skill='bindingdb',base_url='https://bindingdb.org',path='rest/getTargetByCompound',params={'smiles':rec['SMILES'],'cutoff':1.0,'response':'application/json'},max_items=500,max_depth=9))
def check():
    found={r.get('doi','').lower() for p in a.C.glob('review*.json') for r in json.loads(p.read_text(encoding='utf8'))['resultList']['result']}
    for row in a.evidence:
        doi=row['Primary DOI']
        if doi.lower() not in found:
            a.fetch('cross'+row['Evidence ID'],('https://api.crossref.org/works/'+doi,{}))
    for r in a.records:
        a.fetch('ctd'+r['pubchem_cid'],('https://ctdbase.org/tools/batchQuery.go',dict(inputType='chem',inputTerms=r['compound'],report='genes',format='json')))
if __name__=='__main__':
    with cf.ThreadPoolExecutor(4) as pool:list(pool.map(lambda f:f(),[protein,links,binding,check]))
