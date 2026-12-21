"""Optional update. Log discovery queries separately from curated experimental evidence."""
from pathlib import Path
import csv, json, re, sys, time
import urllib.request, urllib.parse
from datetime import datetime, timezone

sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'00_project'))
import panel_paths
CACHE=panel_paths.PATH['class_cache']
CACHE.mkdir(parents=True,exist_ok=True)
names='quercetin|myricetin|kaempferol|catechin|epicatechin|epigallocatechin|hesperetin|hesperidin|naringenin|genistein|daidzein|glycitein|daidzin|p-coumaric acid|chlorogenic acid|caffeic acid|ferulic acid|gallic acid|syringic acid|protocatechuic acid|glutathione|carnosine|anserine|ascorbic acid'.split('|')
scopes={'aging':'(senescence OR lifespan OR longevity OR healthspan OR senolytic OR "aging mice")',
        'solution':'(solubility OR "aqueous stability" OR "water solubility")',
        'redox':'(ORAC OR "oxygen radical absorbance" OR "radical scavenging" OR "oxidative stress")',
        'pairs':'(synergism OR synergistic OR antagonism OR antagonistic OR combination OR mixtures) AND (antioxidant OR oxidation OR radical)'}
def fetch(term):
    url='https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+urllib.parse.urlencode(dict(query=term,format='json',pageSize=30,resultType='core'))
    with urllib.request.urlopen(url,timeout=25) as response:
        doc=json.load(response)
    fields='id source doi title pubYear abstractText'.split()
    return dict(query=term,time=datetime.now(timezone.utc).isoformat(),hits=doc['hitCount'],
                records=[{k:r.get(k,'') for k in fields} for r in doc['resultList']['result']])
if __name__=='__main__':
    # The deposit only uses the aging search. Other routes are optional lead discovery.
    requested=sys.argv[1:] or ['aging']
    for scope in requested:
        phrase=scopes[scope]
        for i,name in enumerate(names,1):
            dst=CACHE/f'{scope}_{i:02}.json'
            if dst.exists():continue
            others=' OR '.join(f'"{x}"' for x in names if x!=name)
            extra=f' AND TITLE_ABS:({others})' if scope=='pairs' else ''
            term=f'TITLE:"{name}" AND TITLE_ABS:{phrase}{extra} AND SRC:MED AND FIRST_PDATE:[2016-01-01 TO 2026-11-17] NOT PUB_TYPE:"Review"'
            for attempt in range(3):
                try:
                    d=fetch(term)
                    dst.write_text(json.dumps(d,ensure_ascii=False),encoding='utf8')
                    print(scope,name,d['hits'],flush=True)
                    break
                except Exception as err:
                    print(name,err,flush=True)
                    if i==1 and not any(CACHE.glob('*.json')):raise
                    time.sleep(2+attempt)
            time.sleep(.4)
