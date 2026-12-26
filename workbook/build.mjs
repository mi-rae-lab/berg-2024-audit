/**
 * Berg et al. (2024). Aggregate verification workbook.
 * Run node workbook/build.mjs path/to/speech.csv new-directory
 * Building uses the pinned OSF data. The output contains only group aggregates.
 */
import { Workbook, FileBlob, SpreadsheetFile } from "@oai/artifact-tool";
import fs from "node:fs/promises";
import path from "node:path";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";

const target=path.resolve(process.argv[3] || "workbook-output");
const bookPath=path.join(target,"Independent_Verification.xlsx");
const preview=process.env.AUDIT_PREVIEWS;
await fs.mkdir(target,{recursive:true});
if(preview) await fs.mkdir(preview,{recursive:true});
const file=await fs.readFile(process.argv[2]);
assert.equal(createHash("sha256").update(file).digest("hex"),"12e5319b4c31b07854dcf3688103b7fcffd8bac5cf0a1234049d2900f2adff3e");
const csv=file.toString("utf8").trim();
assert(!csv.includes('"'));
const [fields,...lines]=csv.split(/\r?\n/).map(s=>s.split(","));
assert.equal(lines.length,72);
assert.equal(new Set(fields).size,fields.length);
const names=["Summary","Guide","Pearson","Coupling","Sensitivity","TableIII","Intervals","Moments","Reported","Checks"];
const cols=["SRT","VOWELS","CONS","BKBSIN","QSMD","SOUNDQUALITY","DIFFICULTY"];
const labels=["SRT","Vowels","Consonants","BKB-SIN","EasyQSMD","Sound quality","Difficulty"];
const units=["dB SNR","% correct","% correct","dB SNR loss","dB","rating","rating"];
const cond=["Baseline","Apical","Middle","Basal","All blurred","IGES"];
const full=new Map();
for (const row of lines) {
  assert.equal(row.length,fields.length);
  const p=Object.fromEntries(fields.map((name,k)=>[name,row[k]]));
  for (const item of ["PARTICIPANT","CONDITION",...cols]) {
    assert(p[item].trim()!=="" && Number.isFinite(+p[item]));
  }
  const id=+p.PARTICIPANT,code=+p.CONDITION;
  if (!full.has(id)) full.set(id,new Map());
  assert(!full.get(id).has(code));
  full.get(id).set(code,p);
}
assert.equal(full.size,12);
for (let j=1;j<=12;j++) for (let k=1;k<=6;k++) assert(full.get(j).has(k));
const main=new Map(full);
assert(main.delete(12));
const vector=(key,code,group=main)=>Array.from(group.values(),map=>+map.get(code)[key]);
const sum=x=>x.reduce((t,v)=>t+v,0);
const dot=(x,y)=>sum(x.map((v,i)=>v*y[i]));
const diff=(x,y)=>x.map((v,i)=>v-y[i]);
const mean=x=>sum(x)/x.length;
const center=x=>x.map(v=>v-mean(x));
const sd=x=>Math.sqrt(dot(center(x),center(x))/(x.length-1));
const raw=x=>Math.round(x*1e4)/1e4; // Original scores have at most two decimal places.
// Independent check using paired changes and a trigonometric reduction of the null tail.
function correlation(key,group=main) {
  const [b,a,i]=[1,5,6].map(code=>vector(key,code,group));
  const x=center(diff(b,a)),y=center(diff(i,b));
  return dot(x,y)/Math.sqrt(dot(x,x)*dot(y,y));
}
function tail(r,n) {
  function integral(k,z) {
    if(k===0) return z;
    if(k===1) return 1-Math.cos(z);
    return ((k-1)*integral(k-2,z)-Math.pow(Math.sin(z),k-1)*Math.cos(z))/k;
  }
  return integral(n-3,Math.acos(Math.abs(r)))/integral(n-3,Math.PI/2);
}
for (const col of ["DIFFICULTY","SOUNDQUALITY"]) {
  const all=Array.from(full.values()).flatMap(scores=>Array.from(scores.values()));
  const rawRatings=all.map(x=>+x[col]);
  assert(all.every(x=>Math.abs((+x[col]-mean(rawRatings))/sd(rawRatings)-(+x["Z"+col]))<1e-12));
  for(const sample of [main,full]) assert(Math.abs(correlation(col,sample)-correlation("Z"+col,sample))<1e-10);
}
// Separate transcription of Table III and section III.H. Each row follows the named column order.
const paper=[
  [[-3.8,9.0],[71.6,11.3],[69.7,18.4],[13.4,2.8],[16.1,5.1],[8.1,1.2],[3,1.5]],
  [[.4,9.8],[62.9,21],[68.9,22.1],[13.9,3.3],[15.1,5.7],[7.7,1.3],[3,1.3]],
  [[.9,10.1],[50.4,13.2],[68.6,15.9],[19.4,2.7],[16.8,4.1],[5.6,2.2],[6.1,2.3]],
  [[-3.4,7],[75.3,11.3],[58.3,13.4],[12.5,4.4],[16.3,4.9],[6.6,2.3],[4.5,2.7]],
  [[21.1,4.1],[23.5,8.8],[28.4,14.5],[23.3,.8],[18.7,5.2],[1.5,1],[9.8,.4]],
  [[-3.8,3.4],[71.6,20.5],[69.3,14.5],[11.6,2.9],[15.7,4.6],[8.1,1.4],[2.2,1.1]]
];
const published=[[-.8,.003],[-.46,.138],[-.26,.424],[-.76,.006],[-.45,.144],[.19,.546],[-.13,.690]];
// Absolute upper-endpoint magnitudes allow a separate test of each possible sign.
const intervals=[
  ["Difficulty","All blurred",6.79,-2.22,.53,"III.G"],
  ["Difficulty","IGES",-.84,-2.22,.53,"III.G"],
  ["Sound quality","Basal",-6.61,-2.71,.15,"III.F"],
  ["Sound quality","All blurred",-6.61,-7.89,5.33,"III.F"],
  ["Sound quality","Middle",-2.43,-3.71,1.15,"III.F"],
  ["Vowels","Apical",-8.71,-18.82,1.39,"III.B"]
];
const references=[];
function compare(name,loc,value) {references.push([name,loc,value]);}

// Presentation helpers follow the earlier audit workbook.
const w=Workbook.create({defaultFont:"Helvetica Neue"});
w.calculationSettings={...w.calculationSettings,mode:"auto"};
const S=Object.fromEntries(names.map(n=>[n,w.worksheets.add(n)]));
const c={ink:"#142C44", muted:"#40596F", dark:"#123C50", teal:"#09685F", edge:"#A4C6D3",
  band:"#DAEDEC", thin:"#F0F5F8", bg:"#F7F9FB", typed:"#FFF2CC", blue:"#194B8D",
  note:"#445D70", warning:"#8D300E", blush:"#FFE6D5"};
const font=(color=c.ink,bold=false,size=10,italic=false)=>({name:"Helvetica Neue",size,color,bold,italic});
const a=i=>String.fromCharCode(65+i);
const R=(s,p)=>s.getRange(p);
const box=(s,r,l,end)=>R(s,l+r+":"+end+r);
const nFmt=d=>d===0?"#,##0":"0."+"0".repeat(d);
const fmt=(s,p,d)=>R(s,p).setNumberFormat(typeof d==="string"?d:nFmt(d));
const errors={fill:c.blush,font:{bold:true,color:c.warning}};
const limits={};
function line(s,r,values,start=1) {
  for (const [i,v] of values.entries()) {
    if(v===null || v===undefined) continue;
    const cell=R(s,a(start+i)+r);
    if (typeof v==="string" && v.startsWith("=")) cell.formulas=[[v]];
    else cell.values=[[v]];
  }
}
function tab(name,title,widths,bottom,freeze=0) {
  const s=S[name], last=a(widths.length);
  limits[name]={last,bottom};
  s.showGridLines=false;
  const area=R(s,"A1:"+last+bottom);
  area.format.font=font();
  area.format.rowHeight=19;
  area.format.verticalAlignment="center";
  R(s,"A1:A"+bottom).format.columnWidth=2;
  widths.forEach((v,i)=>{R(s,a(i+1)+"1").format.columnWidth=v;});
  R(s,"A1").format.rowHeight=8;
  line(s,2,[title]);line(s,3,[name]);
  const heading=box(s,2,"B",last);
  heading.format.font=font(c.dark,true,14);
  heading.format.borders={bottom:{style:"thin",color:c.edge}};
  heading.format.rowHeight=27;
  R(s,"B3").format.font=font(c.teal,true);
  R(s,"A4").format.rowHeight=8;
  if(freeze) s.freezePanes.freezeRows(freeze);
  return s;
}
function section(s,r,title,last=limits[s.name].last) {
  const q=box(s,r,"B",last);
  q.format.fill=c.dark;
  q.format.font=font("#FFFFFF",true);
  q.format.rowHeight=22;
  line(s,r,["x",title],0);
  R(s,"A"+r).format.fill="#FFFFFF";
  R(s,"A"+r).format.font=font("#D0DEE4");
  R(s,"A"+(r+1)).format.rowHeight=6;
}
function head(s,r,names,h=29) {
  const q=box(s,r,"B",a(names.length));
  q.format.fill=c.thin;
  q.format.font=font(c.dark,true);
  q.format.horizontalAlignment="center";
  q.format.wrapText=true;
  q.format.rowHeight=h;
  line(s,r,names);
}
function body(s,first,end,last,numbers="C",digits=4) {
  for(let j=first+1;j<=end;j+=2) box(s,j,"B",last).format.fill=c.bg;
  if(numbers) {
    const p=numbers+first+":"+last+end;
    R(s,p).format.horizontalAlignment="right";
    fmt(s,p,digits);
  }
}
function text(s,r,note) {
  line(s,r,[note]);
  R(s,"B"+r).format.font=font(c.note,false,10,true);
  R(s,"B"+r).format.rowHeight=21;
}
function hi(s,p) {
  const q=R(s,p);
  q.format.fill=c.band;
  q.format.font=font(c.dark,true);
}
function input(s,p,d) {
  const q=R(s,p);
  q.format.fill=c.typed;
  q.format.font=font(c.blue);
  q.format.horizontalAlignment="right";
  if(d!==undefined)fmt(s,p,d);
}
function link(s,addr,url,label) {
  R(s,addr).formulas=[[`=HYPERLINK("${url}","${label}")`]];
  R(s,addr).format.font={...font(c.blue,true),underline:"single"};
}
function warn(s,p,expression) {
  R(s,p).conditionalFormats.addCustom("="+expression,errors);
}

const ready=cond=>`=IF(${cond},"Ready","Review")`;
const guard=(cond,f)=>`=IF(${cond},${f},"n.a.")`;
const num=col=>`COUNT(${col})=1`;
const prob=(r,n)=>`_xlfn.BETA.DIST(MAX(0,1-${r}^2),(${n}-2)/2,0.5,TRUE)`;
const dataUrl="https://osf.io/grhsu/";
const articleUrl="https://pmc.ncbi.nlm.nih.gov/articles/PMC11693204/";
const guide=tab("Guide","How to trace a change in speech perception",[25,15,21,16,65],30);
guide.tabColor=c.edge;
section(guide,5,"Sample sizes, test level and measurement error");
head(guide,7,["Assumption","Value","Allowed","Check","Role"]);
body(guide,8,11,"F",null);
const controls=[
  ["Main sample",main.size,"11","C8=11","One exclusion under the stated rule. See Results, first paragraph."],
  ["Full sample",full.size,"12","C9=12","All records. The effect of inclusion is a sensitivity check."],
  ["Test level",.05,"0 < α < 1","AND(C10>0,C10<1)","Two-sided Pearson comparisons without multiplicity adjustment."],
  ["Error fraction",.1,"0 ≤ q ≤ 1","AND(C11>=0,C11<=1)","Assumed share of baseline variance due to independent noise."]
];
controls.forEach(([key,v,range,rule,note],i)=>{
  const j=8+i;
  line(guide,j,[key,v,range,ready(`AND(COUNT(C${j})=1,${rule})`),note]);
  input(guide,"C"+j,j<10?0:3);
});
R(guide,"D8:E11").format.horizontalAlignment="center";
R(guide,"F8:F11").format.wrapText=true;
R(guide,"B8:F11").format.rowHeight=35;
warn(guide,"E8:E11",'E8="Review"');
section(guide,13,"Read the two changes in the same direction");
[
  "B is baseline, A is all electrodes blurred, and I is image-guided electrode selection (IGES).",
  "X = B − A and Y = I − B. Both differences use B, with opposite signs. Pearson shows the arithmetic.",
  "For thresholds and difficulty, larger loss and greater benefit both correspond to more negative changes.",
  "For recognition and quality, larger loss and greater benefit both correspond to more positive changes.",
  "Changing both signs preserves r. A negative r does not mean greater loss predicts greater benefit on these definitions."
].forEach((t,i)=>text(guide,15+i,t));
section(guide,21,"Where to check an estimate");
[
 "Summary compares individual measures. The paper’s pooled correlation requires additional choices about scale and dependence.",
 "TableIII checks means and sample SDs at the precision printed. Intervals tests the ordering of selected coefficients and endpoints.",
 "Moments holds OSF aggregates. Reported holds article values. Changes on a copy should preserve the ordering and units.",
 "Checks compares live formulas with the separate score-based calculation in the builder. Its references stay fixed when inputs change.",
 "Missing and incompatible entries can produce n.a. Input checks test selected conditions and cannot certify a new dataset."
].forEach((t,i)=>text(guide,23+i,t));
const m=tab("Moments","Aggregate scores from the OSF data file",[20,20,19,21,16,18,18],68,7);
section(m,5,"Sums and sums of squares from the main sample");
link(m,"B6",dataUrl,"OSF dataset, DOI 10.17605/OSF.IO/GRHSU");
R(m,"B6").format.rowHeight=23;
head(m,7,["Measure","Condition","Sum","Sum of squares","Data","Units","CSV code"]);
body(m,8,49,"H","D",4);
input(m,"D8:D49",2);input(m,"E8:E49",4);
fmt(m,"H8:H49",0);warn(m,"F8:F49",'F8="Review"');
const paperS=tab("Reported","Berg et al. (2024) in the public full text",[21,21,16,16,16,17,18],77,7);
section(paperS,5,"Table III in the original order of the six conditions within each measure");
link(paperS,"B6",articleUrl,"Public text, Table III and sections III.B, III.F, III.G and III.H");
R(paperS,"B6").format.rowHeight=23;
head(paperS,7,["Measure","Condition","Mean","SD","Units","Mean check","SD check"]);
body(paperS,8,49,"H","D",1);
input(paperS,"D8:E49",1);
warn(paperS,"G8:H49",'G8="Review"');
for(const [i,key] of cols.entries()){
  for (const [z,name] of cond.entries()){
    const j=8+6*i+z, values=vector(key,z+1);
    line(m,j,[labels[i],name,raw(sum(values)),raw(dot(values,values)),
      ready(`AND(Guide!$E$8="Ready",COUNT(D${j}:E${j})=2,E${j}>=0,H${j}=${z+1},B${j}="${labels[i]}",C${j}="${name}")`),units[i],z+1]);
    line(paperS,j,[labels[i],name,...paper[z][i],units[i],
      ready(`AND(COUNT(D${j})=1,B${j}="${labels[i]}",C${j}="${name}")`),
      ready(`AND(COUNT(E${j})=1,E${j}>=0,B${j}="${labels[i]}",C${j}="${name}")`)]);
  }
}
section(m,53,"Cross-products in the main sample and the full-sample correlation");
head(m,55,["Measure","Σ(B × A)","Σ(B × I)","Σ(A × I)","Full r","Products","Full r check"]);
body(m,56,62,"H","C",4);
input(m,"C56:E62",4);input(m,"F56:F62",7);
warn(m,"G56:H62",'G56="Review"');
section(paperS,53,"Post hoc correlations from section III.H");
head(paperS,55,["Measure","Printed r","Printed p","Source","Check"]);
body(paperS,56,62,"F","C",3);
input(paperS,"C56:C62",2);input(paperS,"D56:D62",3);
warn(paperS,"F56:F62",'F56="Review"');
for(const [i,key] of cols.entries()){
  const [b,a,g]=[1,5,6].map(c=>vector(key,c)),j=56+i;
  line(m,j,[labels[i],raw(dot(b,a)),raw(dot(b,g)),raw(dot(a,g)),correlation(key,full),
    ready(`AND(COUNT(C${j}:E${j})=3,B${j}="${labels[i]}")`),
    `=IF(COUNT(F${j})=1,IF(AND(ABS(F${j})<=1,B${j}="${labels[i]}"),"Ready","Review"),"Review")`]);
  line(paperS,j,[labels[i],...published[i],"III.H",
    `=IF(COUNT(C${j}:D${j})=2,IF(AND(ABS(C${j})<=1,D${j}>=0,D${j}<=1,B${j}="${labels[i]}"),"Ready","Review"),"Review")`]);
}
text(m,64,"B, A and I are conditions 1, 5 and 6. Each sum of products pairs the two scores within a listener before adding.");
text(m,65,"Full r is computed from all 12 paired changes when the workbook is built. Other sums refer to the main sample only.");
text(m,66,"The raw ratings and supplied z scores yield the same correlations in each sample. The z scores use all 72 records per rating.");
section(paperS,64,"Selected regression coefficients and printed interval limits");
head(paperS,66,["Measure","Condition","Coefficient","Lower","Upper magnitude","Location","Check"]);
body(paperS,67,72,"H","D",2);
intervals.forEach(([key,exposure,b,l,u,loc],i)=>{
  const j=67+i;
  line(paperS,j,[key,exposure,b,l,u,loc,ready(`AND(COUNT(D${j}:F${j})=3,E${j}<=0,F${j}>=0)`)]);
});
input(paperS,"D67:F72",2);warn(paperS,"H67:H72",'H67="Review"');
text(paperS,74,"The magnitude of the upper endpoint is transcribed separately to allow both readings of the dash.");
text(paperS,75,"Intervals checks containment under either upper sign. The published model and the rating scale still require verification.");
link(paperS,"B76","https://doi.org/10.1121/10.0034603","Journal article and DOI 10.1121/10.0034603");

const t=tab("TableIII","Descriptive statistics in the main sample",[18,15,12,13,12,13,14,14,16],55,7);
section(t,5,"Means and sample standard deviations by condition");
head(t,7,["Measure","Condition","Paper mean","Live mean","Paper SD","Live SD","Mean","SD","Units"]);
body(t,8,49,"J","D",4);
fmt(t,"D8:D49",1);fmt(t,"F8:F49",1);
warn(t,"H8:I49",'H8<>"Match"');
for (const [i,key] of cols.entries()){
  for (const [z,condition] of cond.entries()){
    const j=8+i*6+z, val=vector(key,z+1);
    const check=pair=>guard(`COUNT(${pair[0]}${j}:${pair[1]}${j})=2`,
      `IF(ROUND(${pair[1]}${j},1)=${pair[0]}${j},"Match","Differs")`);
    const variance=`(Moments!E${j}-Moments!D${j}^2/Guide!$C$8)/(Guide!$C$8-1)`;
    line(t,j,[labels[i],condition,guard(`Reported!G${j}="Ready"`,`Reported!D${j}`),
      guard(`Moments!F${j}="Ready"`,`Moments!D${j}/Guide!$C$8`),
      guard(`Reported!H${j}="Ready"`,`Reported!E${j}`),
      guard(`Moments!F${j}="Ready"`,`IF(${variance}>=0,SQRT(${variance}),"n.a.")`),
      check("DE"),check("FG"),units[i]]);
    compare(key+"."+(z+1)+".mean","TableIII!E"+j,mean(val));
    compare(key+"."+(z+1)+".sd","TableIII!G"+j,sd(val));
  }
}
head(t,51,["Mean matches","SD matches","Fields","Unavailable"]);
line(t,52,['=COUNTIF(H8:H49,"Match")','=COUNTIF(I8:I49,"Match")','=2*ROWS(H8:H49)','=D52-COUNTIF(H8:I49,"Differs")-B52-C52']);
hi(t,"B52:E52");R(t,"B52:E52").format.horizontalAlignment="right";fmt(t,"B52:E52",0);
text(t,54,"Match uses ordinary rounding to one decimal place. Marginal agreement cannot establish within-person correlations.");
const cv=tab("Coupling","How the shared baseline enters the covariance",[19,13,13,13,13,13,13,14,14,14],31);
section(cv,5,"Centered sums of squares and cross-products in the original three conditions");
head(cv,7,["Measure","SS B","SS A","SS I","CP B,A","CP B,I","CP A,I","CP X,Y","Max q","Geometry"]);
body(cv,8,14,"K","C",4);
warn(cv,"K8:K14",'K8<>"Ready"');
section(cv,16,"Contributions to the sample covariance of X and Y");
head(cv,18,["Measure","−Var B","+Cov B,A","+Cov B,I","−Cov A,I","Cov X,Y","SD X","SD Y","Implied r","Difference"]);
body(cv,19,25,"K","C",5);
fmt(cv,"K19:K25","0.0E+00");hi(cv,"G19:G25");hi(cv,"J19:J25");
const pear=tab("Pearson","Association between spectral blurring and electrode selection",[19,10,13,13,15,15,15,14,14],35);
section(pear,5,"Post hoc correlations under the published subtraction order");
head(pear,7,["Measure","n","ΣX","ΣY","SS X","SS Y","CP X,Y","Pearson r","Two-sided p"]);
body(pear,8,14,"J","C",4);fmt(pear,"C8:C14",0);fmt(pear,"I8:J14",7);hi(pear,"I8:J14");
section(pear,16,"Comparison with the values printed in section III.H");
head(pear,18,["Measure","df","Paper r","Paper p","Δr","Δp","r to 2 dp","p to 3 dp","p decision"]);
body(pear,19,25,"J","C",6);fmt(pear,"C19:C25",0);fmt(pear,"D19:D25",2);fmt(pear,"E19:E25",3);
warn(pear,"H19:J25",'H19<>"Same"');
const sens=tab("Sensitivity","Sample inclusion and noise in the common baseline",[19,13,13,13,13,13,13,15,15],33);
section(sens,5,"Include the twelfth listener as a sensitivity analysis");
head(sens,7,["Measure","Main r","Main p","Full n","Full r","Full p","Δr","Δp","p decision"]);
body(sens,8,14,"J","C",6);fmt(sens,"E8:E14",0);hi(sens,"F8:G14");warn(sens,"J8:J14",'J8<>"Same"');
section(sens,16,"What if independent noise accounts for a fraction q of the observed baseline variance?");
head(sens,18,["Measure","q","Max q","Noise SS","Latent SS X","Latent SS Y","Latent CP","Latent r","Feasible"]);
body(sens,19,25,"J","C",5);hi(sens,"I19:I25");warn(sens,"J19:J25",'J19<>"Yes"');
for (const [index,key] of cols.entries()) {
  const j=8+index,z=j+11,h=56+index,b=8+6*index,a=b+4,g=b+5;
  const n="Guide!$C$8";
  const v=k=>guard(`Moments!F${k}="Ready"`,`Moments!E${k}-Moments!D${k}^2/${n}`);
  const cp=(u,v,col)=>guard(`AND(Moments!G${h}="Ready",Moments!F${u}="Ready",Moments!F${v}="Ready")`,
    `Moments!${col}${h}-Moments!D${u}*Moments!D${v}/${n}`);
  const has=`COUNT(C${j}:H${j})=6`;
  const denom=`(D${j}*E${j}-H${j}^2)`;
  const ceiling=`1-(E${j}*F${j}^2-2*H${j}*F${j}*G${j}+D${j}*G${j}^2)/(C${j}*${denom})`;
  line(cv,j,[labels[index],v(b),v(a),v(g),cp(b,a,"C"),cp(b,g,"D"),cp(a,g,"E"),
    guard(has,`G${j}+F${j}-C${j}-H${j}`),
    guard(has,`IF(AND(MIN(C${j}:E${j})>0,${denom}>0),${ceiling},"n.a.")`),
    `=IF(AND(COUNT(J${j})=1,J${j}>=0,J${j}<=1),"Ready","Review")`]);
  const base=`Coupling!K${j}="Ready"`;
  const report=`Reported!F${h}="Ready"`;
  const r=correlation(key),rf=correlation(key,full);
  line(pear,j,[labels[index],guard('Guide!$E$8="Ready"',n),
    guard(base,`Moments!D${b}-Moments!D${a}`),
    guard(base,`Moments!D${g}-Moments!D${b}`),
    guard(base,`Coupling!C${j}+Coupling!D${j}-2*Coupling!F${j}`),
    guard(base,`Coupling!C${j}+Coupling!E${j}-2*Coupling!G${j}`),
    guard(base,`Coupling!I${j}`),
    guard(`AND(COUNT(F${j}:H${j})=3,MIN(F${j}:G${j})>0)`,`H${j}/SQRT(F${j}*G${j})`),
    guard(num("I"+j),prob("I"+j,"C"+j))]);
  const test=(x,y,d)=>guard(`COUNT(${x},${y})=2`,`IF(ROUND(${x},${d})=${y},"Same","Differs")`);
  const sig=(p,q)=>guard(`AND(COUNT(${p},${q})=2,Guide!$E$10="Ready")`,`IF((${p}<Guide!$C$10)=(${q}<Guide!$C$10),"Same","Differs")`);
  line(pear,z,[labels[index],guard(num("C"+j),`C${j}-2`),
    guard(report,`Reported!C${h}`),guard(report,`Reported!D${h}`),
    guard(`COUNT(I${j},D${z})=2`,`I${j}-D${z}`),guard(`COUNT(J${j},E${z})=2`,`J${j}-E${z}`),
    test("I"+j,"D"+z,2),test("J"+j,"E"+z,3),sig("J"+j,"E"+z)]);
  const terms=["-C","F","G","-H"].map(col=>guard(`K${j}="Ready"`,`${col}${j}/(${n}-1)`));
  line(cv,z,[labels[index],...terms,
    guard(`COUNT(C${z}:F${z})=4`,`SUM(C${z}:F${z})`),
    guard(num("Pearson!I"+j),`SQRT(Pearson!F${j}/(${n}-1))`),
    guard(num("Pearson!I"+j),`SQRT(Pearson!G${j}/(${n}-1))`),
    guard(`COUNT(G${z}:I${z})=3`,`G${z}/(H${z}*I${z})`),
    guard(num("J"+z),`J${z}-Pearson!I${j}`)]);
  line(sens,j,[labels[index],`=Pearson!I${j}`,`=Pearson!J${j}`,
    guard('Guide!$E$9="Ready"',"Guide!$C$9"),
    guard(`AND(Moments!H${h}="Ready",COUNT(E${j})=1)`,`Moments!F${h}`),
    guard(num("F"+j),prob("F"+j,"E"+j)),
    guard(`COUNT(C${j},F${j})=2`,`F${j}-C${j}`),
    guard(`COUNT(D${j},G${j})=2`,`G${j}-D${j}`),sig("G"+j,"Pearson!E"+z)]);
  const ok=`AND(COUNT(E${z})=1,COUNT(Pearson!I${j})=1)`;
  line(sens,z,[labels[index],guard('Guide!$E$11="Ready"',"Guide!$C$11"),`=Coupling!J${j}`,
    guard(`AND(COUNT(C${z}:D${z})=2,${base})`,`C${z}*Coupling!C${j}`),
    guard(ok,`Pearson!F${j}-E${z}`),guard(ok,`Pearson!G${j}-E${z}`),
    guard(ok,`Pearson!H${j}+E${z}`),guard(`J${z}="Yes"`,`H${z}/SQRT(F${z}*G${z})`),
    guard(`COUNT(C${z}:H${z})=6`,`IF(AND(C${z}<=D${z},MIN(F${z}:G${z})>0),"Yes","No")`)]);
  compare(key+".r","Pearson!I"+j,r);
  compare(key+".p","Pearson!J"+j,tail(r,main.size));
  compare(key+".all.p","Sensitivity!G"+j,tail(rf,full.size));
  const [B,A,I]=[1,5,6].map(k=>vector(key,k));
  const X=center(diff(B,A)),Y=center(diff(I,B));
  const noise=.1*dot(center(B),center(B));
  compare(key+".cov","Coupling!G"+z,dot(X,Y)/(main.size-1));
  if (key==="SRT" || key==="BKBSIN") compare(key+".noise","Sensitivity!I"+z,
    (dot(X,Y)+noise)/Math.sqrt((dot(X,X)-noise)*(dot(Y,Y)-noise)));
}
text(pear,27,"X = baseline minus all blurred. Y = IGES minus baseline. SS and CP are centered sums of squares and cross-products.");
text(pear,28,"Pearson r divides CP by the geometric mean of the two SS values. The two-sided test uses n − 2 degrees of freedom.");
text(pear,29,"Δ is live minus printed. The two precision columns compare values rounded to the displayed decimal places (dp).");
text(pear,30,"The last column compares p < α decisions at the level set in Guide. Use these as individual, unadjusted tests.");
text(pear,31,"The normal-theory reference assumes independent listeners and bivariate normal changes. Both differences use the same baseline.");
text(cv,27,"B is baseline, A is all blurred, I is IGES. SS and CP are centered sums of squares and products.");
text(cv,28,"The negative term comes from subtracting baseline in Y and adding it in X. All four terms contribute to the sign of r.");
text(cv,29,"Max q is the largest removable fraction of SS B that leaves a positive semidefinite matrix. See Sensitivity.");
text(cv,30,"Difference compares the covariance route with Pearson. Both use the same data and the same underlying identity.");
text(sens,27,"Δ is full minus main. Decision compares p < α for the full sample and the article. The full sample is a sensitivity check.");
text(sens,28,"Independent baseline noise inflates each change variance and reduces the covariance. Subtract its SS from each SS, add it to CP.");
text(sens,29,"Max q follows from conditioning baseline linearly on the other two scores. A larger q violates the covariance constraint.");
text(sens,30,"A feasible q gives a possible latent correlation under this model. Data from repeated tests would be needed to estimate q.");
text(sens,31,"The noise model is illustrative. It leaves the error structure of other conditions unspecified and supplies no corrected p value.");

const iv=tab("Intervals","Do the selected coefficients fall within their printed intervals?",[19,17,12,12,12,13,13,16,16,11],33);
section(iv,5,"Read each printed upper limit with either sign");
head(iv,7,["Measure","Condition","Printed β","Lower","Upper +","Upper −","Within +","Within −","Outside both","Section"]);
body(iv,8,13,"K","D",2);warn(iv,"J8:J13",'J8="Yes"');
section(iv,15,"Estimate compared with each interval midpoint and the raw mean difference");
head(iv,17,["Measure","Condition","Midpoint +","β − mid +","Midpoint −","β − mid −","Raw gap","β − gap","Raw scale"]);
body(iv,18,23,"J","D",4);
const pairs=[[6,4],[6,5],[5,3],[5,4],[5,2],[1,1]];
intervals.forEach(([measure,term,b,l,u,loc],k)=>{
  const j=8+k,h=67+k,z=j+10;
  const [i,step]=pairs[k],brow=8+6*i;
  const upper=p=>guard(`COUNT(D${j}:G${j})=4`,`IF(AND(E${j}<=D${j},D${j}<=${p}${j}),"Yes","No")`);
  line(iv,j,[measure,term,...["D","E","F"].map(p=>guard(`Reported!H${h}="Ready"`,`Reported!${p}${h}`)),
    guard(num("F"+j),`-F${j}`),upper("F"),upper("G"),
    guard(num("D"+j),`IF(AND(H${j}="No",I${j}="No"),"Yes","No")`),loc]);
  const use=f=>guard(num("D"+j),f);
  line(iv,z,[measure,term,use(`(E${j}+F${j})/2`),use(`D${j}-D${z}`),use(`(E${j}+G${j})/2`),use(`D${j}-F${z}`),
    guard(`COUNT(TableIII!E${brow},TableIII!E${brow+step})=2`,`TableIII!E${brow+step}-TableIII!E${brow}`),
    guard(`COUNT(H${z},D${j})=2`,`D${j}-H${z}`),units[i]]);
  compare(cols[i]+"."+(step+1)+".gap","Intervals!H"+z,mean(diff(vector(cols[i],step+1),vector(cols[i],1))));
});
text(iv,25,"Upper + and Upper − apply opposite signs to the upper magnitude. Outside both flags a conflict that survives either reading.");
text(iv,26,"Each check assumes a two-sided interval intended to cover the displayed coefficient on its own scale.");
text(iv,27,"A symmetric interval should have β close to its midpoint apart from printing precision. Other intervals can be asymmetric.");
text(iv,28,"Raw gap is condition mean minus baseline. Vowel values are in percentage points. The two rating gaps are in raw points.");
text(iv,29,"The article mentions standardized ratings. Interpret β − gap only if β uses the raw scale.");
text(iv,30,"Common covariates cancel in balanced, additive random-intercept contrasts. Interactions or transformations can change the comparison.");
text(iv,31,"This check does not recover the original model, choose an upper sign or supply corrected coefficients.");
const summary=tab("Summary","Berg et al. (2024)    Speech in noise and electrode selection",[21,14,15,14,15,15,15,18],32);
summary.tabColor=c.teal;
section(summary,5,"Reported and recalculated post hoc correlations");
head(summary,7,["Measure","Paper r","Main r","Paper p","Main p","Full r","Full p","p decision"]);
body(summary,8,14,"I","C",6);
fmt(summary,"C8:C14",2);fmt(summary,"E8:E14",3);hi(summary,"D8:D14");hi(summary,"F8:F14");
warn(summary,"I8:I14",'I8<>"Same"');
labels.forEach((name,i)=>{
  const j=8+i,z=j+11;
  line(summary,j,[name,`=Pearson!D${z}`,`=Pearson!I${j}`,`=Pearson!E${z}`,`=Pearson!J${j}`,
    `=Sensitivity!F${j}`,`=Sensitivity!G${j}`,`=Pearson!J${z}`]);
});
text(summary,16,"Main applies the stated exclusion. Full includes all twelve. Decision compares p < α for the main sample and the article.");
text(summary,17,"Guide defines the changes. The same baseline enters both changes with opposite signs. See Coupling for the covariance terms.");
section(summary,19,"Which values agree with the article?");
head(summary,21,["Comparison","Agree","Fields","Unavailable","","Details","",""]);
body(summary,22,24,"I","C",0);
R(summary,"F22:I24").format.horizontalAlignment="left";
line(summary,22,["Means","=TableIII!B52","=ROWS(TableIII!H8:H49)",'=COUNTIF(TableIII!H8:H49,"n.a.")',null,"Table III, one decimal place"]);
line(summary,23,["Sample SDs","=TableIII!C52","=ROWS(TableIII!I8:I49)",'=COUNTIF(TableIII!I8:I49,"n.a.")',null,"Table III, one decimal place"]);
line(summary,24,["Correlations","=Pearson!H33","=Pearson!I33","=Pearson!J33",null,"Section III.H, two decimal places"]);
warn(summary,"E22:E24","E22>0");
text(summary,26,"A matching p decision can mask a different effect size. Pearson compares the printed and recalculated numbers directly.");
text(summary,27,"The aggregate checks do not establish how a different analysis file, formula or exclusion might alter the original output.");
text(summary,28,"Open Intervals for the published confidence limits. Use Sensitivity to explore the effect of independent baseline noise.");
text(summary,29,"Checks compares formulas with direct calculations from the OSF scores. The published values have a separate comparison above.");
line(pear,32,["Rounded r"],6);
line(pear,32,["Same","Fields","Unavailable"],7);
line(pear,33,['=COUNTIF(H19:H25,"Same")',"=ROWS(H19:H25)",'=COUNTIF(H19:H25,"n.a.")'],7);
R(pear,"F32:J32").format.horizontalAlignment="right";hi(pear,"F32:J32");fmt(pear,"H33:J33",0);
R(pear,"H33:J33").format.horizontalAlignment="right";
const end=7+references.length;
const checks=tab("Checks","Recalculation against the pinned scores",[23,18,18,17,15,23],end+7,7);
section(checks,5,"Excel compared with a separate calculation from paired scores");
head(checks,7,["Measure and test","Live","Direct","Absolute error","Status","Formula cell"]);
body(checks,8,end,"G","C",8);
fmt(checks,"E8:E"+end,"0.00E+00");R(checks,"F8:G"+end).format.horizontalAlignment="center";
assert.equal(new Set(references.map(x=>x[0])).size,references.length);
references.forEach(([name,key,value],k)=>{
  const j=k+8;
  line(checks,j,[name,"="+key,value,guard(`COUNT(C${j}:D${j})=2`,`ABS(C${j}-D${j})`),
    `=IF(AND(COUNT(E${j},$C$${end+2})=2,E${j}<=$C$${end+2}),"Match","Review")`,key]);
});
warn(checks,"F8:F"+end,'F8="Review"');
line(checks,end+2,["Absolute tolerance",1e-6,"Review rows",`=COUNTIF(F8:F${end},"Review")`,"Rows tested",`=ROWS(F8:F${end})`]);
hi(checks,"B"+(end+2)+":G"+(end+2));
R(checks,"C"+(end+2)+":G"+(end+2)).format.horizontalAlignment="center";
fmt(checks,"C"+(end+2),"0.0E+00");warn(checks,"E"+(end+2),"E"+(end+2)+">0");
text(checks,end+4,"Direct uses the paired scores and a separate probability calculation. The column is fixed at build time.");
text(checks,end+5,"The tolerance is absolute. Agreement checks numerical implementation and does not verify the paper’s analysis choices.");
text(checks,end+6,"A change in a yellow input can trigger Review. Restore the original values to check the supplied workbook.");

w.recalculate();
console.log((await w.inspect({kind:"table",range:"Summary!B7:I14",include:"values,formulas",tableMaxRows:8,tableMaxCols:8,maxChars:1500})).ndjson);
console.log((await w.inspect({kind:"match",searchTerm:"#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!",
  options:{useRegex:true,maxResults:10},maxChars:550,summary:"Formula error scan"})).ndjson);
const out=await SpreadsheetFile.exportXlsx(w);
await out.save(bookPath);
const re=await SpreadsheetFile.importXlsx(await FileBlob.load(bookPath));
re.recalculate();
const cell=address=>{
  const [sheet,p]=address.split("!");
  return re.worksheets.getItem(sheet).getRange(p);
};
const val=address=>cell(address).values[0][0];
for (const [idx,name] of names.entries()){
  const sheet=re.worksheets.getItemAt(idx);
  assert.equal(sheet.name,name);
  const {last,bottom}=limits[name];
  const rng="A1:"+last+bottom;
  const grid=sheet.getRange(rng).values;
  const original=S[name].getRange(rng).formulas;
  const restored=sheet.getRange(rng).formulas;
  for(let y=0;y<grid.length;y++)for(let z=0;z<grid[y].length;z++){
    const k=name+"!"+a(z)+(y+1);
    if(original[y][z]) assert(restored[y][z],k);
    const q=grid[y][z];
    assert(!(typeof q==="string"&&/^#(REF!|VALUE!|NUM!|DIV|N\/A|NAME|NULL!|SPILL!|CALC!)/.test(q)),k+" "+q);
    if (original[y][z]?.includes("HYPERLINK")) assert(restored[y][z].includes(original[y][z].split('"')[1]) && q.length>5);
  }
  if(preview){
    const limit=bottom>50?28:bottom;
    for(let start=1;start<=bottom;start+=limit){
      const range="A"+start+":"+last+Math.min(bottom,start+limit-1);
      const pic=await re.render({sheetName:name,range,scale:1,format:"png"});
      await fs.writeFile(path.join(preview,name+"-"+start+".png"),new Uint8Array(await pic.arrayBuffer()));
    }
  }
}
const checkGrid=cell("Checks!B8:G"+end).values;
const missed=checkGrid.filter(z=>z[4]!=="Match");
console.log("Agreement rows",checkGrid.length,"requiring review",missed.length,JSON.stringify(missed.slice(0,10)));
console.log("Maximum error",Math.max(...checkGrid.map(z=>z[3])));
assert.equal(missed.length,0);
assert.equal(val("Checks!E"+(end+2)),0);
assert.equal(val("Summary!I11"),"Differs");
assert.equal(val("Summary!I8"),"Same");
assert.equal(val("Intervals!J8"),"Yes");
assert.equal(val("Intervals!J10"),"Yes");
assert.equal(val("TableIII!E52"),0);
assert.equal(val("Summary!C22"),42);
assert.equal(val("Summary!C23"),40);
assert.equal(val("Summary!C24"),0);
assert.equal(val("Sensitivity!J22"),"Yes");
function challenge(addr,value,spot,valid) {
  const before=val(addr),base=val(spot);
  cell(addr).values=[[value]];
  re.recalculate();
  const actual=val(spot);
  console.log("Test",addr,value,"=>",spot,actual);
  assert(valid(actual),spot);
  cell(addr).values=[[before]];
  re.recalculate();
  assert.equal(val(spot),base,spot);
}
const originalR=val("Summary!D11");
challenge("Moments!C59",null,"Summary!D11",v=>v==="n.a.");
challenge("Moments!D59",val("Moments!D59")+1,"Summary!D11",v=>typeof v==="number"&&v!==originalR);
challenge("Moments!D8",null,"TableIII!E8",v=>v==="n.a.");
challenge("Moments!D8",0,"TableIII!E8",v=>v===0);
challenge("Reported!C59",null,"Summary!C11",v=>v==="n.a.");
challenge("Reported!D59",0,"Summary!E11",v=>v===0);
challenge("Guide!C8",0,"Summary!D11",v=>v==="n.a.");
challenge("Guide!C10",.001,"Summary!I11",v=>v==="Same");
challenge("Guide!C11",0,"Sensitivity!I22",v=>Math.abs(v-originalR)<1e-10);
challenge("Guide!C11",null,"Sensitivity!I22",v=>v==="n.a.");
challenge("Guide!C11",1,"Sensitivity!J22",v=>v==="No");
challenge("Reported!D67",-.84,"Intervals!J8",v=>v==="No");
console.log("Reopened workbook and restored input checks passed.");
