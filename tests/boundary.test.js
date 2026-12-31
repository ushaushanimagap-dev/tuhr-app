// Run with node tests/boundary.test.js [index.html]
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const html=fs.readFileSync(process.argv[2]||path.join(__dirname,'../index.html'),'utf8');
function cut(a,b){const i=html.indexOf(a),j=html.indexOf(b,i);assert(i>=0&&j>i);return html.slice(i,j);}
const {HZ,kdState}=new Function(cut('const HZ = (function(){',"if(typeof module!=='undefined') module.exports=HZ;")+
  "const DAY=HZ.DAY,KD={prof:{who:'o'},gusl:{}};"+
  cut('function kdState(D,now){','const RL=')+'return {HZ,kdState}')();
const day=HZ.DAY, t=Date.UTC(2026,0,1,8);
const run=blood=>HZ.compute({mode:'h',who:'o',H:7*day,T:23*day,anchor:NaN,blood,ongoing:false,trackHabit:true});
for(const minutes of [4318,4319,4320,4321]){
 const result=run([[t,t+60000*minutes]]);
 assert.equal(result.hk.length,minutes<4320?0:1,String(minutes));
}
assert.equal(HZ.dur(4319*60000),'2 кун 23 соат 59 дақиқа');
const r=run([[t,t+5*day]]);
assert.equal(r.st.H,5*day);
const D={hk:r.hk,tl:[],odat:{H:r.st.H}};
assert.equal(kdState(D,t+6*day).odatEnd,t+7*day);
assert.equal(kdState(D,t+7*day).odatEnd,null);
const next=run([[t,t+5*day],[t+30*day,t+34*day]]);
assert.equal(next.hk.at(-1).priorH,5*day);
console.log('OK: 72-hour boundary, minute display, prior and updated habits');
