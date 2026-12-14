"""Resolve exceptional PubMed records and source, ligand and species cross-checks."""
import importlib,concurrent.futures as cf
a=importlib.import_module('18_fetch_target_sources')
def pdb(code,path='entry'):
 return a.fetch('pdb_'+path+'_'+code.replace('/','_'),dict(skill='rcsb-pdb',base_url='https://data.rcsb.org/rest/v1',path='core/'+path+'/'+code,max_depth=8,max_items=100))

def verify(code):
 s=pdb(code).get('summary',{}).get('rcsb_entry_container_identifiers',{})
 for j in s.get('non_polymer_entity_ids',[]):
  pdb(code+'/'+str(j),'nonpolymer_entity')
 if s:pdb(code+'/1','polymer_entity')

def context_papers():
    for doi in ['10.1126/sciadv.adz8234','10.1371/journal.pbio.3003833']:
        out=a.fetch('article'+doi.split('/')[-1],('https://www.ebi.ac.uk/europepmc/webservices/rest/search',dict(query='DOI:"'+doi+'"',format='json',resultType='core')))
        for r in out.get('resultList',{}).get('result',[]):
            if r.get('pmcid'):importlib.import_module("21_retrieve_open_target_text").retrieve(r['pmcid'])
def pair_publications():
    lines=importlib.import_module('13_build_strong_redox_target_table').pair_experiments()
    ids=[line.split('doi.org/')[-1].rstrip(') |') for line in lines if line.startswith('| C') and 'doi.org/' in line]
    ids.append('10.1016/j.jare.2024.01.030')
    assert len(set(ids))==11
    q=' OR '.join('DOI:"'+d+'"' for d in ids)
    r=a.fetch('pair_sources',('https://www.ebi.ac.uk/europepmc/webservices/rest/search',dict(query=q,format='json',resultType='core',pageSize=25)))
    found={x.get('doi','').lower() for x in r.get('resultList',{}).get('result',[])}
    for d in ids:
        if d.lower() not in found:a.fetch('cr_pair_'+d.split('/')[-1],('https://api.crossref.org/works/'+d,{}))

if __name__=='__main__':
    with cf.ThreadPoolExecutor(3) as pool:
        list(pool.map(verify,['3VLN','3NVY','7Y8B','1X7R','1X7J','9KV0','9LL1','21NP']))
    context_papers()
    pair_publications()
    ids='43134194,40667129,40631234,40475521,38293086'
    a.fetch('pubmedcheckedfull',dict(skill='ncbi-entrez',endpoint='esummary',params={'db':'pubmed','id':ids,'retmode':'json'},max_items=90,max_depth=8))
    for tax,names in {'9606':['HMOX1','NFE2L2','GCLC','GCLM','NQO1','PPARG','BCL2','CASP3','CAT','ETS1','ETS2','FOXO3'],'10116':['Gclc','Gclm','Nfe2l2','Hmox1','Nqo1','Rela']}.items():
     q='reviewed:true AND organism_id:'+tax+' AND ('+' OR '.join('gene_exact:'+n for n in names)+')'
     a.fetch('uni'+tax+'_source',dict(skill='uniprot',base_url='https://rest.uniprot.org',path='uniprotkb/search',params=dict(query=q,fields='accession,gene_primary,organism_id',size=100,format='json'),record_path='results',max_items=100,max_depth=8))
