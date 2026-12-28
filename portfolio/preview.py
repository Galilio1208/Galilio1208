"""Render the portfolio link card from the same peak series as the homepage.

Optional dependency: playwright with Chromium. Run after changes to the catalog.
"""
import base64
import os
from playwright.sync_api import sync_playwright
from build import DOCS, LOGO, data, studies

series = data['2022']
x = lambda i: 6 + i * 474 / (len(series)-1)
y = lambda n: 196 - 175 * (n-24000)/30000
points = ' '.join(f'{x(i):.2f},{y(v):.2f}' for i,v in enumerate(series))
mx = max(series)
px, py = x(series.index(mx)), y(mx)
content = f'''<style>
@font-face{{font-family:Display;src:url(assets/newsreader.ttf);font-weight:200 800}}
@font-face{{font-family:Body;src:url(assets/ibmplexsans.ttf);font-weight:100 700}}
*{{box-sizing:border-box}}
body{{font:450 26px Body;color:#fbf8ed;background:#0a3235;margin:0;padding:0 66px}}
header,main,footer{{display:flex;align-items:center;justify-content:space-between}}
header{{height:118px;border-bottom:1px solid #426665}}header div{{display:flex;align-items:center;gap:14px}}
header svg{{width:50px;height:50px;background:#174749;border-radius:12px}}
main{{height:399px}}small{{color:#a9ebd1;font:600 19px monospace;text-transform:uppercase;letter-spacing:1.8px}}
h1{{font:450 100px/.98 Display;margin:0 0 16px;letter-spacing:-3px}}em{{color:#a9ebd1}}
p{{margin:0;color:#e1eee8;font-size:29px}}
section{{width:488px;padding-top:7px}}
section svg{{display:block;margin:11px 0 5px}}
section span{{font-size:20px;color:#d5eae2}}
footer{{border-top:1px solid #426665;height:106px;letter-spacing:.2px;font-size:24px}}footer b{{color:#ffb575}}
</style>
<header><div>{LOGO}Analytics portfolio</div><small>{len(studies)} interactive case studies</small></header>
<main><div><h1>Saurabh<br><em>Malik</em></h1><p>Data &amp; Business Analyst</p></div>
<section><small>California · Daily peak demand</small>
<svg width="488" height="202" viewBox="0 0 488 202">
<defs><linearGradient id="area" x2="0" y2="1"><stop stop-color="#6bdfbf" stop-opacity=".38"/><stop offset="1" stop-color="#6bdfbf" stop-opacity=".02"/></linearGradient></defs>
<path d="M6 196H480M6 130H480M6 64H480" stroke="#315557"/>
<polygon points="6,196 {points} 480,196" fill="url(#area)"/>
<polyline points="{points}" stroke="#87e6ca" stroke-width="3.2" fill="none" stroke-linejoin="round"/>
<circle cx="{px}" cy="{py}" r="7" fill="#ffb575"/>
<text x="{px-18}" y="{py+6}" text-anchor="end" fill="#ffb575" font-size="21" font-weight="600">{mx:,} MW</text>
</svg><span>July – September 2022　/　California ISO</span></section></main>
<footer><div>SQL　·　Python　·　Power BI　·　Tableau　·　Excel</div><b>github.com/Galilio1208</b></footer>'''

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'))
    page = browser.new_page(viewport={'width':1200,'height':630})
    for name in ['newsreader', 'ibmplexsans']:
        filename = f'assets/{name}.ttf'
        embedded = base64.b64encode((DOCS/filename).read_bytes()).decode()
        content = content.replace(filename, 'data:font/ttf;base64,'+embedded)
    page.set_content(content)
    page.evaluate('document.fonts.ready')
    assert page.evaluate('document.body.scrollHeight') == 630
    page.screenshot(path=DOCS/'preview.png')
    browser.close()
