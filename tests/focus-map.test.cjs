const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const c=require('../src/data/content.json');
require('node:child_process').execFileSync(process.execPath,['scripts/build.mjs']);
test('sequel page names the full game in title, H1 and introduction without changing URL',()=>{
 const page=c.pages.find(p=>p.route==='/lol-2/');
 assert.match(page.title,/^League of Legends 2:/);
 assert.equal(page.heading,'Is League of Legends 2 Coming Out?');
 assert.match(page.intro,/League of Legends 2/);
});
test('changes consolidate runes, champions and labeled rumors; teaser provides a viewing checklist',()=>{
 const changes=c.pages.find(p=>p.route==='/changes/');
 for(const id of ['runes-talents','champion-continuity','client-visuals','unconfirmed'])assert.ok(changes.sections.some(s=>s.id===id));
 assert.ok(c.pages.find(p=>p.route==='/teaser/').sections.some(s=>s.id==='viewing-checklist'));
});
test('map page has system-grouped evidence ledgers, context and links rather than invented final geometry',()=>{
 const page=c.pages.find(p=>p.route==='/map/');assert.equal(page.published,true);
 assert.match(page.title,/New Dawn Map/);
 for(const id of ['evidence-ledger','jungle-layout','jungle-objectives']){
  const sec=page.sections.find(s=>s.id===id);
  assert.ok(sec&&sec.table&&sec.table.headers.length===2&&sec.table.rows.length>=3,`/map/ ${id} has two-column table`);
 }
 assert.ok(page.sections.some(s=>s.id==='current-baseline'));
 assert.ok(page.relatedRoutes.includes('/changes/'));
 assert.ok(fs.existsSync('dist/map/index.html'));
 const homeHtml=fs.readFileSync('dist/index.html','utf8');
 assert.match(homeHtml,/class="context-link" href="\/map\/"/,'homepage includes contextual body link to /map/');
});
