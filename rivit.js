// node rivit.js index.html : sivun hinnat koneluettavana (ilman AUTO-hintakorjauksia, mukana itsestään lisätyt)
const h=require('fs').readFileSync(process.argv[2],'utf8').replace(/\/\*AUTO\*\/[\s\S]*?\/\*LOPPU\*\//,()=>'const AUTO='+JSON.stringify({n:(()=>{try{return JSON.parse(require('fs').readFileSync('lisatyt.json','utf8'))}catch{return[]}})()})+';');
const s=[...h.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(x=>x[1]).find(x=>x.includes('const STOCK='));
const {ALL}=new Function(s.slice(s.indexOf('{')+1,s.indexOf('const ICON='))+';return{ALL}')();
console.log(JSON.stringify(ALL.flatMap(m=>m.offs.filter(o=>o.deep).map(o=>({s:o.s,c:m.c,n:m.n,b:m.b,h:o.h,p:o.p,o:o.o,u:o.u,v:o.v?(o.v.length?1:0):-1,w:m.w?1:0})))));
