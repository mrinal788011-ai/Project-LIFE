// Dependency-free script-level checks. This is not a native browser test.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const html = fs.readFileSync(process.argv[2] || path.resolve(__dirname,'../docs/index.html'),'utf8');
const parsed = JSON.parse(html.match(/<script id="data" type="application\/json">(.*?)<\/script>/s)[1]);
const script = html.match(/<script>\s*([\s\S]*?)<\/script>/)[1];
class Element {
 constructor(){this.children=[];this.textContent='';this.value='';this.classes=new Set();this.classList={toggle:(c,v)=>v?this.classes.add(c):this.classes.delete(c)}}
 setAttribute(k,v){this[k]=v}
 getAttribute(k){return this[k]}
 removeAttribute(k){delete this[k]}
 appendChild(x){this.children.push(x);return x}
 append(...xs){this.children.push(...xs)}
 replaceChildren(...xs){this.children=xs}
 click(){this.onclick?.()}
}
const els={};let tickFn=null,downloaded;
const doc={getElementById:(id)=>els[id]??(els[id]=new Element()),createElement:()=>new Element(),addEventListener(){}};
doc.getElementById('data').textContent=JSON.stringify(parsed);
const context={document:doc,console,Blob,URL:{createObjectURL:b=>{downloaded=b;return 'blob:test'},revokeObjectURL(){}},setTimeout(){},setInterval:f=>{tickFn=f;return 1},clearInterval:()=>{tickFn=null}};
vm.runInNewContext(script,context);
assert.ok(parsed.recordings.some(r=>r.label==='Mixed sender pair'));
const retry = parsed.recordings.find(r=>r.label==='Two disruptions, one retry').data.events;
assert.deepEqual(retry.filter(e=>e.sent).map(e=>e.tick),
                 [...Array(12).keys(),20,21,22,23,24,25,26,27]);
assert.deepEqual(retry.filter(e=>e.sent && !e.success).map(e=>e.tick),[8,9,10,11,24,25,26,27]);
for(let j=0;j<parsed.recordings.length;j++){
 const rec=parsed.recordings[j];
 els.recording.value=j;els.recording.onchange();
 const outcomes = [0, 0, 0];
 for (const event of rec.data.events) {
   if (!event.claim) continue;
   if (event.action !== event.claim.cell) outcomes[2]++;
   else if (event.observed === event.claim.kind) outcomes[0]++;
   else outcomes[1]++;
 }
 const cells = els.comparisons.children[j].children;
 assert.deepEqual(cells.slice(3, 6).map(cell => Number(cell.textContent)), outcomes);
 const spent = rec.data.events.reduce((total, e) => total + e.message_cost, 0);
 const finds = rec.data.events.filter(e => e.observed === 'resource').length;
 assert.equal(Number(cells[6].textContent), rec.data.events[0].world_seed);
 assert.equal(Number(cells[7].textContent), spent);
 assert.equal(Number(cells[8].textContent), 100 * finds - spent);
 console.log(rec.label, 'confirmed/contradicted/unchecked', outcomes.join('/'));
 assert.equal(els.ticks.children.length,rec.data.events.length);
 const visits = {Adam: ["unvisited","unvisited"], Eve: ["unvisited","unvisited"]};
 const memory = {Adam: {}, Eve: {}};
 for(let i=0;i<rec.data.events.length;i++){
   els.ticks.children[i].click();
   const e=rec.data.events[i];
   visits[e.receiver][e.action] = e.observed+' at tick '+e.tick;
   for (const name of ['Adam','Eve']) {
     const cells = visits[name];
     assert.equal(els[name.toLowerCase()+'Visits'].textContent,
                  'Latest visits: Cell 0 — '+cells[0]+' · Cell 1 — '+cells[1]);
   }
   // The sender observes its alternating cell even on silent ticks.
   const senderCell=e.tick%2;
   const senderKind=senderCell===e.action ? e.observed : (e.observed==='resource'?'hazard':'resource');
   memory[e.sender][senderCell]=[senderKind,'direct',e.tick];
   if(e.claim) memory[e.receiver][e.claim.cell]=[e.claim.kind,'testimony',e.tick];
   const before=memory[e.receiver][e.action]??null;
   const after=[e.observed,'direct',e.tick];
   assert.deepEqual(e.belief_update,{cell:e.action,before,after});
   assert.ok(els.belief.textContent.includes(after[0]+' (direct, tick '+e.tick+')'));
   memory[e.receiver][e.action]=after;
   assert.deepEqual(JSON.parse(els.raw.textContent),e);
   assert.equal(els.points.textContent,rec.data.events.slice(0,i+1).reduce((a,v)=>a+v.net_points,0));
   assert.equal(els['kind'+e.action].textContent.toLowerCase(),e.observed);
   if(rec.label==='Mixed sender pair'){
     assert.equal(Boolean(e.sent), e.sender==='Adam');
     assert.equal(els.prior.textContent, e.sender==='Adam'
       ? 'Adam sent a report. Prior totals: Silent 600 · Send 800 points'
       : 'Eve stayed silent. Prior totals: Silent 1100 · Send 800 points');
   }
   assert.equal(els.timeline.value,i);
 }
 console.log(rec.label,rec.data.events.filter(e=>e.success).length,rec.data.events.filter(e=>e.sent).length,rec.data.events.reduce((a,v)=>a+v.net_points,0));
}
els.recording.value=0;els.recording.onchange();
els.play.click();assert.ok(tickFn);tickFn();assert.equal(els.timeline.value,1);
els.stop.click();assert.equal(tickFn,null);assert.equal(els.timeline.value,1);
els.previous.click();assert.equal(els.timeline.value,0);
els.next.click();assert.equal(els.timeline.value,1);
els.timeline.value=17;els.timeline.oninput();assert.equal(JSON.parse(els.raw.textContent).tick,17);
els.download.click();
downloaded.text().then(s=>{assert.deepEqual(JSON.parse(s),parsed.recordings[0].data);console.log(`PASS: ${parsed.recordings.reduce((n,r)=>n+r.data.events.length,0)} events, cumulative scores, cell state, timeline controls, stop, and export (DOM mocks).`)});
