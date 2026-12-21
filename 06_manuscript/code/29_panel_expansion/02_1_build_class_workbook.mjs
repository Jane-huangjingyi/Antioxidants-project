// Run from the repository root via the local module junction (see Methods).
import {Workbook,SpreadsheetFile,FileBlob} from '@oai/artifact-tool';
import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
const paths=JSON.parse(await fs.readFile('config/paths.json','utf8')).panel_24_v1;
const cache=paths.class_cache+'/', base=paths.selection_tables+'/';
await fs.mkdir(base,{recursive:true});
const info=JSON.parse(await fs.readFile(cache+'book.json','utf8'));
const workbook=Workbook.create({defaultFont:'Helvetica Neue'});
const file=base+'Aqueous_Class_Panel.xlsx';
const az='ABCDEFGHIJKLMNOPQRSTUVWXYZ';
const tabs=[];
function tab(name,data,columns,link=null){
 const sheet=workbook.worksheets.add(name),n=data.length+1;
 const fields=columns.split('|').map(v=>v.split(':'));
 const m=fields.length,end=az[m-1];
 const vals=[fields.map(x=>x[1]),...data.map(r=>fields.map(([k])=>k==='link'?null:r[k]??null))];
 if(name==='Search')for(let i=1;i<n;i++) vals[i][4]=Date.parse(vals[i][4])/86400000+25569;
 const area=sheet.getRange('A1:'+end+n);
 area.values=vals;
 const table=sheet.tables.add('A1:'+end+n,true,name.replaceAll(' ','')+'Table');
 table.style='TableStyleLight1';table.showFilterButton=true;
 area.format.font={name:'Helvetica Neue',size:10,color:'#163447'};
 area.format.verticalAlignment='center';area.format.wrapText=true;
 fields.forEach(([k,h,width,f],j)=>{
    const a=sheet.getRange(az[j]+'2:'+az[j]+n);
    a.format.columnWidthPx=Number(width);
    a.format.horizontalAlignment=f?'right':'left';
    if(f)a.setNumberFormat(f);
    if(k==='retrieval_utc')a.setNumberFormat("yyyy-mm-dd hh:mm:ss");
    if(k==='check'&&name==='Mixtures'){
       a.formulas=data.map((_,i)=>['=AVERAGE(K'+(i+2)+':L'+(i+2)+')']);
    }
    if(k==='link'){
       const c=az[fields.findIndex(z=>z[0]===link)];
       const target=link==='CID'?'"https://pubchem.ncbi.nlm.nih.gov/compound/"&'+c:
           link==='reference'?null:'"https://doi.org/"&'+c;
       a.formulas=data.map((r,i)=>{
           let x=c+(i+2);
           let url=target?target+(i+2):'IF(LEFT('+x+',4)="http",'+x+',"https://doi.org/"&'+x+')';
           return ['=HYPERLINK('+url+',"'+(link==='CID'?'PubChem':'Source')+'")'];
       });
       a.format.font={name:'Helvetica Neue',size:10,underline:'single',color:'#175C91'};
    }
 });
 const header=sheet.getRange('A1:'+end+'1');
 header.format.fill='#153649';header.format.rowHeight=34;
 header.format.horizontalAlignment='center';
 header.format.font={name:'Helvetica Neue',size:10,bold:true,color:'#FFFFFF'};
 sheet.freezePanes.freezeRows(1);sheet.freezePanes.freezeColumns(1);
 const first=sheet.getRange('A2:A'+n);
 first.format.font.bold=true;
 for(let i=1;i<n;i++){
   let rows=1;
   for(let j=0;j<m;j++){
     let len=0,count=1,lim=Math.floor((+fields[j][2]-13)/7.6);
     for(const word of String(vals[i][j]??'').split(/\s+/)){
        if(len && (word.length+len+1)>lim){count++;len=0}
        len+=word.length+1;
        while(len>lim){count++;len-=lim}
     }
     rows=Math.max(count,rows)
   }
   const r=sheet.getRangeByIndexes(i,0,1,m);
   r.format.rowHeight=Math.max(24,rows*15+6);
   if(i%2===0)r.format.fill='#F0F6F7';
 }
 for(const [f,s,col,txt] of [['model_status','Stable','#DAF2E9','#11574A'],['route','Reserve','#FFEBC7','#813F05'],['status','Hold arithmetic','#FBE0D9','#92382D'],['coverage','Direction varies','#E4EEF9','#214C7D'],['role','Excluded','#FBE0D9','#92382D']]){
   let j=fields.findIndex(x=>x[0]===f);
   if(j!==-1)sheet.getRange(az[j]+'2:'+az[j]+n).conditionalFormats.addCustom('='+az[j]+'2="'+s+'"',{fill:col,font:{color:txt,bold:true}});
 }
 tabs.push({name,n,m,vals,fields});
}
tab('Panel',info.panel,'compound:Compound:177|family:Class:180|class_order:Within class:91:0|route:Water review:148|model_status:First round:146|rank:Rank of 51:87:0|shift:Max shift:87:0|fit:Fit (mol TE per mol):125:0.000|reports:Model DOIs:88:0|aging:Aging evidence:144|mass:Mass (Da):97:0.00|next_check:Next check:365|best:Best rank:88:0|worst:Worst rank:88:0|obs:Observations:108:0|sd_dois:DOIs with SD:110:0|alternative_pass:Primary deletion pass:150|aging_key:Aging key:105|id:Project ID:120');
tab('Water and identity',info.panel,'compound:Compound:177|form:Reference form:268|formula:Formula:155|mass:Mass (Da):96:0.00|water_note:Literature context:388|water_key:Source key:99|food:Food lead:228|food_key:Food key:105|CID:PubChem CID:130|link:Structure:108|key:InChIKey:300|XLogP:Predicted XLogP:128:0.0|id:Project ID:118','CID');
tab('Evidence',info.sources,'key:Key:95|compounds:Compounds:248|role:Evidence:142|finding:Finding:380|limit:Interpretation:352|reference:DOI or URL:312|link:Article:94|locator:Location:245','reference');
tab('ORAC observations',info.observations,'compound:Compound:177|mol_TE_mol:Mol TE per mol:119:0.0000|error:Reported error:117:0.0000|statistic:Error type:205|doi:DOI:282|link:Article:94|locator:Original location:364|block:Protocol block:315|observation:Observation:270|id:Project ID:122','doi');
tab('Mechanisms',info.targets,'compound:Compound:177|target:Protein or process:235|role:Evidence:200|finding:Direction or result:365|model:Model:308|reference:DOI:310|link:Article:96|locator:Location:335|limit:Boundary:376','reference');
tab('Pathways',info.hits,'source:Database:130|term_id:Term ID:140|term_name:Human term:314|hit_genes:Genes:273|hit_n:Hits:86:0|term_size:Term size:96:0|bh_fdr:BH q:114:0.00000|p_value:Raw P:112:0.00E+00|fold_enrichment:Enrichment:119:0.00');
tab('Mixtures',info.mix,'a:Compound A:184|b:Compound B:184|assay:Method:95|dose:Nominal µM:109:0|observed:Measured ± error:156|printed:Published reference:135:0|check:Reference check:127:0.00|printed_pct:Published change (%):155:0.0|status:Interpretation:165|unit:Unit:107|single1:A alone:112:0.0|single2:B alone:106:0.0|DOI:DOI:246|link:Article:99|locator:Location:174','DOI');
tab('Pairs',[...info.pairs].sort((a,b)=>b.source_count-a.source_count),'a:Compound A:182|b:Compound B:182|coverage:Evidence:170|held_rows:Held rows:96:0|source_count:Linked DOIs:102:0|planned_assay:Target assay:126|review:Water review:162|common_ORAC_papers:Shared model DOIs:146:0|source_keys:Pair DOIs:320|prior_observation:Context and location:415');
tab('Original pool',info.screen,'id:ID:124|compound:Compound:275|scope:Design scope:230|rank:First rank:104:0|condition:First-round decision:355|CID:PubChem CID:140');
tab('Search',info.search.map(r=>({...r,total_hits:+r.total_hits,returned:+r.returned,compound:info.panel.find(v=>v.CID===r.CID).compound})),'compound:Compound:177|total_hits:Title query hits:133:0|returned:Retrieved:115:0|query:Europe PMC aging query:494|retrieval_utc:Retrieval (UTC):250|pmids:Returned PMIDs:510');
tab('Rank sensitivity',info.sensitivity,'name:Compound:198|rank:Rank of 51:91:0|impact:Retention:172|original_range:15 DOI range:115|alt_range:14 DOI range:115|scenario_range:Five fits only:114|omissions_15:15 DOI set · deletions outside rule:354|omissions_14:14 DOI set · deletions outside rule:354|fit_mol_TE_per_mol:Fit (mol TE per mol):125:0.000|id:Project ID:120');
workbook.recalculate();
console.log((await workbook.inspect({kind:'table',range:'Panel!A1:F3',include:'values,formulas',tableMaxRows:3,tableMaxCols:6})).ndjson.slice(0,340));
console.log((await workbook.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME[?]|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:5}})).ndjson.slice(0,290));
const output=await SpreadsheetFile.exportXlsx(workbook);await output.save(file);
await fs.rename(file+'.inspect.ndjson',cache+'workbook.inspect.ndjson').catch(e=>{if(e.code!=='ENOENT')throw e});
const saved=await SpreadsheetFile.importXlsx(await FileBlob.load(file));
for(const [idx,t] of tabs.entries()){
 const s=saved.worksheets.getItemAt(idx);assert.equal(s.name,t.name);
 const a=s.getRangeByIndexes(0,0,t.n,t.m);
 const v=a.values,formulas=a.formulas;
 for(let i=0;i<t.n;i++)for(let j=0;j<t.m;j++){
  if(t.fields[j][0]==='link'&&i>0){assert.match(formulas[i][j],/HYPERLINK/);continue}
  if(t.name==='Search'&&i&&j===4){const dt=v[i][j];assert.ok(Math.abs((dt instanceof Date?dt.getTime()/86400000+25569:dt)-t.vals[i][j])<1e-6);continue}
  if(t.name==='Mixtures'&&i&&j===6){
    assert.match(formulas[i][j],/AVERAGE/);assert.ok(Math.abs(v[i][j]-t.vals[i][j])<1e-7);continue
  }
  const norm=x=>x===''?null:x??null;
  assert.equal(norm(v[i][j]),norm(t.vals[i][j]),t.name+' '+i+' '+j);
 }
 const preview=await saved.render({sheetName:t.name,range:'A1:'+az[Math.min(t.m-1,6)]+'5',scale:.78,format:'png'});
 await fs.writeFile(cache+'sheet'+idx+'.png',new Uint8Array(await preview.arrayBuffer()));
 console.log(t.name,t.n-1,t.m);
}
