"""Compile the static, search-friendly portfolio. Run from any directory with Python 3.10+."""
import json
from pathlib import Path
from html import escape
from urllib.parse import urlsplit
from catalog import BASE, GIT, EMAIL, LINKEDIN, studies, checks
from articles import notes
from market import evidence, report, spotlight
HERE=Path(__file__).resolve().parent
DOCS=HERE.parent/'docs'
data=json.loads((HERE/'peaks.json').read_text())
settings=json.loads((HERE/'settings.json').read_text())
A='<svg aria-hidden="true" viewBox="0 0 16 16" class="arr"><path d="M3 13 13 3M3 3h10v10"/></svg>'
NEXT='<svg aria-hidden="true" viewBox="0 0 16 16" class="arr"><path d="M1 8h14M9 2l6 6-6 6"/></svg>'
LOGO='<svg aria-hidden="true" width="35" height="35" viewBox="0 0 36 36"><rect width="36" height="36" rx="10" fill="#0d3938"/><path d="M8 26V17h5v9zm8 0V12h5v14zm8 0V7h5v19z" fill="#96e0bd"/><path d="M8 14V9h5v5z" fill="#ffb275"/></svg>'
urls=[]
def layout(path,title,desc,body,kind='ProfilePage'):
    pref='../' if '/' in path else ''
    home=pref+'index.html' if pref else ''
    url=BASE+('' if path=='index.html' else path)
    urls.append(url)
    person={'@type':'Person','name':'Saurabh Malik','jobTitle':'Data & Business Analyst','url':BASE,'sameAs':[GIT[:-1],LINKEDIN]}
    schema={'@context':'https://schema.org','@type':kind,'name':title,'description':desc,'url':url,
            'mainEntity' if kind=='ProfilePage' else 'author':person}
    analytics=''
    if settings.get('goatcounter'):
        import re
        account=settings['goatcounter']
        assert re.fullmatch('[a-z0-9-]{2,40}',account)
        analytics=f'<script defer src="https://gc.zgo.at/count.js" data-goatcounter="https://{account}.goatcounter.com/count"></script>'
    title=escape(title);desc=escape(desc)
    html=f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><meta name="theme-color" content="#faf9f4">
<link rel="canonical" href="{url}"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}"><meta property="og:type" content="{'website' if not pref else 'article'}">
<meta property="og:image" content="{BASE}preview.png"><meta property="og:image:alt" content="Saurabh Malik · Data and business analyst">
<meta name="twitter:card" content="summary_large_image"><meta name="author" content="Saurabh Malik">
<link rel="icon" href="{pref}assets/mark.svg"><link rel="stylesheet" href="{pref}assets/site.css">
<script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script>
<script src="{pref}assets/site.js" defer></script>{analytics}</head>
<body id="top"><a class="skip" href="#main">Skip to content</a>
<header class="wrap"><nav aria-label="Main">
<a class="brand" href="{home or '#top'}">{LOGO}Saurabh Malik</a>
<div class="navlinks"><a href="{home}#work">Featured</a><a href="{home}#library">All projects</a><a href="{home}#writing">Writing</a><a href="{home}#about">About</a></div>
<a class="resume" href="{pref}saurabh-malik-resume.pdf">Résumé {A}</a>
</nav></header>
<main id="main">{body}</main>
<footer><div class="wrap"><div><a class="brand" href="{home or '#top'}">{LOGO}Saurabh Malik</a><p>Data &amp; Business Analyst</p></div>
<div><a href="mailto:{EMAIL}">Email {A}</a><a href="{LINKEDIN}">LinkedIn {A}</a><a href="{GIT[:-1]}">GitHub {A}</a></div><a href="#top">Back to top ↑</a></div></footer>
</body></html>'''
    (DOCS/path).write_text(html+'\n')

def story(c):
    slug=c['slug'];repo=GIT+c['repo']
    extra=''
    if slug=='ecommerce':
        extra='''<section class="scopebox"><h2>Which margin should finance use?</h2>
<label for="scope">Order scope</label> <select id="scope"><option>All rows</option><option>Complete or closed rows</option><option>Complete rows</option><option>Fully completed orders</option></select>
<div id="comparison" aria-live="polite"></div></section>'''
    if slug in settings['embeds']:
        url=settings['embeds'][slug]
        u=urlsplit(url)
        assert u.scheme=='https' and u.hostname in {'public.tableau.com','app.powerbi.com'} and not u.username
        extra+=f'<a class="btn" href="{escape(url)}">Native report {A}</a><iframe loading="lazy" src="{escape(url)}" title="Published report" allowfullscreen></iframe>'
    n=studies[c['number']%len(studies)]
    flow=''.join(f'<li><small>0{i}</small>{escape(item)}</li>' for i,item in enumerate(c['steps'],1))
    body=f'''<div class="wrap">
<section class="casehero"><a class="back" href="../index.html#library">← All projects</a>
<p class="eyebrow">{c['industry']} / {c['focus']}</p>
<h1>{c['question']}</h1><p class="lede">{c['headline']}</p><p class="tools">{'　/　'.join(c['tools'])}</p>
<div class="actions"><a class="btn" href="#dashboard">Explore dashboard ↓</a><a href="#film">Watch in 2 min ▷</a><a href="{repo}">Repository {A}</a></div></section>
<section class="twocol"><h2>Decision brief</h2><div><p>{c['decision']}</p><p>{c['source']}</p></div></section>
{extra}
<section id="dashboard"><div class="sectiontitle"><h2>Interactive analysis</h2><a href="../dashboards/{slug}.html">Open full screen {A}</a></div>
<iframe src="../dashboards/{slug}.html" loading="lazy" title="{c['title']} dashboard" allowfullscreen></iframe></section>
<section class="workflow"><h2>From source to decision</h2><ol>{flow}</ol>
<div class="twocol"><h3>Data analysis</h3><div><p>{c['approach']}</p><p>{c['detail']}</p><a href="{repo}/blob/main/{c['evidence']}">Inspect results {A}</a></div></div>
<div class="twocol"><h3>Business analysis</h3><div><p>{checks[slug]}</p><p>{c['caveat']}</p><div class="actions"><a href="{repo}/blob/main/IMPLEMENTATION.md">Requirements &amp; acceptance tests {A}</a><a href="{repo}/actions/workflows/analysis.yml">Automated checks {A}</a></div></div></div></section>
{evidence(slug,repo,A)}<section id="film"><div class="sectiontitle"><h2>Case walkthrough</h2><span>2 minutes · On-screen text · No audio</span></div>
<video controls preload="none" playsinline poster="../films/{slug}.jpg" width="1600" height="900" src="../films/{slug}.mp4"></video>
<details><summary>Read the walkthrough</summary>{''.join('<p>'+escape(t)+'</p>' for t in transcript(c))}</details></section>
<a class="next" href="{n['slug']}.html"><span>Next study</span><b>{n['title']} {NEXT}</b></a></div>'''
    layout('cases/'+slug+'.html',c['title']+' | Saurabh Malik',c['headline'],body,'Article')

def transcript(c):
    trials=json.loads((HERE/'scenarios.json').read_text())[c['slug']]
    return [c['question']+' '+c['headline'],c['source'],c['approach'],*trials,c['detail'],c['decision'],c['caveat']]

def feature(c):
    nm=c['slug']
    return f'''<article class="feature">
<a href="cases/{nm}.html" class="plot" aria-label="{c['title']}"><img width="540" height="220" alt="" src="assets/{nm}.svg"></a>
<div class="copy"><div class="meta"><span>0{c['number']} / {c['industry']}</span><span>{' · '.join(c['tools'][:2])}</span></div>
<h3><a href="cases/{nm}.html">{c['title']}</a></h3><p>{c['headline']}</p>
<div class="actions"><a href="cases/{nm}.html">Case study {NEXT}</a><a href="{GIT+c['repo']}">GitHub {A}</a></div></div></article>'''

def row(c):
    slug=c['slug']
    return f'''<div class="row" data-focus="{c['focus']}" data-sector="{c['industry']}" data-tools="{','.join(c['tools'])}">
<div><small>{c['industry']} / {c['focus']}</small><h3><a href="cases/{slug}.html">{c['title']}</a></h3></div>
<p>{' · '.join(c['tools'])}</p><div class="actions"><a href="dashboards/{slug}.html" aria-label="Dashboard for {c['title']}">Dashboard {A}</a><a href="{GIT+c['repo']}" aria-label="GitHub for {c['title']}">GitHub {A}</a></div></div>'''

def select(name,default,values):
    return f'<label>{name}<select id="{name.lower()}"><option value="">{default}</option>'+''.join(f'<option>{v}</option>' for v in sorted(set(values)))+'</select></label>'

def home():
    writing=''.join(f'<a class="note" href="notes/{n[0]}.html"><small>{n[1]}</small><h3>{n[2]} {NEXT}</h3><p>{n[3]}</p></a>' for n in notes)
    body=f'''<div class="wrap">
<section class="hero">
<div><p class="eyebrow">Analytics portfolio</p><h1>Data &amp; business<br><em>analyst.</em></h1>
<p class="lede">I’m Saurabh Malik. I use SQL, Python and Power BI to help teams plan capacity, understand revenue and catch reporting errors.</p>
<div class="actions"><a class="btn" href="#work">Explore my work ↓</a><a href="saurabh-malik.pdf">Portfolio brief {A}</a></div>
<a class="research-link" href="#research">Hiring research and three new studies {NEXT}</a></div>
<div class="hero-chart">
<div class="pair"><span class="chip"><i></i> Interactive study</span><a href="cases/energy.html">Energy case {A}</a></div>
<h2>California’s summer peaks</h2>
<div class="pair peak"><div aria-live="polite" id="peak"><strong>51,104</strong> MW <small>SEP 6, 2022</small></div>
<div class="years" role="group" aria-label="Compare summers">{''.join(f'<button aria-pressed="{str(k=="2022").lower()}">{k}</button>' for k in data)}</div></div>
<div id="curve" role="img" aria-label="Daily maximum California ISO power demand, July to September"></div>
<div class="pair chartfoot"><span>Daily peak demand · MW</span><a href="{GIT}Energy-Demand-Optimization-Analytics/blob/main/outputs/daily_decisions.csv">EIA data {A}</a></div></div></section>
<script type="application/json" id="values">{json.dumps(data)}</script>
<section class="band" id="work"><div class="sectiontitle"><div><p class="eyebrow">01 / Featured projects</p><h2>Selected work</h2></div>
<a href="#library">All {len(studies)} projects {NEXT}</a></div><div class="featured">{''.join(map(feature,studies[:6]))}</div></section>
{spotlight(NEXT)}</div>
<section class="gallery" id="library"><div class="wrap">
<div id="dashboards" class="sectiontitle"><div><p class="eyebrow">03 / Project library</p><h2>Explore all projects</h2></div><span id="count" aria-live="polite">{len(studies)} projects</span></div>
<div class="paths" role="group" aria-label="Filter by primary discipline"><button aria-pressed="true">All projects</button><button aria-pressed="false">Data analysis</button><button aria-pressed="false">Business analysis</button></div>
<div class="filters"><label>Search<input id="search" type="search" placeholder="Search titles, topics or tools"></label>
{select('Industry','All industries',[c['industry'] for c in studies])}
{select('Tool','All tools',[t for c in studies for t in c['tools']])}<button id="clear">Reset filters</button></div>
<div id="list">{''.join(map(row,studies))}</div><p id="empty" hidden>No matches. Try a different industry or reset the filters.</p></div></section>
<div class="wrap"><section class="band" id="writing"><p class="eyebrow">04 / Writing</p><h2>Field notes</h2><div class="notes">{writing}</div><a class="research-link" href="notes/market-research.html">Hiring research · What do companies ask analysts to decide? {NEXT}</a></section>
<section class="twocol" id="about"><div><p class="eyebrow">05 / About me</p><h2>Experience <br>&amp; contact</h2>
<a class="contact" href="mailto:{EMAIL}">{EMAIL}</a><div class="actions"><a class="btn" href="saurabh-malik-resume.pdf">View résumé {A}</a><a href="{LINKEDIN}">LinkedIn {A}</a></div></div>
<div><p>I have 3+ years of experience in business intelligence, data quality and reporting automation.</p>
<p>At <strong>Emonics</strong>, I track candidates from submission to interview, offer and start. I use SQL and Power Query to count each person once per opening so repeat submissions don’t inflate the hiring pipeline.</p>
<p>At <strong>Infosys</strong>, I reviewed execution plans and tuned indexes to cut query time from 12 seconds to 4. Automating scheduled reports reduced manual engineering effort by about 40%.</p>
<p>I also research education funders for <strong>Top Parent</strong>, checking prior outreach and identifying potential introductions.</p>
<p class="fine">These studies are independent of my employers. The credit, subscription, parcel, service and invoice studies use simulated records. The support evaluation uses synthetic questions. Each case describes its evidence and limitations.</p></div></section></div>'''
    layout('index.html','Saurabh Malik | Data & Business Analyst',f'Explore {len(studies)} analytics projects with interactive dashboards, two-minute walkthroughs, business requirements and reproducible analysis in SQL, Python, Excel, Power BI and Tableau.',body)

def build():
    home()
    report(layout,GIT,NEXT)
    for c in studies:story(c)
    for slug,category,title,desc,source,content in notes:
        blocks=''.join(f'<h2>{h}</h2><p>{p}</p>' for h,p in content)
        body=f'''<article class="reading"><a class="back" href="../index.html#writing">← Field notes</a>
        <p class="eyebrow">{category} / Saurabh Malik</p><h1>{title}</h1><p class="lede">{desc}</p>{blocks}
        <a class="btn" href="../cases/{source}.html">Explore the case {NEXT}</a></article>'''
        layout(f'notes/{slug}.html',title+' | Saurabh Malik',desc,body,'Article')
    (DOCS/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('  <url><loc>'+url+'</loc></url>\n' for url in urls)+'</urlset>\n')
    (DOCS/'assets/mark.svg').write_text(LOGO.replace('aria-hidden="true"','xmlns="http://www.w3.org/2000/svg"')+'\n')
if __name__=='__main__':build()
