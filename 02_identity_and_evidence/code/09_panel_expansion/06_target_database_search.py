"""Optional update of expression / proteome leads and exact reviewed protein mappings."""
from importlib import import_module
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
import csv,json,sys
m=import_module("01_literature_search")
panel_paths=m.panel_paths
def scan(source):
    for x in m.targets:
        c=x['CID'];n=x['compound']
        term={'124886':'"oral glutathione" OR "reduced glutathione" OR "glutathione supplementation"','72':'"protocatechuic acid" OR "3,4-dihydroxybenzoic acid"'}.get(c,'"'+n+'"')
        if source=='geo':
            m.pull(source,x,'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi',dict(db='gds',term=f'({term}) AND (Homo sapiens[Organism] OR Mus musculus[Organism] OR Rattus norvegicus[Organism])',retmode='json',retmax=500))
        if source=='pride':m.pull(source,x,'https://www.ebi.ac.uk/pride/ws/archive/v2/search/projects',dict(keyword=n,pageSize=100,page=0))
        if source=='array':m.pull(source,x,'https://www.ebi.ac.uk/biostudies/api/v1/search',dict(query='"'+n+'"',collection='arrayexpress',pageSize=100))
def protein():
    bytax=defaultdict(set)
    for g in csv.DictReader((panel_paths.asset('resolved_roles.csv')).open(encoding='utf8')):
        if g['entrez_gene_id']:bytax[g['tax_id']].add(g['symbol_or_label'])
    for t,names in bytax.items():
        q=f'(reviewed:true) AND (organism_id:{t}) AND ('+' OR '.join('gene_exact:'+x for x in sorted(names))+')'
        m.pull('reviewed',{'CID':t},'https://rest.uniprot.org/uniprotkb/search',dict(query=q,format='json',fields='accession,gene_primary,organism_id,xref_geneid',size=500))
if __name__=='__main__':
    with ThreadPoolExecutor(4) as pool:
        task=pool.submit(protein)
        list(pool.map(scan,sys.argv[1:] or ['geo','pride','array']))
        task.result()
# An abbreviated recovery request uses a separate response name.
if __name__=='__main__' and 'recover' in sys.argv:
    def retry(x):
        if not (m.RAW/('pride'+x['CID']+'.json')).exists():
            m.pull('prideretry',x,'https://www.ebi.ac.uk/pride/ws/archive/v2/search/projects',dict(keyword=x['compound'],pageSize=5,page=0))
    with ThreadPoolExecutor(3) as pool:list(pool.map(retry,m.targets))
