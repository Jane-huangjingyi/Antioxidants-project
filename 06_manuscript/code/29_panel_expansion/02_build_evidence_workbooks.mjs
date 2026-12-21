// Run from the repository root via the local module junction (see Methods).
import {Workbook,SpreadsheetFile,FileBlob} from '@oai/artifact-tool';
import fs from 'node:fs/promises';
import assert from 'node:assert/strict';

const paths=JSON.parse(await fs.readFile('config/paths.json','utf8')).panel_24_v1;
const cache=paths.cache+'/', base=paths.tables+'/';
await fs.mkdir(base,{recursive:true});
const sets=JSON.parse(await fs.readFile(cache+'sets.json','utf8'));
for(const [group,info] of Object.entries(sets)){
const file=base+(group==='all_24'?'All_24':'Added_12')+'_Evidence.xlsx';
const workbook=Workbook.create({defaultFont:'Helvetica Neue'});
const az='ABCDEFGHIJKLMNOPQRSTUVWXYZ';
const tabs=[];
function tab(name,data,columns,link=null){
 const sheet=workbook.worksheets.add(name),n=data.length+1;
 const fields=columns.split('|').map(v=>v.split(':'));
 const m=fields.length,end=az[m-1];
 const vals=[fields.map(x=>x[1]),...data.map(r=>fields.map(([k])=>k==='link'?null:r[k]??null))];
 const area=sheet.getRange('A1:'+end+n);
 area.values=vals;
 const table=sheet.tables.add('A1:'+end+n,true,name.replaceAll(' ','')+'Table');
 table.style='TableStyleLight1';table.showFilterButton=true;
 area.format.font={name:'Helvetica Neue',size:11,color:'#163447'};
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
 header.format.font={name:'Helvetica Neue',size:11,bold:true,color:'#FFFFFF'};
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
   r.format.rowHeight=Math.min(400,Math.max(28,rows*16+9));
   if(i%2===0)r.format.fill='#F0F6F7';
 }
 for(const [f,s,col,txt] of [['model_status','Stable','#DAF2E9','#11574A'],['route','Reserve','#FFEBC7','#813F05'],['status','Hold arithmetic','#FBE0D9','#92382D'],['coverage','Direction varies','#E4EEF9','#214C7D'],['cohort','Added','#E2EBFA','#234F85'],['solid_included','YES','#DAF2E9','#11574A'],['role','Excluded','#FBE0D9','#92382D']]){
   let j=fields.findIndex(x=>x[0]===f);
   if(j!==-1)sheet.getRange(az[j]+'2:'+az[j]+n).conditionalFormats.addCustom('='+az[j]+'2="'+s+'"',{fill:col,font:{color:txt,bold:true}});
 }
 tabs.push({name,n,m,vals,fields});
}

const labels={a:'Compound A',b:'Compound B',dose:'Nominal µM',check:'Half sum',fit:'Fit (mol TE/mol)',rank:'Rank of 51',shift:'Max shift',mol_TE_mol:'mol TE/mol',doi:'DOI',CID:'PubChem CID',cid:'PubChem CID',sd_dois:'DOIs with SD',reports:'Model DOIs',id:'Project ID',pmid:'PMID',obs:'Model rows',primary_dois:'Primary DOIs',solid_U:'Eligible U cells',shared_U:'Shared U cells',jaccard:'U overlap',sheet:'Where to look',mass:'Mass (Da)',site:'Source location',vs:'Comparator',source_keys:'Source DOIs',bh_fdr:'BH q',p_value:'P value',scope:'Scope / grade',ref:'Evidence ID',grade:'Grade / scope',prior_observation:'Prior pair evidence',role:'Evidence role',gene_id:'NCBI Gene ID',tax_id:'Taxonomy ID',link:'Open',key:'Key',printed_pct:'Reported Δ (%)',error:'Reported error',response:'Reported response'};
const formats={mol_TE_mol:'0.0000',fit:'0.000',fit_mol_TE_per_mol:'0.000',mass:'0.00',jaccard:'0.0%',bh_fdr:'0.00E+00',p_value:'0.00E+00',fold_enrichment:'0.00',expected_hits:'0.0000',error:'0.0000'};
for(const [name,data] of Object.entries(info)){
 let keys=Object.keys(data[0]);
 if(name==='Mixtures')keys='a b assay dose observed printed check printed_pct status unit single1 single2 locator DOI'.split(' ');
 let link=['doi','reference','DOI','CID'].find(k=>keys.includes(k));
 if(link)keys.splice(keys.indexOf(link)+1,0,'link');
 const cols=keys.map(k=>{
   const title=(name==='Identity'&&k==='key')?'InChIKey':labels[k]??k.replaceAll('_',' ').replace(/^./,x=>x.toUpperCase());
   const width=k==='interpretation'?730:k==='link'?96:k==='compound'||k==='a'||k==='b'?195:
    Math.max(116,Math.min(310,title.length*7.8+42),Math.min(424,Math.max(...data.map(x=>String(x[k]??'').length))*8.4+34));
   return [k,title,Math.ceil(width),formats[k]??''].join(':');
 }).join('|');
 tab(name,data,cols,link);
}
workbook.recalculate();
console.log((await workbook.inspect({kind:'table',range:'Panel!A1:F3',include:'values,formulas',tableMaxRows:3,tableMaxCols:6})).ndjson.slice(0,340));
console.log((await workbook.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME[?]|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:5}})).ndjson.slice(0,290));
const output=await SpreadsheetFile.exportXlsx(workbook);await output.save(file);
await fs.rename(file+'.inspect.ndjson',cache+group+'.inspect.ndjson').catch(e=>{if(e.code!=='ENOENT')throw e});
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
  if(typeof t.vals[i][j]==='number')assert.ok(typeof v[i][j]==='number'&&Math.abs(v[i][j]-t.vals[i][j])<=1e-12*Math.max(1,Math.abs(t.vals[i][j])),t.name+' '+i+' '+j);
  else assert.equal(norm(v[i][j]),norm(t.vals[i][j]),t.name+' '+i+' '+j);
 }
 const preview=await saved.render({sheetName:t.name,range:'A1:'+az[Math.min(t.m-1,6)]+'5',scale:.78,format:'png'});
 await fs.writeFile(cache+group+'_'+idx+'.png',new Uint8Array(await preview.arrayBuffer()));
 console.log(t.name,t.n-1,t.m);
}


}
