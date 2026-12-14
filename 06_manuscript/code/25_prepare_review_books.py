"""Prepare typed scientific tables from authoritative CSVs. Run after 23 and 24."""
import json,csv,re
from pathlib import Path
root=Path(__file__).resolve().parents[2]
T=root/'06_manuscript/result/table/evidence'
C=root/'download_raw/12_target_update_2026-12-12'
C.mkdir(parents=True,exist_ok=True)
def read(file):
    with (T/(file+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def sheet(name,title,rows,fields='',num=''):
    fields=fields.split('|') if fields else list(rows[0])
    def val(x,k):
        if not x:return None
        if k in num.split():return int(x) if x.isdigit() else float(x)
        return re.sub(r'\s+',' ',x)
    data=[[val(r[k],k) for k in fields] for r in rows]
    return dict(name=name,title=title,header=[k.replace('_',' ').capitalize() if '_' in k or k.islower() else k for k in fields],fields=fields,data=data)
summary=read('Target_Coverage_Audit')
ev=read('Redox_Target_Evidence')
audit=read('audit/Source_and_Eligibility_Checks')
genes=read('Gene_Regulation_Inventory')
allterms=read('Redox_Target_Pathway_Pilot')
terms=[r for r in allterms if r['cohort'] in ['redox_dependency','protective_human_sensitivity','human_result_text','human_protective_result_text'] and int(r['hit_n'])>=2]
terms.sort(key=lambda r:(r['cohort']!='redox_dependency',r['tax_id']!='9606',r['source']!='KEGG',float(r['bh_fdr'] or 2)))
overview=sheet('Coverage','Target evidence across eleven compounds',summary,'compound|records|doi_count|holds|human_dependency|priority_targets|chembl_activities|pubchem_rows|pubmed_ids|europepmc_hits|merged','records doi_count holds priority_targets chembl_activities pubchem_rows pubmed_ids europepmc_hits merged')
allgrades={e['Grade']:e['Evidence type'] for e in ev}
notes=[dict(code=k,meaning=v) for k,v in sorted(allgrades.items())]+[
 dict(code='Records',meaning='Includes unresolved and context records. Each report counts once per compound in the DOI column.'),
 dict(code='Human dependency',meaning='Human models with redox outcomes under perturbation. This includes pro-oxidant responses in cancer cells.'),
 dict(code='Mapped roles',meaning='Gene names index the measured role. Each direction refers to a study arm. Read the role before assigning an effect to a gene.'),
 dict(code='Merged',meaning='Unique recent search identifiers within a compound. Discovery counts do not represent reviewed papers.'),
 dict(code='Source scope',meaning='Source checks distinguish primary text, PDF text or panels, captions, structures and abstracts. Earlier figure references are retained when only the abstract was accessible.')]
books={
'Antioxidant_Target_Evidence':[overview,
sheet('Studies','Study evidence and experimental limits',ev,'Compound|Grade|Protein or pathway|Primary DOI|Direction|Experiment or model|Endpoint and limit|Original source location|Protein location|Evidence ID|Figure A row|Review batch|PubChem CID|Publication year'),
sheet('Mapped roles','Species, gene identity and experimental role',genes,'compound|target|organism|role|grade|gene_id|reviewed_uniprot|doi|evidence_id|scope|locator|study_direction'),
sheet('Source checks','Publication checks and scope of review',audit,'compound|evidence_id|new_review_scope|doi|pmid|title|index|correction_or_alert|jats_files|locator|first_public_date|index_year|citation_year'),
sheet('Structures','Ligand and species checks for deposited structures',read('audit/Structure_and_Ligand_Checks'),num='resolution_A'),
sheet('Open decisions','Holds, exclusions and source leads',read('Target_Evidence_Exclusion')),
sheet('Priority sources','ChEMBL source screening by compound and target',read('audit/Priority_Document_Dispositions'),'compound|symbol|organism|decision|doi|original_doi|document|target|title|rows|flags|activity_ids','rows'),
sheet('Definitions','How to interpret an evidence record',notes)],
'GO_KEGG_Enrichment':[
sheet('Human MAPK','Sensitivity of the human MAPK result', [r for r in allterms if r['term_id']=='hsa04010'],'cohort|hit_genes|hit_n|bh_fdr|p_value|fold_enrichment|term_id','hit_n bh_fdr p_value fold_enrichment'),
sheet('Cohorts','Input genes and statistical background',read('Redox_Target_Pathway_Coverage'),'cohort|tax_id|source|input_n|annotated_n|tested_terms|fdr_005_and_at_least_2_hits|background_n|status|input_symbols|unannotated_symbols','input_n annotated_n tested_terms fdr_005_and_at_least_2_hits background_n'),
sheet('Dependency terms','Dependency sets with at least two annotated genes',terms,'cohort|tax_id|source|term_name|bh_fdr|hit_genes|hit_n|term_size|fold_enrichment|p_value|term_id','hit_n term_size fold_enrichment bh_fdr p_value'),
sheet('Cohort definitions','How to interpret a cohort',[
 dict(cohort='redox_dependency',definition='Perturbation of a named gene or protein with a redox readout. Includes protective and pro-oxidant responses.'),
 dict(cohort='human_result_text',definition='Exclude three human papers checked only at abstract level on this pass. Nine reports remain.'),
 dict(cohort='protective_human_sensitivity',definition='Omit the two pro-oxidant cancer records from the human dependency input.'),
 dict(cohort='human_protective_result_text',definition='Apply both exclusions. SIRT3 and HSPB1 drop out. Eight reports remain.'),
 dict(cohort='redox_dependency_plus_interaction',definition='Adds direct interactions and cell engagement. No direction of action is inferred.'),
 dict(cohort='physical_engagement_only',definition='Mapped interactions or cell engagement in the specified evidence subset.'),
 dict(cohort='downstream_readouts',definition='Expression or response markers.'),
 dict(cohort='experimental_union',definition='Adds measured markers, assays, lysate engagement and pathway mediators to the interaction and dependency sets.')]),
sheet('DOI deletion','Human dependency after excluding each paper',read('Redox_Target_Pathway_Leave_One_DOI_Out'),'removed_doi|source|input_n|input_symbols|significant_terms|tested_terms','input_n tested_terms'),
sheet('Gene deletion','Sensitivity of the significant human terms',read('Redox_Target_Pathway_Leave_One_Gene_Out'),num='full_bh_fdr retained_hit_n retained_bh_fdr retained_two_hit_threshold')],
'Pairwise_Mechanism_Evidence':[
sheet('Pairs','Pair experiments and shared genes in separate studies',sorted(read('Pairwise_Mechanism_Evidence'),key=lambda r:(not r['experiment_ids'],not r['shared_dependency'])),'compound_1|compound_2|experiment_ids|shared_dependency|observations|assay_decision|shared_experimental|shared_physical|pair_dois'),
sheet('Experiments','Pair comparisons under the reported conditions',read('audit/Pair_Experiment_Locators')),
sheet('Dependency','Single-compound interventions by organism',[r for r in genes if r['role']=='redox_dependency'],'compound|target|organism|doi|scope|locator|evidence_id')]}
for tabs in books.values():
 for tab in tabs:
    print(tab['name'],len(tab['data']))
(C/'books.json').write_text(json.dumps(books,ensure_ascii=False),encoding='utf8')
