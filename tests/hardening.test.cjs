const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const os=require('node:os');
const path=require('node:path');
const {spawnSync}=require('node:child_process');

const root=path.resolve(__dirname,'..');
const read=p=>fs.readFileSync(path.join(root,'dist',p),'utf8');
const readBin=p=>fs.readFileSync(path.join(root,'dist',p));

const build=spawnSync(process.execPath,['scripts/build.mjs'],{cwd:root,encoding:'utf8'});
assert.equal(build.status,0,build.stderr);

function pngSize(buf){
 assert.deepEqual([...buf.subarray(0,8)],[0x89,0x50,0x4e,0x47,0x0d,0x0a,0x1a,0x0a],'valid PNG signature');
 return {width:buf.readUInt32BE(16),height:buf.readUInt32BE(20)};
}

test('favicon ICO and PNG icons exist with valid formats, head links and provenance',()=>{
 const ico=readBin('favicon.ico');
 assert.equal(ico.readUInt16LE(0),0,'ICO reserved bytes');
 assert.equal(ico.readUInt16LE(2),1,'ICO type');
 assert.equal(ico.readUInt16LE(4),3,'ICO contains 3 sizes');

 assert.deepEqual(pngSize(readBin('assets/favicon-48.png')),{width:48,height:48});
 assert.deepEqual(pngSize(readBin('assets/apple-touch-icon.png')),{width:180,height:180});

 const htmlFiles=['index.html','release-date/index.html','changes/index.html','teaser/index.html','lol-2/index.html','map/index.html','about/index.html','404.html'];
 for(const file of htmlFiles){
  const html=read(file);
  assert.ok(html.includes('<link rel="icon" href="/favicon.ico" sizes="any">'),`${file} links favicon.ico`);
  assert.ok(html.includes('<link rel="icon" href="/favicon.svg" type="image/svg+xml">'),`${file} links favicon.svg`);
  assert.ok(html.includes('<link rel="icon" href="/assets/favicon-48.png" type="image/png" sizes="48x48">'),`${file} links favicon-48.png`);
  assert.ok(html.includes('<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png" sizes="180x180">'),`${file} links apple-touch-icon.png`);
 }

 const provenance=JSON.parse(fs.readFileSync(path.join(root,'public/art-sources.json'),'utf8'));
 const paths=new Set(provenance.assets.map(a=>a.path));
 for(const expected of [
  '/favicon.svg','/favicon.ico','/assets/favicon-48.png','/assets/apple-touch-icon.png',
  '/assets/editorial-horizon-timeline.webp','/assets/editorial-hextech-engine.webp',
  '/assets/editorial-summoners-rift.webp','/assets/editorial-runes-forge.webp',
  '/assets/editorial-teaser-lens.webp','/assets/diagram-release-roadmap.webp',
  '/assets/diagram-update-vs-sequel.webp','/assets/diagram-season1-vs-newdawn.webp',
  '/assets/diagram-rift-evidence.webp','/assets/diagram-evidence-ladder.webp'
 ]){
  assert.ok(paths.has(expected),`art-sources.json records ${expected}`);
 }
});

test('_headers sets HSTS sitewide and X-Robots-Tag noindex only for pages.dev hosts',()=>{
 const headers=read('_headers');
 const blocks=headers.trim().split(/\r?\n\r?\n/);
 const rootBlock=blocks.find(b=>b.startsWith('/*\n'));
 assert.ok(rootBlock,'/* header block exists');
 assert.match(rootBlock,/Strict-Transport-Security:\s*max-age=31536000;\s*includeSubDomains/);
 assert.doesNotMatch(rootBlock,/X-Robots-Tag:\s*noindex/i,'production custom domain is indexable');

 const cssBlock=blocks.find(b=>b.startsWith('/site.css\n'));
 assert.ok(cssBlock,'/site.css cache header block exists');
 assert.match(cssBlock,/Cache-Control:\s*public,\s*max-age=0,\s*must-revalidate/);

 const prodPagesBlock=blocks.find(b=>b.startsWith('https://:project.pages.dev/*\n'));
 assert.ok(prodPagesBlock,'pages.dev host header block exists');
 assert.match(prodPagesBlock,/X-Robots-Tag:\s*noindex/);

 const previewPagesBlock=blocks.find(b=>b.startsWith('https://:version.:project.pages.dev/*\n'));
 assert.ok(previewPagesBlock,'preview pages.dev host header block exists');
 assert.match(previewPagesBlock,/X-Robots-Tag:\s*noindex/);
});

test('llms.txt exposes only published guides, status, timeline and verified sources',()=>{
 const llms=read('llms.txt');
 const content=JSON.parse(fs.readFileSync(path.join(root,'src/data/content.json'),'utf8'));
 const dates=JSON.parse(fs.readFileSync(path.join(root,'src/data/page-dates.json'),'utf8'));

 assert.match(llms,/^# New Dawn LoL\b/);
 assert.ok(llms.includes('Canonical origin: https://newdawnlol.com'));
 assert.ok(llms.includes('Sitemap: https://newdawnlol.com/sitemap.xml'));

 for(const item of content.releaseStatus){
  assert.ok(llms.includes(`- ${item.label}: ${item.value}`),`llms.txt has ${item.label}`);
 }
 for(const item of content.timeline){
  assert.ok(llms.includes(`- ${item.date} — ${item.label} (${item.status}):`),`llms.txt has timeline ${item.label}`);
 }
 for(const page of content.pages.filter(p=>p.published)){
  assert.ok(llms.includes(`](https://newdawnlol.com${page.route}):`),`llms.txt links ${page.route}`);
  assert.ok(llms.includes(`(Source checked: ${dates[page.route]})`),`llms.txt includes maintained date for ${page.route}`);
 }
 for(const draft of content.pages.filter(p=>!p.published)){
  assert.ok(!llms.includes(`https://newdawnlol.com${draft.route}`),`llms.txt excludes draft ${draft.route}`);
 }
 for(const src of content.sources){
  assert.ok(llms.includes(`](${src.url})`),`llms.txt cites source ${src.id}`);
 }
});

test('llms.txt respects SITE_URL and indexing=false in isolated builds',()=>{
 const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'newdawn-llms-test-'));
 try{
  for(const dir of ['src','public','scripts'])fs.cpSync(path.join(root,dir),path.join(tmp,dir),{recursive:true});
  fs.writeFileSync(path.join(tmp,'package.json'),'{"type":"module"}');
  const sitePath=path.join(tmp,'src/data/site.json');
  const site=JSON.parse(fs.readFileSync(sitePath,'utf8'));
  site.indexing=false;
  fs.writeFileSync(sitePath,JSON.stringify(site));
  const res=spawnSync(process.execPath,['scripts/build.mjs'],{cwd:tmp,encoding:'utf8',env:{...process.env,SITE_URL:'https://staging.example.test'}});
  assert.equal(res.status,0,res.stderr);
  const llms=fs.readFileSync(path.join(tmp,'dist/llms.txt'),'utf8');
  assert.ok(llms.includes('Canonical origin: https://staging.example.test'));
  assert.ok(llms.includes('Indexing is disabled for this build.'));
  assert.ok(!llms.includes('https://staging.example.test/release-date/'));
  const headers=fs.readFileSync(path.join(tmp,'dist/_headers'),'utf8');
  assert.match(headers,/\/\*\n[\s\S]*X-Robots-Tag: noindex, follow/);
 }finally{fs.rmSync(tmp,{recursive:true,force:true});}
});

test('figure captions group copyright or original credit cleanly and every editorial page is well-illustrated',()=>{
 const css=read('site.css');
 assert.ok(css.includes('.editorial-image figcaption{display:flex;flex-wrap:wrap;'));
 assert.ok(css.includes('.editorial-image .caption-meta{white-space:nowrap}'));
 assert.ok(css.includes('.article p.section-lead{'));
 assert.ok(css.includes('.related-card{'));

 const content=JSON.parse(fs.readFileSync(path.join(root,'src/data/content.json'),'utf8'));
 const publishedHeroes=content.pages.filter(p=>p.published).map(p=>p.heroImage?.src);
 assert.equal(new Set(publishedHeroes).size,publishedHeroes.length,'every published editorial page has a unique hero image');

 for(const file of ['index.html','release-date/index.html','changes/index.html','teaser/index.html','lol-2/index.html','map/index.html']){
  const html=read(file);
  const captions=[...html.matchAll(/<figcaption>([\s\S]*?)<\/figcaption>/g)].map(m=>m[1]);
  assert.ok(captions.length>=4,`${file} has at least 4 illustrated figures (got ${captions.length})`);
  for(const cap of captions){
   assert.match(cap,/^<span class="caption-text">[^<]+<\/span> <span class="caption-meta">(?:© Riot Games · <a href="https:\/\/[^"]+">Original source ↗<\/a>|Original graphic · <a href="https:\/\/[^"]+">Source basis ↗<\/a>)<\/span>$/);
  }
  assert.ok(html.includes('class="section-lead"'),`${file} highlights section lead answers`);
  assert.equal((html.match(/class="related-card"/g)||[]).length,5,`${file} renders 5 illustrated related guide cards`);
 }
});

test('package.json test script uses cross-platform runner without shell globs',()=>{
 const pkg=JSON.parse(fs.readFileSync(path.join(root,'package.json'),'utf8'));
 assert.equal(pkg.scripts.test,'node scripts/test.mjs');
 assert.doesNotMatch(pkg.scripts.test,/\*/);
});
