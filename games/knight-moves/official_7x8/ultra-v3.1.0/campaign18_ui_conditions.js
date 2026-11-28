'use strict';
// Instrument only a disposable copy of ui.js. Measure observed decision outcomes,
// not V8 source-range identities. Original expression values are preserved.
const fs=require('node:fs'),acorn=require('internal/deps/acorn/acorn/dist/acorn');
const src=fs.readFileSync(process.argv[2],'utf8'),ast=acorn.parse(src,{ecmaVersion:'latest',locations:true});
const items=[];
function add(expr,kind,nullish=false){if(!expr)return;items.push({id:items.length,start:expr.start,end:expr.end,line:expr.loc.start.line,column:expr.loc.start.column,kind,nullish,expression:src.slice(expr.start,expr.end)});}
function walk(n){if(!n||typeof n!=='object')return;
 if(['IfStatement','ConditionalExpression','WhileStatement','DoWhileStatement','ForStatement'].includes(n.type))add(n.test,n.type);
 if(n.type==='LogicalExpression')add(n.left,n.operator,n.operator==='??');
 for(const [k,v] of Object.entries(n)){if(['loc','start','end'].includes(k))continue;if(Array.isArray(v))v.forEach(walk);else if(v&&typeof v==='object')walk(v);}
}walk(ast);
const opens=new Map(),closes=new Map();for(const x of items){if(!opens.has(x.start))opens.set(x.start,[]);if(!closes.has(x.end))closes.set(x.end,[]);opens.get(x.start).push(x);closes.get(x.end).push(x);}
let out='';for(let i=0;i<=src.length;i++){for(const x of (closes.get(i)||[]).sort((a,b)=>b.start-a.start||b.id-a.id))out+=`),${x.nullish})`;for(const x of (opens.get(i)||[]).sort((a,b)=>b.end-a.end||a.id-b.id))out+=`__km18Condition(${x.id},(`;out+=src[i]||'';}
const pre=`\nconst __km18Counts=globalThis.__km18Counts=Array.from({length:${items.length}},()=>[0,0]);\nfunction __km18Condition(i,v,n){__km18Counts[i][+(n?v!=null:!!v)]++;return v;}\n`;
if(!out.startsWith("'use strict';"))throw Error('Expected strict source');out=out.replace("'use strict';","'use strict';"+pre);acorn.parse(out,{ecmaVersion:'latest'});fs.writeFileSync(process.argv[3],out);fs.writeFileSync(process.argv[4],JSON.stringify(items,null,2));console.log('instrumented decisions',items.length);
