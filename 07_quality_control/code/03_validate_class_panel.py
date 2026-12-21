"""Validate the distributed panel with Python's standard library, offline."""
from pathlib import Path
from itertools import combinations
from collections import Counter
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import csv, json, struct, re

import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'00_project'))
import panel_paths
repo=panel_paths.ROOT
base=panel_paths.PATH['selection']
out=panel_paths.PATH['selection_tables']
fig=panel_paths.PATH['selection_figures']
qc=json.loads((panel_paths.PATH['qc']/'replay.json').read_text(encoding='utf-8'))
for path,sha in qc['files'].items():
    assert panel_paths.panel_text_sha256(repo/path)==sha,path
panel=panel_paths.read_rows(panel_paths.PANEL)
sensitivity=panel_paths.read_rows(panel_paths.PATH['model']/'deletion_sensitivity.csv')
assert len(panel)==len({r['key'] for r in panel})==len({r['CID'] for r in panel})==24
assert Counter(r['family'] for r in panel)==qc['class_size']
assert sum(r['route'] not in ('Reserve','Reference') for r in panel)==21
assert sum(bool(r['rank']) for r in panel)==20
assert sum(int(r['obs']) for r in panel)==74
assert len(sensitivity)==51 and Counter(r['impact'] for r in sensitivity)==qc['historical']['by_deletion_rule']
assert {r['id'] for r in sensitivity if r['impact']=='Only original'}=={'AFF-0052','AFF-0076'}
assert {r['id'] for r in sensitivity if r['impact']=='Only alternative'}=={'AFF-0030','AFF-0003'}
assert all(x['rank']==str(i+1) for i,x in enumerate(sorted(sensitivity,key=lambda v:int(v['rank']))))
assert all(x['rank'] or not x['fit'] for x in panel)
assert qc['released_pairs']==0 and qc['linked_pairs']==16 and qc['held_mixture_rows']==3
names=[r['compound'] for r in panel]
sheet_rows=dict(zip(('Panel','Water and identity','Evidence','ORAC observations','Mechanisms','Pathways',
                     'Mixtures','Pairs','Original pool','Search','Rank sensitivity'),(24,24,73,74,103,14,24,276,193,24,51)))
with ZipFile(out/'Aqueous_Class_Panel.xlsx') as z:
    assert z.testzip() is None
    def xml(p):return ET.fromstring(z.read('xl/'+p+'.xml'))
    assert [x.get('name') for x in xml('workbook').findall('.//{*}sheet')]==list(sheet_rows)
    strings=[''.join(t.itertext()) for t in xml('sharedStrings').findall('{*}si')]
    def cells(row):
        def get(c):
            v=c.findtext('{*}v')
            return strings[int(v)] if c.get('t')=='s' else v
        return {re.sub('[0-9]','',c.get('r')):get(c) for c in row.findall('{*}c')}
    book={}
    formulas=Counter()
    for i,(name,n) in enumerate(sheet_rows.items(),1):
        sheet=xml(f'worksheets/sheet{i}')
        assert sheet.find('.//{*}pane') is not None
        assert sheet.find('.//{*}tablePart') is not None
        assert xml(f'tables/table{i}').find('{*}autoFilter') is not None
        assert not sheet.findall('.//{*}c[@t="e"]'),name
        for f in sheet.findall('.//{*}f'):
            assert '#REF!' not in f.text
            formulas[f.text.split('(')[0]]+=1
        rows=sheet.findall('.//{*}row')
        assert len(rows)==n+1,name
        book[name]=list(map(cells,rows[1:]))
    assert formulas=={'HYPERLINK':298,'AVERAGE':24},formulas
    assert [r['A'] for r in book['Panel']]==names
    assert {r['A'] for r in book['Mechanisms']}==set(names)
    pairs=book['Pairs']
    assert {(r['A'],r['B']) for r in pairs}==set(combinations(names,2))
    assert sum(r['C']!='Open' for r in pairs)==16 and all(r['F']=='Untested' for r in pairs)
    assert len({r['E'] for r in book['ORAC observations']})==14
    assert all(r['G'] and r['E'].startswith('10.') for r in book['ORAC observations'])
    assert {r['A'] for r in book['Evidence']} >= {r[f] for r in panel for f in ['food_key','aging_key','water_key']}
    for t,col in [('Evidence','F'),('Mechanisms','F'),('Mixtures','M')]:
        assert all(re.match(r'^(10[.]\d{4,9}/\S+|https://\S+)$',e[col]) for e in book[t]),t
    for r in book['Mixtures']:
        assert abs((float(r['K'])+float(r['L']))/2-float(r['G']))<1e-7
        assert (abs(float(r['F'])-float(r['G']))>1)==(r['I']=='Hold arithmetic')
    assert sum(r['I']=='Hold arithmetic' for r in book['Mixtures'])==3
svg=ET.parse(fig/'aqueous_class_panel.svg')
labels=[n.text or '' for n in svg.findall('.//{*}text')]
assert all(any(name in x for x in labels) for name in names)
assert not svg.findall('.//{*}image')
png=(fig/'aqueous_class_panel.png').read_bytes()
assert png[:8]==bytes.fromhex('89504e470d0a1a0a') and struct.unpack('>II',png[16:24])==(2640,2530)
for doc in [base/'Methods_and_findings.md',repo/'Latest_Results.md',repo/'03_candidate_selection/README.md']:
    for path in re.findall(r'\]\(([^)]+)\)',doc.read_text(encoding='utf8')):
        if path.startswith(('https:', 'http:', '#')):continue
        if doc.parent==base or '13_aqueous_class_expansion/' in path:
            assert (doc.parent/path.split('#')[0]).exists(),path
print(f"PASS | {len(qc['files'])} input hashes | 51 ranks | 24 identities | 11 tabs | {sum(formulas.values())} formulas | 276 pairs | {len(labels)} SVG labels | PNG | links")
