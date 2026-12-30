// Run the actual interaction code with a small DOM and a deterministic clock.
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict');
const source = fs.readFileSync(__dirname + '/../src/app.js','utf8');
function node(){
  return {children:[],attrs:{},dataset:{},style:{},classList:{toggle(){}},textContent:'',
    append(n){this.children.push(n)},setAttribute(k,v){this.attrs[k]=v}};
}
const nodes={};
const get=id=>nodes[id]??=node(), timers=new Map();
let n=0, random=0;
const env={document:{getElementById:id=>id==='preview'?null:get(id),querySelectorAll:()=>[],querySelector:()=>null,
    documentElement:node(),createElement:node},matchMedia:()=>({matches:false}),
    setTimeout:(fn,t)=>{timers.set(++n,[fn,t]);return n},clearTimeout:i=>timers.delete(i),
    Math:Object.assign(Object.create(Math),{random:()=>random})};
vm.runInNewContext(source+'; ',env);
function flush(){for(const [fn] of [...timers.values()].sort((a,b)=>a[1]-b[1]))fn();timers.clear()}
const lights=nodes.lights.children;
const seen = new Set();
assert.equal(lights.length,6);
assert.match(get('status').textContent,/1 · 2 · 4 · 5/);
for(let k=1;k<=24;k++){
  get('play').onclick(); assert(lights.every(b=>b.disabled));flush();
  assert.equal(get('dial').dataset.phase,'answer');
  const i=k%24,s=Math.floor(i/4),d=(i%4<2?1:-1),m=i%2===0?2:1;
  const seq=[0,1,1+m,2+m].map(v=>(s+d*v+6)%6);
  seen.add(seq.join(','));
  if(k===1){lights[0].onclick();get('play').onclick();flush()}
  seq.forEach(v=>lights[v].onclick());
  assert.match(get('status').textContent,/完全正确/);
}
assert.equal(seen.size,24);
get('play').onclick();flush();[0,0,0,0].forEach(i=>lights[i].onclick());
assert.match(get('status').textContent,/原路径/);
get('again').onclick();get('again').onclick();get('again').onclick();flush();
assert.equal(get('dial').dataset.phase,'example');
get('lang').onclick();assert.match(get('status').textContent,/Path/);
console.log('24 routes, replay, wrong answer, cancellation and language change OK');
