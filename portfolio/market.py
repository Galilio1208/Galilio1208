"""Render the hiring note from the reviewed snapshot, without external requests."""
import csv
from html import escape
from pathlib import Path
from hiring import BOARDS, GROUPS, SIGNALS

SAMPLE = Path(__file__).resolve().parents[1] / 'docs/assets/hiring-sample.csv'


def read_sample():
    with SAMPLE.open(encoding='utf-8') as file:
        rows = list(csv.DictReader(file))
    assert len({(r['employer'], r['title'].casefold()) for r in rows}) == len(rows)
    assert all(r['group'] in GROUPS and r['employer'] in BOARDS.values() for r in rows)
    assert all(r['url'].startswith('https://') for r in rows)
    assert all(r[s] in ('0', '1') for r in rows for s in SIGNALS)
    return rows


def report(layout, git, arrow):
    rows = read_sample()
    count = len(rows)
    companies = len({r['employer'] for r in rows})
    def cite(id_, name):
        url, = [r['url'] for r in rows if id_ in r['url']]
        return f'<a href="{escape(url)}">{name}</a>'

    groups = [*GROUPS, 'All roles']
    options = ''.join(f'<option>{g}</option>' for g in groups)
    panels = []
    for i, group in enumerate(groups):
        subset = [r for r in rows if group == 'All roles' or r['group'] == group]
        totals = {s:sum(int(r[s]) for r in subset) for s in SIGNALS}
        n = len(subset)
        bars = ''.join(f'<div><span>{s}</span><span class="track"><i style="width:{100*x/n:.2f}%"></i></span><b>{x} / {n}</b></div>'
                       for s,x in sorted(totals.items(), key=lambda item:-item[1]))
        panels.append(f'<section class="signals" aria-label="{group}"{(" hidden" if i else "")}>{bars}</section>')
    listings = []
    for row in rows:
        labels = ', '.join(s for s in SIGNALS if row[s]=='1') or 'No matches'
        listings.append(f'''<li data-group="{row['group']}"{("" if row['group']==groups[0] else " hidden")}>
<b>{escape(row['employer'])}</b><span><a href="{escape(row['url'])}">{escape(row['title'])}</a><small>{labels}</small></span>
<small>{row['date_type'].capitalize()} {row['date']}</small></li>''')

    desc = f'I reviewed {count} roles at {companies} employers to see where analysts can take on more responsibility. Three questions led me to build and test my own decision tools.'
    body = f'''<article class="wrap market">
<section class="casehero">
<a class="back" href="../index.html#research">← Research projects</a>
<p class="eyebrow">Hiring research / 28 December 2026 / Saurabh Malik</p>
<h1>What do companies ask analysts to decide?</h1>
<p class="lede">{desc}</p></section>
<div class="survey">
<div><p class="eyebrow">Employer job boards</p><h2>Skills in the descriptions</h2>
<label for="family">Compare role groups</label><select id="family">{options}</select>
<p class="fine">Each bar counts roles mentioning a term at least once. A posting can appear in several bars. Groups differ in size.</p></div>
<div aria-live="polite">{''.join(panels)}</div></div>
<details class="sample"><summary>Inspect the <span id="role-total">{sum(r['group']=='Analysts' for r in rows)}</span> matching roles</summary>
<ul>{''.join(listings)}</ul></details>
<section class="twocol"><h2>Reporting still matters</h2><div><p>Reporting terms appeared in 13 of the 15 analyst descriptions. Nine mentioned SQL and seven mentioned quality controls. {cite('8404120','Stripe’s recruiting team')} wants clear metric definitions and reliable forecasts. {cite('8109620','Cloudflare')} names window functions and common table expressions.</p>
<p>Those skills meet in a simple question. When two reports show different profit margins, can I explain the gap down to the source rows?</p>
<a href="../cases/ecommerce.html">Trace the margin discrepancy {arrow}</a></div></section>
<section class="twocol"><h2>When is a result strong enough to launch?</h2><div>
<p>Five analyst descriptions mentioned experimentation. In the data science and evaluation group, 61 of 74 did. Counting those groups together would give a misleading picture of analyst work.</p>
<p>{cite('8995808002','Lyft')} asks for long-running holdouts and launch decisions. <a href="https://www.microsoft.com/en-us/research/group/experimentation-platform-exp/articles/diagnosing-sample-ratio-mismatch-in-a-b-testing/">Microsoft’s experimentation team</a> describes checking the traffic split before reading results.</p>
<p>I used those checks on archived headline tests. A positive lift can still leave an editor unsure whether extra review time pays for itself. Lowering the assumed cost from £1,000 to £500 changes the decision.</p>
<a href="../cases/experiments.html">Test the editing budget {arrow}</a></div></section>
<section class="twocol"><h2>What should an assistant refuse to answer?</h2><div>
<p>{cite('8963786002','GitLab')} describes monitoring AI-assisted analysis for accuracy and traceability. {cite('7755eb0a','Perplexity')} connects failure analysis to product changes. That is specialized work. None of the 15 analyst postings matched my narrow evaluation terms.</p>
<p>Following <a href="https://platform.openai.com/docs/guides/evaluation-best-practices">OpenAI’s guidance on evaluation design</a>, I defined failure cases and a release rule before scoring a separate question set. My offline prototype retrieves public articles. An incorrect handoff carries a larger modeled cost than an unnecessary review.</p>
<a href="../cases/support-ai.html">Inspect the missed handoff {arrow}</a></div></section>
<section class="twocol"><h2>Which market deserves another week of research?</h2><div>
<p>{cite('5506708008','Anthropic')} describes estimating demand by use case and checking customer adoption after launch. {cite('8175673','Stripe’s competitive intelligence role')} links research to commercial decisions.</p>
<p>I used the <a href="https://www.sec.gov/search-filings/edgar-application-programming-interfaces">SEC Company Facts API</a> to shortlist a company for buyer interviews. Cloudflare leads on eligible revenue growth, but Datadog wins on gross profit growth. The next step is to learn why customers switched.</p>
<a href="../cases/market-intelligence.html">Compare the three companies {arrow}</a></div></section>
<section class="twocol"><h2>How I counted</h2><div>
<p>I checked {len(BOARDS)} public Greenhouse and Ashby boards for selected technology and financial services companies. {companies} had matching roles. I matched title phrases across locations and seniority levels, excluded internships and kept the latest listed record per employer and normalized title. This can merge openings in different markets.</p>
<p>Counts reflect literal keywords in the full descriptions, including optional skills and boilerplate. For example, reporting includes dashboard and BI tool names. Evaluation includes model evaluation and evaluation frameworks. Synonyms can be missed.</p>
<p>The sample is weighted toward data science. Five of the 15 analyst titles came from Okta. It cannot establish how common a skill is across the job market or whether demand is increasing. Employer links may close. Greenhouse supplies update dates and Ashby supplies publication dates.</p>
<div class="actions"><a class="btn" download href="../assets/hiring-sample.csv">Download {count} roles ↓</a><a href="{git}Galilio1208/blob/main/portfolio/hiring.py">Review the Python rules {arrow}</a></div>
</div></section></article>'''
    layout('notes/market-research.html','Hiring research and analytics decisions | Saurabh Malik',desc,body,'Article')


def spotlight(arrow):
    cards = [
        ('experiments', 'Product experimentation', 'Is the lift worth the cost?', 'Use 14.9 million impressions from archived A/B tests to price extra editing time.'),
        ('support-ai', 'AI evaluation', 'When should a human reply?', 'Compare two search methods and inspect four failures that block a release.'),
        ('market-intelligence', 'Market intelligence', 'Which buyers should we interview?', 'Use SEC filings to see how a margin threshold changes the shortlist.')
    ]
    links = ''.join(f'<a class="note" href="cases/{slug}.html"><small>{label}</small><h3>{title} {arrow}</h3><p>{detail}</p></a>' for slug,label,title,detail in cards)
    return f'''<section class="band" id="research"><div class="sectiontitle">
<div><p class="eyebrow">02 / Market research</p><h2>Three decisions behind the job descriptions</h2></div>
<a href="notes/market-research.html">Read the study of 104 roles {arrow}</a></div>
<div class="notes">{links}</div></section>'''


def evidence(slug, repo, arrow):
    """Shortcuts to the transformations, verification logic and operating decision."""
    assets = {
        'experiments': [
            ('Pair the test variants', 'sql/pairs.sql', 'Use window functions to choose the two headlines before looking at clicks.'),
            ('Estimate the lift', 'analysis.py', 'Inspect the traffic checks, weekly clusters and break-even calculation.'),
            ('Read a pilot result', 'pilot.py', 'Check a future launch against click, qualified reading and complaint limits.')
        ],
        'support-ai': [
            ('Rank the articles', 'retrieval.py', 'Compare how BM25 and TF-IDF score the same public FAQ.'),
            ('Audit the errors', 'quality.sql', 'Separate unsupported replies, wrong articles and missed handoffs.'),
            ('Replay a case', 'service.py', 'Use the local FastAPI endpoint for H070 to inspect a request to change card terms.')
        ],
        'market-intelligence': [
            ('Verify the filings', 'sources.py', 'Check reporting dates, units and filing identifiers for each company.'),
            ('Rebuild the quarter', 'sql/benchmark.sql', 'Read the DuckDB calculation that turns cumulative figures into quarterly flows.'),
            ('Plan the interviews', 'INTERVIEWS.md', 'Review who to recruit, what to ask and how to decide whether to continue.')
        ]
    }
    if slug not in assets:
        return ''
    cards = ''.join(f'<a class="note" href="{repo}/blob/main/{path}"><small>{path}</small><h3>{label} {arrow}</h3><p>{text}</p></a>'
                    for label,path,text in assets[slug])
    return f'''<section class="band proof"><div class="sectiontitle"><h2>Inside the project</h2>
<a href="../notes/market-research.html">Why I chose this question {arrow}</a></div><div class="notes">{cards}</div></section>'''
