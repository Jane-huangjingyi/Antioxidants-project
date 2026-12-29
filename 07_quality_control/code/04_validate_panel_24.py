"""Verify both outputs and the local pre-release baseline without touching the old tree."""
from pathlib import Path
import re,json,csv,hashlib,zipfile,xml.etree.ElementTree as ET, itertools,collections
from PIL import Image
import sys
from urllib.parse import unquote
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'00_project'))
import panel_paths
R=panel_paths.ROOT
E=panel_paths.TAB_EVIDENCE
C=panel_paths.PATH['cache']
def read(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter='\t' if p.suffix=='.tsv' else ','))
def unique(a,k):return len(set(r[k] for r in a))
def check_evidence_counts(table):
    # Only the five combined-panel evidence tables cited in Latest_Results.md.
    eligible = [r for r in table(7) if r['solid_included'] == 'YES']
    assert collections.Counter(r['cell_state'] for r in eligible) == {'BODY_READOUT':113, 'FUNCTIONAL':8}
    assert unique(eligible, 'candidate_id') == 18
    assert sum(r['doi']=='DOI_NOT_LOCATED' for r in table(4)) == 2
    sets = []
    for rows, field in [(table(3), 'doi'), (table(4), 'doi'), (eligible, 'dois'),
                        (table(12), 'doi'), (table(18), 'doi')]:
        ids = {unquote(s.strip()).casefold() for r in rows for s in r[field].split(';')
               if s.strip().startswith('10.')}
        assert all(re.fullmatch(r'10\.\d{4,9}/\S+', s) for s in ids)
        sets.append(ids)
    assert list(map(len, sets)) == [14, 42, 84, 105, 15]
    times = collections.Counter(itertools.chain.from_iterable(sets))
    assert len(times) == 197 and sum(n > 1 for n in times.values()) == 52
    pairs = table(13)
    overlap = [float(r['jaccard']) for r in pairs if r['jaccard']]
    assert len(overlap) == 153 and sum(j > 0 for j in overlap) == 128
    assert sum(bool(r['shared_dependency']) for r in pairs) == 7
    assert not any(r['shared_binding'] for r in pairs)
    print('Combined evidence passed | 197 distinct DOIs in five tables | 52 in multiple tables')

def check_node_sharing(roles, root):
    # Check each plotted point and its source links independently of the R grouping.
    source = collections.defaultdict(list)
    for r in roles:
        key = (r['tax_id'].strip(), r['gene_id'].strip())
        if all(key):
            source[key].append(r)
    rows = read(panel_paths.audit_dir('all_24') / '25_gene_node_sharing.csv')
    dots = root.findall('.//{*}circle')
    assert len(rows) == len(dots) == len(source) == 136
    assert {(r['tax_id'], r['gene_id']) for r in rows} == set(source)
    freq = collections.Counter()
    for i, (row, dot) in enumerate(zip(rows, dots)):
        tax, gene = row['tax_id'], row['gene_id']
        records = source[tax, gene]
        names = {r['compound'].strip().casefold() for r in records}
        degree = len(names)
        freq[degree] += 1
        assert row['group'] == ('Single' if degree == 1 else 'Shared')
        assert row['symbol'] == records[0]['symbol']
        assert set(row['compounds'].casefold().split(' | ')) == names
        assert set(row['dois'].split(' | ')) == {r['doi'].lower() for r in records}
        assert set(row['evidence_ids'].split(' | ')) == {r['evidence_id'] for r in records}
        assert set(row['compound_sources'].casefold().split(' | ')) == {
            ' / '.join((r['compound'].strip(), r['evidence_id'], r['doi'])).casefold() for r in records}
        assert (int(row['dot']), int(row['grid_row']), int(row['grid_column'])) == (i+1, i//17+1, i%17+1)
        assert dot.attrib['id'] == f'gene-{tax}-{gene}'
        assert int(dot.attrib['data-compounds']) == int(row['compound_count']) == degree
    assert freq == {1:106, 2:15, 3:9, 5:1, 6:2, 8:2, 9:1}
    for degree in range(2, 10):
        labels = root.find(f".//{{*}}g[@id='degree-{degree}']").findall('{*}text')
        assert (int(labels[0].text), int(labels[-1].text)) == (degree, freq[degree])
    print('Gene sharing passed | 136 points and source lists | 106 single and 30 shared nodes')

expected=json.loads((panel_paths.PATH["qc"]/"audit/view_hashes.json").read_text(encoding="utf8"))["tables"]
def view_hash(mode):
    h=hashlib.sha256()
    for k in range(1,25):
        rows=panel_paths.table_rows(k,mode)
        h.update(json.dumps(rows,ensure_ascii=False,separators=(',',':')).encode('utf8'))
    return h.hexdigest()
orig=read(E/'07_pathway_framework_matrix.csv')
assert len(orig)==240
ledger=read(panel_paths.asset('path_search.csv'))
assert len(set((x['cid'],x['path']) for x in ledger))==240
assert sum(int(x['retrieved']) for x in ledger)==2854
assert all(len(x['pmids'].split())==int(x['metadata'])==min(int(x['hits']),15) for x in ledger)
assert {v for x in ledger for v in x['pmids'].split()}=={r['pmid'] for r in read(panel_paths.asset('path_identifiers.csv'))}
assert len(read(panel_paths.asset('path_identifiers.csv')))==1828
assert unique(read(panel_paths.asset('search_ledger.csv')),'identifier')==484
assert len(read(panel_paths.asset('title_flags.csv')))==6
assert len(read(panel_paths.asset('omissions.csv')))==339
assert all(r['site'] and r['doi'].startswith('10.') for r in read(panel_paths.asset('studies.tsv')))
for r in read(panel_paths.asset('studies.tsv')):
    if r['scope']!='Full text':continue
    f=C/(r['site'].split(',')[0]+'.xml')
    if f.exists():assert r['doi'].lower() in f.read_text(encoding='utf8').lower(),r['ref']
old12={r['candidate_id'] for r in orig}
for mode,n in [('added_12',12),('all_24',24)]:
    assert view_hash(mode)==expected[mode],mode
    def table(k):return panel_paths.table_rows(k,mode)
    assert len(list(panel_paths.audit_dir(mode).glob('*.csv')))==(4 if n==12 else 23)
    p=table(21);cs={r['compound'] for r in p}
    assert unique(p,'id')==unique(p,'CID')==len(cs)==n
    ids={r['id'] for r in p if r['model_status']=='Stable'}
    assert ids==(set() if n==12 else old12)
    mat=table(7)
    if n==24:
        check_evidence_counts(table)
        assert mat[:240]==orig
        assert table(4)[:28]==read(E/'04_candidate_in_vivo_mechanism_evidence.csv')
        assert table(5)[:55]==read(E/'05_compound_pathway_inventory.csv')
    new=[x for x in table(4) if x['observation_id'].startswith(('V','M0','M1'))]
    assert all(x['human_review_status']=='NOT_REVIEWED' and x['change_applied']=='NO' for x in new)
    assert len(mat)==n*20 and sum(r['solid_included']=='YES' for r in mat)==(16 if n==12 else 121)
    assert len(table(22))==n*3
    assert sum(int(x['observations_in_panel']) for x in table(3))==len(table(20))==(25 if n==12 else 74)
    assert set(r['doi'] for r in table(20))==set(r['doi'] for r in table(3))
    for r in p:
        rows=[x for x in table(20) if x['id']==r['id']]
        assert len(rows)==int(r['obs'] or 0) and unique(rows,'doi')==int(r['reports'] or 0)
        assert bool(rows)==bool(r['rank'])
    target={r['ref']:r for r in table(12)}
    assert len(target)==len(table(12))==(36 if n==12 else 119)
    assert unique(table(12),'doi')==(32 if n==12 else 105)
    assert all(x['doi']==target[x['ref']]['doi'] and x['site']==target[x['ref']]['site'] for x in table(9))
    for x in table(15):
        assert target[x['evidence_id']]['doi'].lower()==x['doi'].lower()
    assert len(table(10))==(20 if n==12 else 146)
    assert len(table(11))==len(table(15))==(48 if n==12 else 269)
    for x in table(17):assert float(x['hit_n'])>=2 and float(x['bh_fdr'])<=.05
    pairs=table(13)
    def keys(rows):return {frozenset([x['a'],x['b']]) for x in rows}
    assert keys(pairs)==set(map(frozenset,itertools.combinations(cs,2)))
    assert keys([x for x in pairs if int(x['source_count'])])==keys(table(18))
    assert all(r['planned_assay']=='Untested' for r in pairs)
    assert sum(x['status']=='Hold arithmetic' for x in table(19))==(2 if n==12 else 3)
    assert len(keys(table(18)))==(2 if n==12 else 17)
    for q in pairs:
        names={q['a'].lower(),q['b'].lower()}
        first,last=[{x['pathway_code'] for x in mat if x['compound'].lower()==name and x['solid_included']=='YES'} for name in names]
        assert q['jaccard']==(str(round(len(first&last)/len(first|last),5)) if first and last else '')
    book=panel_paths.PATH['tables']/('Added_12_Evidence.xlsx' if n==12 else 'All_24_Evidence.xlsx')
    with zipfile.ZipFile(book) as z:
        assert z.testzip() is None
        ws=[k for k in z.namelist() if re.fullmatch(r'xl/worksheets/sheet\d+.xml',k)]
        assert len(ws)==27,len(ws)
        assert all(b't="e"' not in z.read(k) for k in ws)
        assert sum(z.read(k).count(b'HYPERLINK(') for k in ws)>200
    figs=list((panel_paths.PATH['figures']/mode).glob('*.svg'))
    expected_figs={'01_pathway_atlas','02_rank_stability','03_pair_evidence','04_target_routes','05_pathway_tests'}
    if n==24:expected_figs.add('06_gene_node_sharing')
    assert {f.stem for f in figs}==expected_figs
    for f in figs:
        root=ET.parse(f).getroot()
        if f.stem=='06_gene_node_sharing':check_node_sharing(table(15),root)
        texts=root.findall('.//{*}text');labels=[x.text for x in texts]
        assert len(labels)>30 and not root.findall('.//{*}image')
        assert not any(x in ('b','\ufffd','NA') for x in labels)
        assert all(0<=float(x.attrib['x'])<=float(root.attrib['viewBox'].split()[2]) and 0<=float(x.attrib['y'])<=float(root.attrib['viewBox'].split()[3]) for x in texts)
        if f.name.startswith(('01','02','03','04')):assert cs<=set(labels),cs-set(labels)
        with Image.open(f.with_suffix('.png')) as png:
            assert min(png.size)>1200
            png.verify()
    print(mode,'passed',len(mat),'pathway cells',len(pairs),'pairs',len(ws),'worksheets',len(figs),'figure pairs')
overview = panel_paths.PATH['selection_figures'] / 'dietary_antioxidant_workflow.svg'
workflow = ET.parse(overview)
assert not workflow.findall('.//{*}image')
assert {'Dietary sources', 'Bioactive compounds', 'Evidence-based screening',
        'High-throughput validation', 'Planned robotic testing'} <= {t.text for t in workflow.findall('.//{*}text')}
with Image.open(overview.with_suffix('.png')) as png:
    assert png.size == (5184, 1476)
    png.verify()
docs=[R/'README.md',R/'Latest_Results.md',R/'06_manuscript/result/index.md',
      panel_paths.PATH['selection']/'Methods_and_findings.md',panel_paths.PATH['qc']/'QC.md',
      *panel_paths.PATH['documents'].glob('*.md')]
for folder in ('02_identity_and_evidence','03_candidate_selection','06_manuscript','07_quality_control'):
    docs.append(R/folder/'README.md')
for doc in docs:
    for to in re.findall(r'\]\(([^()]+)\)',doc.read_text(encoding='utf-8-sig')):
        if '://' not in to and not to.startswith('#'):
            assert (doc.parent/to.split('#')[0]).exists(),(doc,to)
print('QC passed | 48 tables checked using two cohort hashes | local links verified')
