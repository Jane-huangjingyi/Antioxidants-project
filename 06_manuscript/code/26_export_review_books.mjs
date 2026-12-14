import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';
const resolve=createRequire(import.meta.url).resolve;
const {Workbook,SpreadsheetFile}=await import(pathToFileURL(resolve('@oai/artifact-tool')).href);
import fs from 'node:fs/promises';
const cache='download_raw/12_target_update_2026-12-12', out='06_manuscript/result/table/evidence';
const books=JSON.parse(await fs.readFile(cache+'/books.json','utf8'));
const alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ';
function lines(text,width){
 let n=1,j=0;
 for (const word of String(text??'').split(' ')) {
   if(j>0 && j+word.length>width){n++; j=0}
   n+=Math.floor(word.length/width); j+=word.length%width+1;
 }
 return n
}
for (const [file,tabs] of Object.entries(books)){
 const w=Workbook.create();
 for (const {name,title,data,header,fields} of tabs){
  const s=w.worksheets.add(name), m=fields.length, n=data.length, end=alphabet[m];
  s.showGridLines=false;
  const range=(addr)=>s.getRange(addr);
  const width=fields.map((key,j)=>Math.min(65,Math.max(j===0?23:14,header[j].length+6,...data.map(r=>String(r[j]??'').length+3))));
  const all=range('A1:'+end+(n+5));
  all.format.font={name:'Helvetica Neue',size:10,color:'#233B50'};
  all.format.verticalAlignment='center';
  range('A1:A5').format.columnWidth=2.83203125;
  range('B2').values=[[title]];
  range('B2').format.font={name:'Helvetica Neue',size:14,bold:true,color:'#233B50'};
  range('B2:'+end+'2').format.borders={bottom:{style:'thin',color:'#BFD6E2'}};
  range('B2').format.rowHeight=24;
  range('B3').values=[[name]];range('B3').format.font.color='#336B87';
  range('A5').values=[['x']];range('A5').format.font.color='#C4D1D7';
  const area='B5:'+end+(n+5);
  range(area).values=[header,...data];
  const table=s.tables.add(area,true,'Evidence'+name.replace(/\W/g,''));
  table.style='TableStyleLight1';table.showFilterButton=true;
  const h=range('B5:'+end+'5');
  h.format.fill='#233B50';h.format.font={name:'Helvetica Neue',size:10,bold:true,color:'#FFFFFF'};
  h.format.horizontalAlignment='center';h.format.rowHeight=23;
  range('B6:'+end+(n+5)).format.wrapText=true;
  for(let j=0;j<m;j++){
   const col=s.getRangeByIndexes(5,j+1,n,1);
   col.format.columnWidth=width[j];
   if(data.some(r=>typeof r[j]==='number')){
     col.format.horizontalAlignment='right';
     col.setNumberFormat(/fdr|p_value/.test(fields[j])?'0.0000E+00':fields[j]==='fold_enrichment'?'0.000':'#,##0');
   }
   if(data.some(r=>/^10\.\d+\//.test(r[j]))&&fields[j]!=='pair_dois')col.format.font={name:'Helvetica Neue',size:10,color:'#12659B',underline:'single'};
  }
  data.forEach((r,i)=>{
   const row=s.getRangeByIndexes(i+5,1,1,m);
   let height=Math.max(...r.map((v,j)=>typeof v==='number'?1:lines(v,Math.floor(width[j]*.87))));
   row.format.rowHeight=height===1?14:Math.min(396,height*15+3);
   if(i%2===0)row.format.fill='#EEF5F7';
  });
  s.freezePanes.freezeRows(5);
 }
 w.recalculate();
 const check=await w.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:10}});
 console.log(file,check.ndjson.slice(0,120));
 for(const tab of tabs){
  const img=await w.render({sheetName:tab.name,range:'A1:'+alphabet[Math.min(5,tab.fields.length)]+'8',scale:0.72,format:'png'});
  await fs.writeFile(cache+'/sheet_'+tab.name+'.png',new Uint8Array(await img.arrayBuffer()));
 }
 await (await SpreadsheetFile.exportXlsx(w)).save(out+'/'+file+'.xlsx');
 const log=file+'.xlsx.inspect.ndjson';
 await fs.rename(out+'/'+log,cache+'/'+log).catch(e=>{if(e.code!=='ENOENT') throw e});
}
