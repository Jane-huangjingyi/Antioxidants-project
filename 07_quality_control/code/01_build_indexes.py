"""English navigation and role indexes, without copying the scientific tables they describe."""
from pathlib import Path
import sys,csv,subprocess,os,json
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'00_project'))
from pipeline_io import *
def walk(p):
 for q in p.iterdir():
  if q.name in {'node_modules','.runtime_chem','.venv','library','local_library','phase2_r_partial_library','__pycache__','.git','.q','previews','local'} or getattr(q,'is_junction',lambda:False)() or q.is_symlink():continue
  if q.is_dir():yield from walk(q)
  elif q.is_file():yield q
def build_file_index():
 files=[]
 for p in walk(ROOT):
  rel=p.relative_to(ROOT).as_posix()
  if p.name.endswith('.log'):continue
  files.append({'path':rel,'role':'CODE' if p.suffix in {'.py','.R','.mjs'} else 'DOCUMENTATION' if p.suffix=='.md' else 'GENERATED_FIGURE' if p.suffix in {'.svg','.png'} else 'CONFIG_OR_SCIENTIFIC_TABLE','sha256':sha(p),'step':rel.split('/')[0]})
 files=[r for r in files if r['path'] not in {'07_quality_control/workflow_qc.json','07_quality_control/Workflow_QC.md'}]
 files.sort(key=lambda r:r['path'])
 local = ROOT/'07_quality_control/local'
 local.mkdir(exist_ok=True)
 write_csv(local/'file_index.csv',files)
 return len(files)

if '--files-only' in sys.argv:
 print(f'Current file navigation rebuilt: {build_file_index()} files; local runtimes excluded.')
 raise SystemExit(0)

source_rows=[]
source_manifest=read_json(ROOT/'02_identity_and_evidence/source_manifest.json')
def source_priority(role):
 for index,prefix in enumerate(['SCIENTIFIC_SOURCE_TABLE','FROZEN_REFERENCE','MECHANISM_SOURCE','ORIGINAL_LITERAL','IDENTITY_REFERENCE','METHOD_QC','BIBLIOGRAPHIC','DATED_JOURNAL','DATED_FULL','SCIENTIFIC_ASSESSMENT','SCIENTIFIC_PREPARATION','DATED_SCIENTIFIC_DEVELOPMENT','LOCAL_SOURCE']):
  if role.startswith(prefix):return index
 return 20
source_manifest['records'].sort(key=lambda r:(source_priority(r['role']),r['path']))
roles={r['path']:r['role'] for r in source_manifest['records']}
write_csv(ROOT/'06_manuscript/result/table/evidence/source_document_index.csv',[{'source_file':r['path'],'scientific_role':r['role'],'sha256':r['sha256'],'bundled':r['bundled'],'available_here':(ROOT/r['path']).exists(),'interpretation':r['interpretation']} for r in source_manifest['records']])
for entry in source_manifest['records']:
 p=ROOT/entry['path']
 if not p.exists():continue
 if p.suffix.lower()!='.csv':continue
 rel=p.relative_to(ROOT).as_posix()
 try:
  with p.open(encoding='utf-8-sig',newline='') as f:r=csv.reader(f);headers=next(r,[]);n=sum(1 for _ in r)
  role=roles[rel]
  if '/archive/' in rel or '/checkpoints/' in rel:role='HISTORICAL_OR_CHECKPOINT_NOT_NEW_INDEPENDENT_EVIDENCE'
  if '/dryrun/' in rel or '/rebuild_check/' in rel:role='ISOLATED_REHEARSAL_OR_REBUILD_NOT_PRODUCTION'
  if '/provenance/Literature_Screening_Publication_' in rel:role='CANDIDATE_PUBLICATION_METADATA_NOT_FULLTEXT_EVIDENCE'
  source_rows.append({'source_file':rel,'record_count':n,'role':role,'sha256':sha(p),'field_names':'; '.join(headers)})
 except (UnicodeError,csv.Error) as e:source_rows.append({'source_file':rel,'record_count':'','role':'READ_ERROR_REQUIRES_REVIEW','sha256':sha(p),'field_names':type(e).__name__})
source_rows.sort(key=lambda r:(source_priority(r['role']),r['source_file']))
write_csv(ROOT/'06_manuscript/result/table/evidence/source_file_index.csv',source_rows)
fig=[]
SEL_GEN={'stability_orac_dualaxis':'03_candidate_selection/code/33_render_combined_dualaxis.R','stability_ranking_with_values':'03_candidate_selection/code/31_render_stability_values.R','stability_priority_ranking':'03_candidate_selection/code/28_render_stability_ranking.R','capacity_evidence_funnel':'03_candidate_selection/code/21_render_capacity_funnel.R','capacity_queue_oa_extraction':'03_candidate_selection/code/13_render_queue_extraction.R','capacity_queue_scope_triage':'03_candidate_selection/code/10_render_queue_triage.R','capacity_queue_studytype':'03_candidate_selection/code/18_render_queue_studytype.R','capacity_update_carthamus':'03_candidate_selection/code/07_render_capacity_update.R'}
for base in ['main','selection','evidence','supplementary']:
 for p in sorted((ROOT/'06_manuscript/result/figure'/base).rglob('*.png')):
  svg=p.with_suffix('.svg')
  assert svg.exists(),p
  if base=='selection':
   role='CAPACITY_SELECTION_FIGURE'; generator=SEL_GEN.get(p.stem,'03_candidate_selection/code')
  elif base=='evidence':
   role='PATHWAY_EVIDENCE_FIGURE'; generator='02_identity_and_evidence/code'
  elif base=='main':
   main_gen={'figure1_A.flow_chart':('WORKING_MANUSCRIPT_FIGURE','06_manuscript/code/06_render_screening_workflow.R'),'figure1_B.evidence_screening_and_ranking':('WORKING_MANUSCRIPT_FIGURE','06_manuscript/code/04_render_figure1.R'),'figure1_C.pathway_framework':('WORKING_MANUSCRIPT_FIGURE','06_manuscript/code/07_render_figure1_C_pathway.R'),'figure2_stability_orac_dualaxis_2026-11-30':('MAIN_SELECTION_RANKING_FIGURE','03_candidate_selection/code/33_render_combined_dualaxis.R')}
   role,generator=main_gen.get(p.stem,('WORKING_MANUSCRIPT_FIGURE','06_manuscript/code'))
  else:
   role='WORKING_MANUSCRIPT_PANEL' if p.stem.startswith(('figure1-', 'figure2-')) else 'VERIFIED_SOURCE_DIAGNOSTIC' if p.stem in {'Verified_Source_Heldout','Verified_Source_Order_Sensitivity','Reviewed_Capacity_Heldout','Reviewed_Capacity_Order_Sensitivity'} else 'EVIDENCE_MODEL_DIAGNOSTIC' if p.stem in {'Evidence_Model_Heldout','Evidence_Model_Order_Sensitivity'} else 'SIMULATED_ENDPOINT_DIAGNOSTIC' if p.stem=='Capacity_Kinetics_Toy_Diagnostic' else 'EXPLORATORY_MODEL_DIAGNOSTIC' if p.stem in {'Model_Heldout_Predictions','Model_Scaffold_Errors','Model_Order_Stability'} else 'DESCRIPTIVE_BASELINE' if p.stem.startswith('Figure_') else 'SUPPLEMENTARY_PRESERVED_CONSTRUCT'
   figure_generators = {
    'WORKING_MANUSCRIPT_PANEL':'06_manuscript/code/02_render_manuscript_panels.R',
    'VERIFIED_SOURCE_DIAGNOSTIC':'render_verified_source_diagnostics.R',
    'EVIDENCE_MODEL_DIAGNOSTIC':'render_evidence_model.R',
    'SIMULATED_ENDPOINT_DIAGNOSTIC':'render_endpoint_simulation.R',
    'EXPLORATORY_MODEL_DIAGNOSTIC':'render_model_diagnostics.R',
    'DESCRIPTIVE_BASELINE':'render_manuscript_figures.R',
    'SUPPLEMENTARY_PRESERVED_CONSTRUCT':'render_historical_figures.R',
   }
   generator = figure_generators[role]
   if role != 'WORKING_MANUSCRIPT_PANEL':
    generator = '04_05_experimental_validation/code/figure_support/' + generator
   if p.stem=='figure1_C_pathway_upset': role,generator=('SUPPLEMENTARY_PATHWAY_ANALYSIS','06_manuscript/code/07_render_figure1_C_pathway.R')
   if p.stem.startswith(('figure1-','figure2-')): role='SUPPLEMENTARY_COMPONENT_PREVIEW'
  fig.append({'figure_name':p.stem,'role':role,'png_path':p.relative_to(ROOT).as_posix(),'svg_path':svg.relative_to(ROOT).as_posix(),'generator':generator,'png_sha256':sha(p),'svg_sha256':sha(svg)})
write_csv(ROOT/'07_quality_control/result/qc/table/audit/figure_export_registry.csv',fig)
if '--figures-only' in sys.argv:
 print(f'Figure registry rebuilt: {len(fig)} figure pairs.')
 raise SystemExit(0)
def git(*args):
 try:return subprocess.check_output(['git',*args],cwd=ROOT,encoding='utf8',stderr=subprocess.DEVNULL).strip()
 except (OSError,subprocess.CalledProcessError):return ''
branches=[];base='c6bca4d13e33cf2ce7d1bae7e3d45e69cf4b23b4'
for line in git('for-each-ref','--format=%(refname:short)|%(objectname)|%(upstream:short)','refs/heads').splitlines():
 name,tip,upstream=line.split('|');contained=subprocess.run(['git','merge-base','--is-ancestor',tip,base],cwd=ROOT,stderr=subprocess.DEVNULL).returncode==0
 count=git('rev-list','--count',base+'..'+tip)
 branches.append({'branch':name,'tip_at_audit':tip,'upstream':upstream,'contained_in_layout_baseline':contained,'unique_commits_vs_layout_baseline':int(count) if count else None,'action':'KEEP_AS_TRACEABLE_ANCESTOR_NO_REPEAT_MERGE' if contained else 'ACTIVE_WORKFLOW_BRANCH_OR_NEW_WORK_REVIEW_REQUIRED'})
write_json(ROOT/'07_quality_control/result/qc/table/audit/branch_inventory.json',{'audit_date':AS_OF,'baseline_commit':base,'current_branch':git('branch','--show-current'),'main_tip_at_audit':git('rev-parse','main'),'branches':branches})
lines=['# Git workflow and branch interpretation','',f'The current working branch is `{git("branch","--show-current")}`. The reorganization starts from `{base}`; the earlier review, governance and Track B branches are contained in that baseline. Their approvals and HOLD states remain as recorded. A branch name is not a scientific approval.','', '## Current handling','', 'Use the current workflow branch as the single active checkout for this task. Do not merge each old branch again: the branch inventory reports whether its tip is already an ancestor. Preserve old branch names as traceable milestones; none is deleted automatically. The new organization is committed once after QC.','', f'At audit, local main pointed to `{git("rev-parse","main")}`. Main was older than the reviewed working chain. This task does not silently merge or reset main, change remote defaults, or authorize database migration. After explicit integration approval, a fast-forward is sufficient if main has not diverged:','', '```sh','git fetch origin','git switch main','git merge --ff-only codex/food-candidate-manuscript-workflow-20261105','git push origin main','```','', 'Those integration commands are instructions, not operations performed by this task. If `--ff-only` fails, inspect divergence and resolve deliberately; do not force-push. For a fresh clone before main integration:','', '```sh','git switch --track origin/codex/food-candidate-manuscript-workflow-20261105','python run_pipeline.py --tables-only','```','', 'Future changes should use one purpose-specific branch from the agreed current authority, retain source baselines, and commit only reviewed scope. See `07_quality_control/result/qc/table/audit/branch_inventory.json` for actual tips and containment.']
workflow_path=ROOT/'00_project/Git_Workflow.md'
workflow_text='\n'.join(lines)+'\n'
if not workflow_path.exists() or workflow_path.read_text(encoding='utf-8-sig') != workflow_text:
 workflow_path.write_text(workflow_text,encoding='utf8')
print(f'Indexes: {len(source_rows)} source tables, {len(fig)} figure pairs; branch ancestry recorded.')
