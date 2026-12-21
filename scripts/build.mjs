import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {siteOrigin, validateContent} from './validate.mjs';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const load = name => JSON.parse(fs.readFileSync(path.join(root, 'src/data', name + '.json'), 'utf8'));
const site = load('site'), dates = load('page-dates'), locales = load('locales');
const origin = siteOrigin(process.env.SITE_URL || site.url);
const content = validateContent(load('content'), dates, site, locales);
const pages = content.pages.filter(p => p.published);
const esc = value => String(value).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const json = value => JSON.stringify(value).replace(/</g, '\\u003c');
const source = id => content.sources.find(s => s.id === id);
const citations = ids => `<p class="citations">${ids.map(id => `<a href="${esc(source(id).url)}">${esc(source(id).title)} ↗</a>`).join('')}</p>`;
// Render completely in isolation. A missing asset or render error keeps the last build intact.
const destination = path.join(root, 'dist');
const output = fs.mkdtempSync(path.join(root, '.newdawn-build-'));
process.on('exit', () => fs.rmSync(output, {recursive:true, force:true}));
fs.cpSync(path.join(root, 'public'), output, {recursive:true});
const write = (file, text) => { const target = path.join(output, file); fs.mkdirSync(path.dirname(target), {recursive:true}); fs.writeFileSync(target, text); };
write('site.css', fs.readFileSync(path.join(root,'src/styles/site.css'), 'utf8')+'\n'+fs.readFileSync(path.join(root,'src/styles/editorial.css'), 'utf8'));
const pageLabel = page => page.navLabel || page.heading;
const nav = route => `<a class="skip" href="#main">Skip to content</a><header class="header shell"><a class="brand" href="/" aria-label="New Dawn LoL home"><span class="brand-mark" aria-hidden="true">&#9682;</span> NEW DAWN<span class="brand-suffix"> / LOL</span></a><nav aria-label="Main navigation">${pages.map(page=>`<a href="${esc(page.route)}"${route===page.route?' aria-current="page"':''}>${esc(pageLabel(page))}</a>`).join('')}</nav></header>`;
const footer = `<footer class="shell footer"><a class="brand" href="/">NEW DAWN / LOL</a><p>An independent League of Legends guide. Not affiliated with or endorsed by Riot Games. Game names and trademarks belong to their owners.</p><div><a href="/about/">About, sources & credits</a><a href="https://www.leagueoflegends.com/en-us/new-dawn/">Official Riot updates ↗</a></div></footer>`;
function document({route, title, description, body, indexable = true, schema = [], lang = 'en', alternates = []}) {
  const url = origin + route;
  return `<!doctype html><html lang="${esc(lang)}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${esc(title)}</title><meta name="description" content="${esc(description)}"><meta name="theme-color" content="#0c1214"><link rel="canonical" href="${esc(url)}">${(!site.indexing || !indexable) ? '<meta name="robots" content="noindex,follow">' : ''}${alternates.map(p => `<link rel="alternate" hreflang="${esc(p.lang)}" href="${esc(origin+p.route)}">`).join('')}${alternates.length ? `<link rel="alternate" hreflang="x-default" href="${esc(origin+(alternates.find(p=>p.lang==='en')?.route || route))}">` : ''}<meta property="og:type" content="website"><meta property="og:site_name" content="New Dawn LoL"><meta property="og:title" content="${esc(title)}"><meta property="og:description" content="${esc(description)}"><meta property="og:url" content="${esc(url)}"><meta property="og:image" content="${esc(origin+site.socialImage)}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="New Dawn LoL — independent 2027 update guide"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="${esc(title)}"><meta name="twitter:description" content="${esc(description)}"><meta name="twitter:image" content="${esc(origin+site.socialImage)}"><link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/assets/favicon-48.png" type="image/png" sizes="48x48"><link rel="apple-touch-icon" href="/assets/apple-touch-icon.png" sizes="180x180"><link rel="stylesheet" href="/site.css">${schema.length ? `<script type="application/ld+json">${json({'@context':'https://schema.org','@graph':schema})}</script>` : ''}</head><body>${nav(route)}${body}${footer}</body></html>`;
}
function timeline() {
  return `<section class="timeline" id="timeline"><span class="eyebrow">03 / THE ROAD AHEAD</span><h2>The New Dawn timeline</h2><ol>${content.timeline.map(item=>`<li><span class="timeline-date">${esc(item.date)}</span><h3>${esc(item.label)}</h3><span class="badge">${esc(item.status)}</span><p>${esc(item.detail)}</p>${citations([item.sourceId])}</li>`).join('')}</ol></section>`;
}
function figure(image,hero=false){
 if(!image)return '';
 if(!fs.existsSync(path.join(root,'public',image.src)))throw Error('Missing editorial image: '+image.src);
 const credit = image.original
   ? `Original graphic · <a href="${esc(source(image.sourceId).url)}">Source basis ↗</a>`
   : `© Riot Games · <a href="${esc(source(image.sourceId).url)}">Original source ↗</a>`;
 return `<figure class="editorial-image ${hero?'hero-art':''}"><img src="${esc(image.src)}" width="${image.width||1280}" height="${image.height||720}" alt="${esc(image.alt)}" ${hero?'fetchpriority="high"':'loading="lazy"'} decoding="async"><figcaption><span class="caption-text">${esc(image.caption)}</span> <span class="caption-meta">${credit}</span></figcaption></figure>`;
}
for (const page of pages) {
  const home = page.route === '/';
  const ids = [...new Set([...page.sections.flatMap(s=>[...s.sourceIds,...(s.image?[s.image.sourceId]:[])]), ...(page.heroImage?[page.heroImage.sourceId]:[]), ...(page.showTimeline===false?[]:content.timeline.map(t=>t.sourceId))])];
  const relatedLinks = s => {
    const list = Array.isArray(s.related) ? s.related : s.related ? [s.related] : [];
    if (!list.length) return '';
    const html = list.map(link => `<a class="context-link" href="${esc(link.href)}">${esc(link.label)} →</a>`).join('');
    return list.length > 1 ? `<div class="context-links">${html}</div>` : html;
  };
  const section = s => `<section class="fact-section${s.image?' has-figure':''}" id="${esc(s.id)}"><span class="eyebrow">${esc(s.label)}</span><h2>${esc(s.heading)}</h2>${s.status ? `<span class="badge">${esc(s.status)}</span>` : ''}<p class="section-lead">${esc(s.text)}</p>${figure(s.image)}${s.table?`<div class="comparison-scroll" tabindex="0" role="region" aria-label="${esc(s.heading)} comparison"><table><thead><tr>${s.table.headers.map(h=>`<th scope="col">${esc(h)}</th>`).join('')}</tr></thead><tbody>${s.table.rows.map(row=>`<tr>${row.map(cell=>`<td>${esc(cell)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`:''}${(s.paragraphs||[]).map(p=>`<p>${esc(p)}</p>`).join('')}${relatedLinks(s)}${citations(s.sourceIds)}</section>`;
  const body = `<main id="main"><section class="hero ${home?'home-hero':'release-hero'}"><div class="shell hero-content"><div class="hero-copy">${home ? '' : '<div class="breadcrumb"><a href="/">New Dawn</a><span>/</span>'+esc(pageLabel(page))+'</div>'}<span class="eyebrow">${esc(page.eyebrow)}</span><h1>${home ? 'LEAGUE OF LEGENDS<span>NEW DAWN</span>' : esc(page.heading)}</h1><p class="hero-lead">${esc(page.lead)}</p><p class="hero-intro">${esc(page.intro)}</p><div class="hero-actions"><a class="button" href="${home?'/release-date/':page.showTimeline===false?'#'+page.sections[0].id:'#timeline'}">${home?'Check the release window':page.showTimeline===false?'Read the guide':'See the timeline'} <span aria-hidden="true">↗</span></a><a class="text-link" href="https://www.leagueoflegends.com/en-us/new-dawn/">Official New Dawn hub ↗</a></div><p class="reviewed">SOURCE CHECKED <time datetime="${dates[page.route]}">${dates[page.route]}</time><span>Independent fan guide</span></p></div>${figure(page.heroImage,true)}</div></section><div class="shell status-strip">${content.releaseStatus.map(item => `<div><span class="eyebrow">${esc(item.label)}</span><strong>${esc(item.value)}</strong></div>`).join('')}</div><div class="shell reading-layout"><aside class="on-this-page"><span class="eyebrow">IN THIS GUIDE</span><nav aria-label="On this page">${page.sections.slice(0,2).map(s=>`<a href="#${s.id}">${esc(s.heading)}</a>`).join('')}${page.showTimeline===false?'':'<a href="#timeline">Timeline</a>'}${page.sections.slice(2).map(s=>`<a href="#${s.id}">${esc(s.heading)}</a>`).join('')}<a href="#faq">Common questions</a><a href="#sources">Sources & review</a></nav><p>Facts first.<br>Speculation labeled.</p></aside><article class="article">${page.sections.slice(0,2).map(section).join('')}${page.showTimeline===false?'':timeline()}${page.sections.slice(2).map(section).join('')}<section id="faq" class="faq"><span class="eyebrow">05 / COMMON QUESTIONS</span><h2>A few things worth clearing up</h2>${page.faq.map(f=>`<details><summary>${esc(f.question)}</summary><p>${esc(f.answer)}</p></details>`).join('')}</section><section id="sources" class="sources"><span class="eyebrow">06 / CHECK THE ORIGINAL</span><h2>Sources & editorial notes</h2><p>Reviewed on <time datetime="${dates[page.route]}">${dates[page.route]}</time>. Planned milestones can change. A missing date means it has not been established by these sources.</p><ul>${ids.map(id=>{const s=source(id);return `<li><a href="${esc(s.url)}">${esc(s.title)} ↗</a><small>${esc(s.type)}${s.checked ? ' · Checked '+esc(s.checked) : ''}</small><p>${esc(s.note)}</p></li>`;}).join('')}</ul></section><a class="related" href="${home?'/release-date/':'/'}"><span class="eyebrow">KEEP READING</span><strong>${home?'LoL New Dawn release date':'Back to the New Dawn overview'} <span aria-hidden="true">↗</span></strong></a>${page.relatedRoutes?`<nav class="related-pages" aria-label="Related guides">${page.relatedRoutes.map(route=>{const target=pages.find(p=>p.route===route);return `<a class="related-card" href="${esc(route)}">${target.heroImage?`<img src="${esc(target.heroImage.src)}" width="320" height="180" alt="" loading="lazy" decoding="async">`:''}<span class="related-card-body"><strong>${esc(pageLabel(target))} <span aria-hidden="true">↗</span></strong><small>${esc(target.lead)}</small></span></a>`;}).join('')}</nav>`:''}</article></div></main>`;
  const schema = [{'@type':'WebPage','@id':origin+page.route+'#webpage',url:origin+page.route,name:page.title,description:page.description,inLanguage:page.lang,dateModified:dates[page.route]}, ...(home ? [{'@type':'WebSite',url:origin+'/',name:site.name,inLanguage:page.lang}] : [{'@type':'BreadcrumbList',itemListElement:[{'@type':'ListItem',position:1,name:'New Dawn',item:origin+'/'},{'@type':'ListItem',position:2,name:pageLabel(page),item:origin+page.route}]}])];
  // Translation groups are explicit, so unrelated routes never become language alternates.
  const alternates = page.translationKey ? pages.filter(p=>p.translationKey===page.translationKey) : [];
  write(page.route === '/' ? 'index.html' : page.route.slice(1)+'index.html', document({...page,body,schema,alternates}));
}
write('about/index.html', document({route:'/about/',title:'About & Credits | New Dawn LoL',description:'Editorial policy, privacy and project attribution for New Dawn LoL.',indexable:false,body:`<main id="main" class="shell legal"><span class="eyebrow">INDEPENDENT / SOURCE-LED</span><h1>About this guide</h1><p>New Dawn LoL is an independent fan information site. It is not Riot Games and does not provide game downloads or early access.</p><h2>Editorial policy</h2><p>Official announcements support confirmed claims. Reporting and rumors must be labeled separately. Source checks are dated, and a reveal is never treated as a launch. Corrections are made in the source data and the affected page date.</p><h2>Privacy</h2><p>This build sets no cookies, adds no analytics, and has no account, payment or email form. Hosting may process request logs. External links take you to services with their own privacy policies.</p><h2>Code & credits</h2><p>Adapted from the TimeLord-derived static site foundation. Original work: <a href="https://github.com/dburr/TimeLord">TimeLord by dburr</a>. Original work and adaptations are licensed under <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>. Changes include the New Dawn data model, templates, editorial layout, validation and static build. The upstream README and license notices are retained in the source repository.</p><p>Original geometric graphics and typography are project originals under the same license. League of Legends names and trademarks remain the property of Riot Games and are excluded from this license. Official video thumbnails and existing champion artwork are credited to Riot Games, linked to their source videos and excluded from the project license. New Dawn LoL was created under Riot Games' Legal Jibber Jabber policy using assets owned by Riot Games. Riot Games does not endorse or sponsor this project.</p><p>Asset provenance: <a href="/art-sources.json">art-sources.json</a>.</p></main>`}));
write('404.html', document({route:'/404.html',title:'Page not found | New Dawn LoL',description:'Return to the New Dawn guide.',indexable:false,body:'<main id="main" class="shell legal"><span class="eyebrow">404 / OFF THE MAP</span><h1>Nothing here. Yet.</h1><p>This page has not been published or does not exist.</p><a class="button" href="/">Back to the overview ↗</a></main>'}));
write('sitemap.xml', `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${site.indexing ? pages.map(p=>`\n<url><loc>${esc(origin+p.route)}</loc><lastmod>${dates[p.route]}</lastmod></url>`).join('') : ''}\n</urlset>\n`);
write('robots.txt', `User-agent: *\n${site.indexing ? 'Allow: /' : 'Disallow: /'}\n\nSitemap: ${origin}/sitemap.xml\n`);
write('llms.txt', [
  `# ${site.name}`,
  '',
  '> Independent, source-led English guide to League of Legends New Dawn (planned 2027 update). Not affiliated with or endorsed by Riot Games.',
  '',
  `Canonical origin: ${origin}`,
  `Sitemap: ${origin}/sitemap.xml`,
  '',
  '## Current Status',
  ...content.releaseStatus.map(item => `- ${item.label}: ${item.value}`),
  '',
  '## Announced Timeline',
  ...content.timeline.map(item => {
    const src = source(item.sourceId);
    return `- ${item.date} — ${item.label} (${item.status}): ${item.detail} [Source: ${src.title}](${src.url})`;
  }),
  '',
  '## Published Guides',
  ...(site.indexing
    ? pages.map(p => `- [${p.title}](${origin + p.route}): ${p.description} (Source checked: ${dates[p.route]})`)
    : ['- Indexing is disabled for this build.']),
  '',
  '## Editorial Policy & Attribution',
  `- [About & Credits](${origin}/about/): Editorial policy, privacy, CC BY-SA 4.0 license and Riot Games Legal Jibber Jabber attribution.`,
  `- [Artwork Provenance](${origin}/art-sources.json): Asset licenses and original source links.`,
  '',
  '## Cited Sources',
  ...content.sources.map(s => `- [${s.title}](${s.url}) (${s.type}${s.checked ? `, checked ${s.checked}` : ''}): ${s.note}`),
  ''
].join('\n'));
write('_redirects', pages.filter(p=>p.route!=='/').map(p=>`${p.route}index.html ${p.route} 301\n`).join('')+'/about/index.html /about/ 301\n/index.html / 301\n');
write('_headers', `/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: DENY\n  Permissions-Policy: camera=(), microphone=(), geolocation=()\n  Strict-Transport-Security: max-age=31536000; includeSubDomains\n  Content-Security-Policy: default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self'; img-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'\n${site.indexing ? '' : '  X-Robots-Tag: noindex, follow\n'}\n/site.css\n  Cache-Control: public, max-age=0, must-revalidate\n\n/assets/*\n  Cache-Control: public, max-age=86400\n\nhttps://:project.pages.dev/*\n  X-Robots-Tag: noindex\n\nhttps://:version.:project.pages.dev/*\n  X-Robots-Tag: noindex\n`);
const previous = output + '-previous';
const hadPrevious = fs.existsSync(destination);
if (hadPrevious) fs.renameSync(destination, previous);
try {
  fs.renameSync(output, destination);
} catch (error) {
  if (hadPrevious) fs.renameSync(previous, destination);
  throw error;
}
if (hadPrevious) fs.rmSync(previous, {recursive:true, force:true});
console.log(`Built ${pages.length} editorial pages, about and 404 → dist/ (${origin})`);
