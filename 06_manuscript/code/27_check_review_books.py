"""Add native DOI links after export, then compare the stored sheet cells with the CSV projections."""
import sys,zipfile,json,math,re,subprocess
from pathlib import Path
from lxml import etree as ET
from openpyxl import load_workbook
ROOT=Path(__file__).resolve().parents[2]
C=ROOT/'download_raw/12_target_update_2026-12-12'
T=ROOT/'06_manuscript/result/table/evidence'
tools=Path(sys.argv[1]) if len(sys.argv)>1 else None
X='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
R='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
P='{http://schemas.openxmlformats.org/package/2006/relationships}'
def serialize(x):return ET.tostring(x,encoding='UTF-8',xml_declaration=True)
def cmd(script,path,*args):
    # Windows temp files inherit directory permissions and have no POSIX fchmod.
    shim = "import sys,os,runpy;sys.argv=sys.argv[1:];sys.path.insert(0,os.path.dirname(sys.argv[0]));os.fchmod=getattr(os,'fchmod',lambda fd,mode:None);runpy.run_path(sys.argv[0],run_name='__main__')"
    subprocess.run([sys.executable,'-X','utf8','-c',shim,str(tools/script),str(path),*args],check=True)
for file,tabs in json.loads((C/'books.json').read_text(encoding='utf8')).items():
    path=T/(file+'.xlsx')
    args=['--middle']
    titles=[]
    links={}
    with zipfile.ZipFile(path) as z:parts={n:z.read(n) for n in z.namelist()}
    for i,t in enumerate(tabs,1):
        name=t['name']
        args+=['--print-output' if i==1 else '--print-support',name]
        titles+=['--title',name+'!B2:'+chr(65+len(t['fields']))+'2','--gutter',name+'!A']
        k=f'xl/worksheets/sheet{i}.xml'
        rk=f'xl/worksheets/_rels/sheet{i}.xml.rels'
        xml=ET.fromstring(parts[k])
        pane=xml.find('.//'+X+'pane')
        pane.attrib.update({'xSplit':'2','topLeftCell':'C6','activePane':'bottomRight'})
        relations=ET.fromstring(parts[rk])
        for elem in xml.findall(X+'hyperlinks'):xml.remove(elem)
        for rel in list(relations):
            if rel.get('Id','').startswith('link'):relations.remove(rel)
        tags=ET.Element(X+'hyperlinks')
        for j,col in enumerate(t['fields'],1):
            if col not in {'doi','Primary DOI','removed_doi','source','original_doi','pair_dois'}:continue
            for n,row in enumerate(t['data'],6):
                d=row[j-1]
                if not d or not re.match(r'^10\.\d+/',str(d)) or ';' in d:continue
                cell=chr(65+j)+str(n)
                ref='link'+cell
                link='https://doi.org/'+d
                links[name,cell]=link
                ET.SubElement(tags,X+'hyperlink',{'ref':cell,R+'id':ref})
                ET.SubElement(relations,P+'Relationship',Id=ref,Type=R[1:-1]+'/hyperlink',Target=link,TargetMode='External')
        if len(tags):xml.insert(xml.index(xml.find(X+'pageMargins')),tags)
        parts[k]=serialize(xml);parts[rk]=serialize(relations)
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for key,data in parts.items():z.writestr(key,data)
    if tools:
        cmd('set_default_font.py',path,*args)
        cmd('check_style.py',path,*args,*titles)
        cmd('check_formulas.py',path)
        cmd('check_worksheet_order.py',path)
    book=load_workbook(path)
    assert book.sheetnames==[t['name'] for t in tabs]
    count=0
    for tab in tabs:
        sheet=book[tab['name']]
        assert sheet.freeze_panes=='C6' and len(sheet.tables)==1
        for i,row in enumerate(tab['data'],6):
            for j,v in enumerate(row,2):
                cell=sheet.cell(i,j); saved=cell.value
                assert cell.data_type!='e'
                assert saved==v or (isinstance(v,(int,float)) and math.isclose(saved,v,rel_tol=1e-12)),(cell.coordinate,saved,v)
                count+=1
    for (tab,addr),url in links.items():assert book[tab][addr].hyperlink.target==url
    print(file,count,'verified values and',len(links),'DOI links')
