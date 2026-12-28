"""Run without external dependencies, including in GitHub Actions."""
import csv
import hashlib
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
SITE = ROOT / 'docs'
OWNER = 'https://github.com/Galilio1208/'
PAGES = 'https://galilio1208.github.io/Galilio1208/'


class Targets(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.links, self.anchors = [], set()
        self.feed(path.read_text(encoding='utf-8'))
        self.close()

    def handle_starttag(self, tag, pairs):
        attrs = dict(pairs)
        if 'id' in attrs:
            assert attrs['id'] not in self.anchors, attrs['id']
            self.anchors.add(attrs['id'])
        for key in ['href', 'src', 'poster']:
            if key in attrs:
                self.links.append(attrs[key])


def repositories(block):
    roots = re.findall(re.escape(OWNER) + r'([\w.-]+)(?=[")])', block)
    return list(dict.fromkeys(roots))


def check():
    sources = json.loads((ROOT / 'projects/sources.json').read_text())
    repos = [item['repository'] for item in sources.values()]
    assert len(sources) == len(set(repos)) == 17
    site = {p: Targets(p) for p in SITE.rglob('*.html') if 'dashboards' not in p.parts}
    home = SITE / 'index.html'
    for path, page in site.items():
        for url in page.links:
            link = urlsplit(url)
            if link.scheme:
                assert link.scheme == 'https' or url == 'mailto:saurabhmalik1208@gmail.com', url
                continue
            dest = (path.parent / unquote(link.path)).resolve() if link.path else path
            assert dest.is_relative_to(SITE) and dest.is_file(), (path, url)
            if link.fragment:
                assert link.fragment in site[dest].anchors, (path, url)
    pages = ET.parse(SITE / 'sitemap.xml').findall('.//{*}loc')
    assert {el.text for el in pages} == {
        PAGES + ('' if p == home else p.relative_to(SITE).as_posix()) for p in site
    }
    assert len(site) == 22
    profile = (ROOT / 'README.md').read_text()
    featured = profile.split('## Selected work\n', 1)[1].split('\n## ', 1)[0]
    cards = re.findall(r'<article class="feature">(.*?)</article>', home.read_text(), re.S)
    assert repositories(featured) == repos[:6]
    assert [repositories(card) for card in cards] == [[n] for n in repos[:6]]
    assert repositories(profile) == repos[:6] + repos[-3:] + repos[6:-3]
    assert repositories(home.read_text()) == repos
    for md in ROOT.rglob('README.md'):
        if '.venv' in md.parts:
            continue
        for href in re.findall(r'\]\(([^)]+)\)', md.read_text()):
            if href.startswith(PAGES):
                href = href[len(PAGES):]
                origin = SITE
            elif urlsplit(href).scheme:
                continue
            else:
                origin = md.parent
            target = origin / unquote(urlsplit(href).path)
            assert target.exists(), (md, href)
    research = SITE / 'notes/market-research.html'
    with (SITE / 'assets/hiring-sample.csv').open(encoding='utf-8') as sample:
        roles = list(csv.DictReader(sample))
    assert len(roles) == len({r['url'] for r in roles}) == 104
    assert len({r['employer'] for r in roles}) == 29
    assert {r['snapshot'] for r in roles} == {'2026-12-28'}
    assert all(r['url'] in site[research].links for r in roles)
    assert 'notes/market-research.html' in site[home].links
    analysts = [r for r in roles if r['group'] == 'Analysts']
    scientists = [r for r in roles if r['group'] == 'Data science and evaluation']
    assert len(analysts) == 15 and len(scientists) == 74
    assert [sum(int(r[key]) for r in analysts) for key in
            ['SQL', 'Reporting', 'Quality controls', 'Experimentation', 'Evaluation methods']] == [9, 13, 7, 5, 0]
    assert sum(int(r['Experimentation']) for r in scientists) == 61
    for slug, row in sources.items():
        file = f'dashboards/{slug}.html'
        case = f'cases/{slug}.html'
        repo = OWNER + row['repository']
        assert repo in site[home].links
        assert case in site[home].links and file in site[home].links
        assert f']({PAGES}{case})' in profile
        assert f']({repo})' in profile
        assert re.fullmatch('[0-9a-f]{40}', row['dashboard_commit'])
        data = (SITE / file).read_bytes()
        assert b'<script' in data and hashlib.sha256(data).hexdigest() == row['sha256'], slug
        links = site[SITE / case].links
        assert repo + '/blob/main/IMPLEMENTATION.md' in links and '../' + file in links
        assert '../films/' + slug + '.mp4' in links and 'film' in site[SITE / case].anchors
        assert (SITE / 'films' / (slug+'.mp4')).read_bytes()[4:8] == b'ftyp'
    for name in ['saurabh-malik.pdf', 'saurabh-malik-resume.pdf']:
        assert name in site[home].links and (SITE / name).read_bytes().startswith(b'%PDF-')
    for chart in (ROOT / 'assets').glob('*.svg'):
        ET.parse(chart)
    assert (SITE / 'preview.png').read_bytes().startswith(b'\x89PNG')
    peaks = json.loads((ROOT / 'portfolio/peaks.json').read_text())
    assert [max(seq) for seq in peaks.values()] == [51104, 44007, 47571, 43860]
    assert all(len(seq) == 92 for seq in peaks.values())
    print('Verified 17 studies, 6 features, 17 dashboards and films, 4 articles, profiles, PDFs and all internal links.')


if __name__ == '__main__':
    check()
