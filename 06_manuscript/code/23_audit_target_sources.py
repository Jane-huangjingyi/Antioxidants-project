"""Build evidence, source and assay inventories from the public retrieval cache."""
import csv, json, re, itertools, hashlib, importlib, collections, xml.etree.ElementTree as ET
from pathlib import Path
a=importlib.import_module('18_fetch_target_sources')
T,C,ev,records=a.T,a.C,a.evidence,a.records
A=T/'audit'
def get(k):return json.loads((C/(k+'.json')).read_text(encoding='utf8'))
def read(k):return list(csv.DictReader((T/(k+'.csv')).open(encoding='utf-8-sig')))
def write(k,rows):
    with (T/(k+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
def series(prefix):
    for p in sorted(C.glob(prefix+'*.json')):yield get(p.stem)
def index(prefix,key):
    return {r[key]:r for p in series(prefix) for r in p['records']}
def join(seq):return ';'.join(sorted(set(str(x) for x in seq if x)))
def fingerprint(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def erecs(prefix):
    return [r for p in series(prefix) for r in p['resultList']['result']]
def doi(r):return (r.get('doi') or '').lower()
def identifier(r):return doi(r) or r.get('pmid') or r['source']+r['id']
def kind(r):return ';'.join(r.get('pubTypeList',{}).get('pubType',[]))
def warning(r):
    return join([x['type']+' '+x.get('reference','') for x in r.get('commentCorrectionList',{}).get('commentCorrection',[])]+[t for t in kind(r).split(';') if re.search('retract|concern|correction',t,re.I)])
evid={e['Evidence ID']:e for e in ev}
genes=read('Redox_Target_Gene_Evidence')
docs=index('document','document_chembl_id')
targets=index('target','target_chembl_id')
assert len(docs)==1592 and len(targets)==1048
papers=erecs('priority')+erecs('ep')+erecs('merged')+erecs('article')+erecs('review')
pub={doi(r):r for r in papers if doi(r)}
pmids={r['pmid']:r for r in papers if r.get('pmid')}
cross={p['message']['DOI'].lower():p['message'] for p in series('cr') if 'message' in p}
seen=collections.defaultdict(list)
for p in C.glob('PMC*.xml'):
    doc=ET.parse(p)
    d=doc.findtext('.//article-id[@pub-id-type="doi"]','').lower()
    if d:seen[d].append(p)
unip=collections.defaultdict(set)
for p in series('uni'):
    for u in p['records']:
        for g in u.get('genes',[]):
            if 'geneName' in g:unip[str(u['organism']['taxonId']),g['geneName']['value']].add(u['primaryAccession'])
# Treat ligand, receptor species and the publication as separate identity checks.
structures=[]
for code,component,rid,tax in [
 ('9KV0','A1EG7','G6PT-CGA-CONTEXT',9606),('9LL1','A1EG7','CGA-G6PT-9LL1',9606),
 ('21NP','A1EG7','CGA-G6PT-21NP',9606),('1X7R','GEN','ESR-GEN-CONTEXT',9606),
 ('1X7J','GEN','ESR-GEN-CONTEXT',9606),('3VLN','ASC','GSTO-VC',9606),
 ('3NVY','QUE','XO-Q-D',9913),('7Y8B','IJP','COTA-SA-CONTEXT',224308)]:
    record=get('pdb_entry_'+code)
    entry=record['summary']
    protein=get('pdb_polymer_entity_'+code+'_1')['summary']
    source=protein['rcsb_entity_source_organism'][0]
    ligands=[get('pdb_nonpolymer_entity_'+code+'_'+i)['summary']['pdbx_entity_nonpoly'] for i in entry['rcsb_entry_container_identifiers']['non_polymer_entity_ids']]
    ligand,=[l for l in ligands if l['comp_id']==component]
    d=evid[rid]['Primary DOI'].lower()
    metadata=entry['rcsb_primary_citation'].get('pdbx_database_id_DOI','').lower()
    assert source['ncbi_taxonomy_id']==tax
    assert d==metadata or (code=='21NP' and not metadata and any('21NP' in p.read_text(encoding='utf8') for p in seen[d]))
    structures.append(dict(compound=evid[rid]['Compound'],pdb=code,receptor=protein['rcsb_polymer_entity']['pdbx_description'],
        taxon=tax,component=component,ligand=ligand['name'],resolution_A=entry['rcsb_entry_info']['resolution_combined'][0],
        doi=d,evidence_id=rid,linkage='PDB primary reference' if metadata else 'Published data availability statement. PDB citation pending.',
        scope=evid[rid]['Endpoint and limit'],entry_url=record['sources'][0]['canonical_url']))
write('audit/Structure_and_Ligand_Checks',structures)
audit=[]
for e in ev:
    rid=e['Evidence ID']
    d=e['Primary DOI'].lower()
    meta=pub.get(d,{})
    cr=cross.get(d,{})
    title=meta.get('title') or (cr.get('title') or [''])[0]
    assert title and (doi(meta)==d or cr['DOI'].lower()==d)
    gg=[r for r in genes if r['evidence_id']==rid]
    assert gg and all(g['doi'].lower()==d and g['compound']==e['Compound'] for g in gg)
    assert e['Original source location'] and e['Endpoint and limit'] and e['Direction']
    flags=warning(meta)
    if re.search('retract|expression of concern',flags,re.I):raise ValueError((rid,flags))
    f=seen.get(d,[])
    panel='PRIMARY_TEXT_CHECKED' if e['Review batch'].startswith('2026-12-12') else 'PRIOR_LOCATOR_RETAINED'
    if rid=='Q-ALOX5-E':panel='TABLE_EXCERPT_ONLY'
    if rid in {'NRF-CGA','SIRT-HT','EGFR-Q-2025','HSPA-HD-F'}:panel='RESULT_TEXT_RECHECKED'
    if rid=='AMPK-HD-2025':panel='PDF_PANELS_RECHECKED'
    if rid in {'DUSP1-GA-2026-F','NRF2-MYR-TMAO-2026-F','FOXO3-Q-2025-B'}:
        panel='RESULT_TEXT_RECHECKED'
    # These specific captions were revisited in the December 12 review. A future
    # automated text match alone cannot promote another source into this set.
    if rid in set(('GPX4-CAT-2025 GPX4-CAT-MLE12-2026-R KEAP1-CAT NRF2-CGA-RABBIT-2026 '
                   'ENO-CGA G6PT-CGA-CONTEXT NOX-GA NRF-GA TSPO-FTMT-GA-2025-F XO-GA '
                   'HSPA-HD-B AMPK-VC DAF-MYR XO-MYR CAT-SA-2026 NRF2-SA-2025 AR-SA-2012-E '
                   'LOX-SA-2021-E CTSB-PC-B-2026 CTSB-PC-C-2026 WWP1-PC-2026 XO-PC').split()):
        panel='CAPTION_SCOPE_ONLY'
    if rid in {'GCL-CAT','NRF2-CGA-RETINA-2026','STAT3-CGA-2026','STAT3-CGA-FUNC-2026',
               'AMPK-GA-2026','GSK3B-GEN-2026','PTPN11-HD-2026-F','G6PD-VC-2026',
               'PIK3CA-MYR-2026-B','TRXR-MYR','TRXR-Q'}:
        panel='PDF_TEXT_RECHECKED'
    if rid in {'XO-CAT-NEG','NRF-GEN','NRF-Q','BACH-PC','TNK-PC','KEAP1-CAT'}:
        panel='RESULT_TEXT_RECHECKED'
    if rid=='AMPK-HT-2025':panel='CAPTION_SCOPE_ONLY'
    if rid in {row['evidence_id'] for row in structures}:panel='STRUCTURE_AND_SOURCE' if f else 'STRUCTURE_AND_ABSTRACT'
    if rid in {'AKR-CGA','XO-CGA','XO-GEN','NRF-HT','XO-HT','PPO-VC','PINK1-MYR-2026','TCF3-Q-2026',
               'PRDX-Q','SIRT3-Q-ENDO','SIRT3-Q-SCC15','XO-Q-E','HMGB-SA','LPO-SA'}:
        assert meta.get('abstractText')
        panel='ABSTRACT_RECHECKED'
    if panel=='PRIMARY_TEXT_CHECKED':assert f
    matches=[]
    if f:
        root=ET.parse(f[0])
        figs=[' '.join(''.join(x.itertext()).split()) for x in root.findall('.//fig')+root.findall('.//table-wrap')]
        figs.extend(('Fig' if x.tag=='fig' else 'Table')+re.sub(r'\D','',x.findtext('label','')) for x in root.findall('.//fig')+root.findall('.//table-wrap'))
        for typ,n in re.findall(r'(Fig(?:ure)?s?\.?|Table)\s*(\d+)',e['Original source location'],re.I):
            key='Table' if typ.lower().startswith('t') else 'Fig'
            if any(re.search(key+r'(?:ure)?\.?\s*'+n+r'(?!\d)',t[:110],re.I) for t in figs):matches.append(key+n)
    audit.append(dict(evidence_id=rid,compound=e['Compound'],grade=e['Grade'],doi=d,pmid=meta.get('pmid',''),title=title,
        index='Europe PMC' if meta else 'Crossref',correction_or_alert=flags or 'No flag in returned metadata',new_review_scope=panel,
        first_public_date=meta.get('firstPublicationDate',''),index_year=meta.get('pubYear',''),citation_year=e['Publication year'],
        jats_files=join(x.stem for x in f),jats_sha256=join(fingerprint(x) for x in f),automated_caption_matches=join(matches),
        locator=e['Original source location'],roles=join(g['role'] for g in gg),action='HOLD' if e['Grade']=='P' else 'Retain within endpoint',limit=e['Endpoint and limit']))
deps={g['evidence_id'] for g in genes if g['role']=='redox_dependency' and g['tax_id']=='9606'}
scope={r['evidence_id']:r['new_review_scope'] for r in audit}
assert {k for k in deps if scope[k]=='ABSTRACT_RECHECKED'} == importlib.import_module('15_profile_redox_target_pathways').ABSTRACT_HUMAN
assert all(s!='PRIOR_LOCATOR_RETAINED' for s in scope.values())
write('audit/Source_and_Eligibility_Checks',audit)
protein=[]; regulatory=[]
for g in genes:
    x=evid[g['evidence_id']]
    acc=unip[g['tax_id'],g['symbol_or_label']] if g['entrez_gene_id'] else set()
    detail=dict(compound=g['compound'],target=g['symbol_or_label'],organism=g['organism'],gene_id=g['entrez_gene_id'],reviewed_uniprot=next(iter(acc)) if len(acc)==1 else '',role=g['role'],grade=g['grade'],evidence_id=g['evidence_id'],doi=g['doi'],study_direction=x['Direction'],scope=g['scope_note'],locator=g['source_locator'])
    if g['role'] not in {'rna_context','readout','reference_reaction','orthology_candidate'}:protein.append(detail)
    regulatory.append(detail)
write('Protein_Target_Inventory',protein)
write('Gene_Regulation_Inventory',regulatory)
queue=read('Redox_Target_Database_Review_Queue')
keys={(r['compound'],r['target_chembl_id']):r for r in queue}
activity=[];bins=collections.defaultdict(list)
for r in records:
    name=r['compound']
    for x in r['chembl']['activities']:
        did=x['document_chembl_id'];tid=x['target_chembl_id']
        t=targets[tid]; doc=docs[did]
        entry=pub.get(doi(doc),{}) if doi(doc) else {}
        entry=entry or pmids.get(str(doc['pubmed_id']),{})
        pubtype=kind(entry)
        review=('Review' in pubtype or did=='CHEMBL5226318' or doi(doc)=='10.1021/acs.jmedchem.1c00601')
        components=t['target_components']
        single=t['target_type']=='SINGLE PROTEIN' and len(components)==1
        c=components[0] if single else {}
        symbol=join(s['component_synonym'] for s in c.get('target_component_synonyms',[]) if isinstance(s,dict) and s['syn_type']=='GENE_SYMBOL')
        details=[]
        if not single:details.append('NOT_SINGLE_PROTEIN')
        if review:details.append('SECONDARY')
        if x['potential_duplicate']:details.append('POTENTIAL_DUPLICATE')
        if x['data_validity_comment']:details.append('VALIDITY_FLAG')
        if warning(entry):details.append('PUBLICATION_ALERT')
        if re.search('inactive|not active|no inhibition',x['activity_comment'] or '',re.I):details.append('NEGATIVE_COMMENT')
        if x['standard_relation'] not in ('=',None):details.append('BOUND_OR_APPROXIMATION')
        if x['standard_value'] in ('',None):details.append('NO_STANDARD_VALUE')
        key=(name,tid)
        state='REVIEW_PRIMARY' if not details else join(details)
        out=dict(compound=name,activity_id=x['activity_id'],target=tid,label=x['target_pref_name'],type=t['target_type'],species=x['target_organism'],symbol=symbol,accession=c.get('accession',''),assay=x['assay_chembl_id'],document=did,doi=doi(doc),pmid=doc['pubmed_id'],publication_type=pubtype or doc['doc_type'],priority=int(key in keys),disposition=state,
                 measure=x['standard_type'],relation=x['standard_relation'],value=x['standard_value'],unit=x['standard_units'],assay_description=x['assay_description'],comment=x['activity_comment'],validity=x['data_validity_comment'])
        activity.append(out)
        if key in keys:bins[name,tid,did].append(out)
assert len(activity)==len({r['activity_id'] for r in activity})==8192
write('audit/ChEMBL_Activity_Audit',activity)
report=[]
for (name,tid,did),items in sorted(bins.items()):
    p=items[0]; d=docs[did]; source=keys[name,tid]
    assert did in source['document_chembl_ids'].split(';')
    decision='Original panels pending'
    if 'SECONDARY' in p['disposition']:decision='Trace original study'
    elif p['type']!='SINGLE PROTEIN':decision='No single protein assignment'
    elif not (p['doi'] or p['pmid']):decision='Source identifier needed'
    elif source['reviewed_document_chembl_id']==did:decision=source['source_status']
    elif not any(i['disposition']=='REVIEW_PRIMARY' for i in items):decision='Review assay flags before extraction'
    trace=''
    if p['doi']=='10.1021/acs.jmedchem.1c00601' and name=='Myricetin':
        decision='Secondary, original table checked once';trace='10.1038/s41598-018-22388-5'
    report.append(dict(compound=name,target=tid,symbol=p['symbol'],organism=p['species'],document=did,doi=p['doi'],pmid=p['pmid'],title=d['title'],type=p['publication_type'],decision=decision,original_doi=trace,rows=len(items),activity_ids=join(i['activity_id'] for i in items),flags=join(i['disposition'] for i in items)))
write('audit/Priority_Document_Dispositions',report)
for q in queue:
    rr=[r for r in report if r['compound']==q['compound'] and r['target']==q['target_chembl_id']]
    assert sum(r['rows'] for r in rr)==int(q['activity_rows'])
    q['metadata_dispositions']=join(r['decision'] for r in rr)
    q['indexed_doi']=join(r['doi'] for r in rr)
    q['source_check_status']='METADATA_SCREENED'
    if q['source_status']=='SOURCE_SCREEN_PENDING':q['source_status']='FULL_SOURCE_REVIEW_PENDING'
    if any(r['original_doi'] for r in rr):
        q.update(source_status='SECONDARY_TRACE_CHECKED',source_doi='10.1038/s41598-018-22388-5',source_locator_and_limit='Table 1, compound 16. Two ChEMBL values trace to a single activation experiment.',reviewed_document_chembl_id=next(r['document'] for r in rr if r['original_doi']))
write('Redox_Target_Database_Review_Queue',queue)

# MED searches can miss records classified as preprints in Europe PMC.
from datetime import datetime
esummary=get('pubmedcheckedfull')['summary']['result']
for k in esummary['uids']:
    rec=esummary[k]
    assert 'Preprint' in rec['pubtype']
    ids={i['idtype']:i['value'] for i in rec['articleids']}
    pmids[k]=dict(doi=ids['doi'],pmid=k,pmcid=ids.get('pmc',''),title=rec['title'],source='PPR',
        firstPublicationDate=datetime.strptime(rec['pubdate'],'%Y %b %d').date().isoformat())
discovery=[];omics=[];coverage=[];bio=[];bd=[]
for r in records:
    name=r['compound'];cid=r['pubchem_cid']
    assert get('identity'+cid)['records'][0]['InChIKey']==r['full_inchikey']
    pm=get('pm'+cid)['records']
    ep=get('ep'+cid)
    assert ep['hitCount']==len(ep['resultList']['result'])
    both={identifier(pmids[k]):pmids[k] for k in pm if k in pmids}
    route={k:{'PubMed'} for k in both}
    for rec in ep['resultList']['result']:
        key=identifier(rec)
        if key in both:
            rec={**rec,'pmid':rec.get('pmid') or both[key].get('pmid',''),'pmcid':rec.get('pmcid') or both[key].get('pmcid','')}
        both[key]=rec
        route.setdefault(key,set()).add('Europe PMC')
    for k in pm:
        if k not in pmids:both[k]={'pmid':k};route[k]={'PubMed'}
    for key,z in both.items():
        title=z.get('title','')
        txt=title+' '+z.get('abstractText','')
        match=join(i['Evidence ID'] for i in ev if i['Compound']==name and i['Primary DOI'].lower()==doi(z))
        tag='Check exposure and endpoints'
        if not title:tag='Metadata pending'
        elif 'retract' in warning(z).lower():tag='Exclude retraction'
        elif z.get('source')=='PPR' or 'preprint' in kind(z).lower():tag='Preprint version check'
        elif match:tag='Linked to inventory'
        elif warning(z):tag='Review publication alert'
        elif 'Review' in kind(z):tag='Citation tracking'
        elif re.search(r'\b(?:nanoparticles?|nanocarriers?|derivative|conjugate|extract|decoction|glycosides?)\b',title,re.I):tag='Verify single compound arm'
        elif re.search('CETSA|DARTS|surface plasmon|directly bind|target engagement',txt,re.I):tag='Check engagement assay'
        elif re.search('siRNA|knockdown|knockout|silencing',txt,re.I):tag='Check perturbation comparator'
        discovery.append(dict(compound=name,identifier=key,route=join(route[key]),doi=doi(z),pmid=z.get('pmid',''),pmcid=z.get('pmcid',''),date=z.get('firstPublicationDate',''),title=title,screen=tag,link=match,alert=re.sub(r'[ \t]+(?=\r?\n|$)', '', warning(z))))
    geotag='allgeo'+cid if (C/('allgeo'+cid+'.json')).exists() else 'geo'+cid
    geo=get(geotag)['records']; arr=get('array'+cid);pr=get('pride'+cid)
    for label,items in [('GEO',({'accession':i} for i in geo)),('ArrayExpress',arr['hits']),('PRIDE',pr)]:
        for i in items:omics.append(dict(compound=name,source=label,accession_or_uid=i['accession'],title=i.get('title','')))
    pc=get('bio'+cid)
    assert not pc['truncated']
    cc=collections.Counter()
    for item in pc['records']:
        data=item['Cell']
        assert data[3]==cid
        cc[data[4]]+=1
        if data[4]=='Active':
            bio.append(dict(compound=name,aid=data[0],member=data[1],sid=data[2],accession=data[5],gene_id=data[6],value_uM=data[7],measure=data[8],assay=data[9].rstrip()))
    lig=get('bdb'+cid)['summary']['getLindsByUniprotResponse']
    for item in lig.get('bdb.affinities') or []:bd.append({'compound':name,**item})
    group=[g for g in genes if g['compound']==name]
    coverage.append(dict(compound=name,cid=cid,records=sum(e['Compound']==name for e in ev),doi_count=len({e['Primary DOI'].lower() for e in ev if e['Compound']==name}),holds=sum(e['Grade']=='P' for e in ev if e['Compound']==name),human_dependency=join(g['symbol_or_label'] for g in group if g['tax_id']=='9606' and g['role']=='redox_dependency'),chembl_activities=len(r['chembl']['activities']),priority_targets=sum(q['compound']==name for q in queue),pubchem_rows=sum(cc.values()),active=cc['Active'],inactive=cc['Inactive'],inconclusive=cc['Inconclusive'],unspecified=cc['Unspecified'],bindingdb_hits=int(lig['bdb.hit']),pubmed_ids=len(pm),europepmc_hits=ep['hitCount'],merged=len(both),geo_uids=len(geo),geo_cap_reached=int(len(geo)==10000),arrayexpress=arr['totalHits'],pride=len(pr)))
write('Target_Coverage_Audit',coverage)
write('audit/Recent_Target_Search',discovery)
write('audit/Omics_Discovery',omics)
write('audit/PubChem_Active_Leads',bio)
write('audit/BindingDB_Leads',bd)
write('audit/STRING_Context',[dict(mode=m,**row) for m in ['functional','physical'] for row in get('string13'+m)['records']])
# Reuse the primary pair evidence behind panel C, including the platelet footnote.
pairlines=importlib.import_module('13_build_strong_redox_target_table').pair_experiments()
pairrefs=[]
for line in pairlines:
    if not re.match(r'^\| C\d\d',line):continue
    code,pair,endpoint,locator,link=[i.strip() for i in line.strip('|').split('|')]
    names=pair.replace('(+)-','').replace(' (footnote)','').replace('ascorbate','L-Ascorbic acid').split(' + ')
    names=[next(i['compound'] for i in records if i['compound'].lower()==n.lower()) for n in names]
    pairrefs.append(dict(code=code,first=names[0],second=names[1],observed=endpoint,locator=locator,doi=link.split('doi.org/')[-1].rstrip(')')))
assert len(pairrefs)==10
pairrefs.append(dict(code='C11',first='Catechin',second='Quercetin',
    observed='HepG2 ROS fell with the combination and each single treatment. FOXO3 interaction and IKK-alpha regulation were studied. Catechin configuration unresolved.',
    locator='Methods and Figs. 1, 2B/D, 4–5 and 7–9. HepG2: 12.5 plus 12.5 µM vs 25 µM single arms. No aqueous additivity test.',
    doi=evid['FOXO3-Q-2025-B']['Primary DOI']))
assert len({r['doi'] for r in pairrefs})==11
pairmeta={doi(p):p for p in erecs('pair_sources')}
for item in pairrefs:
    m=pairmeta[item['doi'].lower()]
    assert m['title'] and not re.search('retraction|retracted',warning(m),re.I)
    item.update(pmid=m.get('pmid',''),alert=warning(m) or 'No flag in returned metadata')
    item['review_scope']={
        'C01':'Abstract confirms both rate changes. Earlier table locator retained.',
        'C02':'Fig. 4. Laser-generated quercetin radicals and sodium ascorbate in water. This is radical repair.',
        'C03':'Abstract point 5 supports quinone reduction and enzyme inhibition. Earlier preformation locator retained.',
        'C04':'Abstract confirms partial suppression of nitrosation.',
        'C05':'Abstract confirms the superoxide comparison in platelets.',
        'C06':'Tables 3 and 5. FRAP also fell below the authors’ comparator at all three levels, by 26%, 9.1% and 13%.',
        'C07':'Table 1-I defines C as chlorogenic acid. Fig. 1 switches B and C. Use the table and corresponding results text. The authors label AC synergic within DPPH.',
        'C08':'Methods excerpt confirms peroxide and ascorbic acid conditions. Earlier figure locator retained.',
        'C09':'Journal abstract confirms destabilization at 10 mM. Earlier figure locators retained.',
        'C10':'Abstract and erratum check. The correction concerns Fig. 5, separate from the Fig. 1 observation.',
        'C11':'Primary methods and result text. Equimolar combination and equal-total single arms. Configuration unresolved.'
    }[item['code']]
    if item['code']=='C10':
        item['alert']+=' The erratum concerns the Fig. 5 platelet adhesion legend. The DCF observation uses Fig. 1.'
write('audit/Pair_Experiment_Locators',pairrefs)
def pool(name,roles):
    return {(g['tax_id'],g['entrez_gene_id']):g['symbol_or_label'] for g in genes if g['compound']==name and g['entrez_gene_id'] and g['role'] in roles and g['grade'] in 'DBCEFR'}
def overlap(x,y,roles):
    left,right=pool(x,roles),pool(y,roles)
    return join(t+'/'+left[t,k] for t,k in left.keys() & right.keys())
pairs=[]
for x,y in itertools.combinations([r['compound'] for r in records],2):
    experiments=[p for p in pairrefs if {p['first'],p['second']}=={x,y}]
    dep=overlap(x,y,{'redox_dependency'})
    shared=overlap(x,y,{'redox_dependency','readout','direct_interaction','assay','cell_engagement','lysate_engagement','pathway_mediator'})
    pairs.append(dict(compound_1=x,compound_2=y,experiment_ids=join(p['code'] for p in experiments),pair_dois=join(p['doi'] for p in experiments),shared_dependency=dep,shared_physical=overlap(x,y,{'direct_interaction','cell_engagement'}),shared_experimental=shared,assay_decision='UNTESTED',observations=' / '.join(p['observed'] for p in experiments) or 'No matched experiment in this inventory'))
assert len(pairs)==55 and sum(bool(p['pair_dois']) for p in pairs)==7
write('Pairwise_Mechanism_Evidence',pairs)
withdraw=[dict(compound=r['compound'],source=r['doi'],item=r['evidence_id'],reason=r['limit'],status=r['action'] if r['grade']=='P' else 'Outside strict input') for r in audit if r['grade'] in 'PNX']
for item,source,reason in [
('Hesperidin / VDAC3','10.1016/j.phymed.2025.157305','Check protein engagement and the VDAC3 perturbation with mitochondrial ROS in the single-compound arm.'),
('Hesperetin / PINK1','10.1007/s12035-026-06362-1','Verify compound stereochemistry, sensorgrams and functional dependence.'),
('Quercetin / ACSL4','10.1016/j.phymed.2026.158155','Obtain binding assay and lipid peroxide rescue controls in the Wilson disease study.'),
('Quercetin / ALOX5','10.1007/s12012-026-10127-6','Resolve HO-1 and ALOX5 readouts versus dependency in the cardiotoxicity study.'),
('Chlorogenic acid / AKR1B1','10.3390/molecules31183247','The 7.85 µM result is for the amide derivative. Do not assign that value to the parent.')]:
    assert source in pub
    withdraw.append(dict(compound=item.split(' / ')[0],source=source,item=item,reason=reason,status='Exclude derivative value' if source.endswith('3247') else 'Abstract lead only'))
for row in discovery:
    if row['screen']=='Exclude retraction':
        withdraw.append(dict(compound=row['compound'],source=row['doi'],item=row['title'],reason=row['alert'],status='Exclude retraction'))
write('Target_Evidence_Exclusion',withdraw)
print('records, DOI, identifiers, mapped gene pairs',len(audit),len({r['doi'] for r in audit}),sum(bool(r['reviewed_uniprot']) for r in regulatory),len({(r['tax_id'],r['entrez_gene_id']) for r in genes if r['entrez_gene_id']}))
print('priority docs, associations, activities',len({r['document'] for r in report}),len(report),sum(r['rows'] for r in report),collections.Counter(r['decision'] for r in report))
print('pubchem',sum(r['pubchem_rows'] for r in coverage),len(bio),'bdb',len(bd),'hits',len(discovery),len({i['identifier'] for i in discovery}),len({i['doi'] for i in audit if i['jats_files']}))
print('pairs with strict overlap',[(p['compound_1'],p['compound_2'],p['shared_dependency']) for p in pairs if p['shared_dependency']])
print('alerts',collections.Counter(r['correction_or_alert'] for r in audit))
