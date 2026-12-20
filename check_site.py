"""Check published relative links, dashboard copies and the homepage scope example."""
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import json
import re

ROOT = Path(__file__).resolve().parent
SITE = ROOT / 'docs'
OWNER = 'https://github.com/Galilio1208/'


class Index(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = set()
        self.ids = set()

    def handle_starttag(self, tag, pairs):
        attrs = dict(pairs)
        if 'id' in attrs:
            assert attrs['id'] not in self.ids, attrs['id']
            self.ids.add(attrs['id'])
        if tag in ('a', 'img'):
            self.links.add(attrs.get('href', attrs.get('src')))


def check_selection(profile, html):
    """Keep the two public lists in sync, including their reading order."""
    def repositories(block):
        # A project title and its chart can both link to the same root.
        links = re.findall(re.escape(OWNER) + r'([\w.-]+)(?=[")])', block)
        return list(dict.fromkeys(links))

    selected = profile.split('## Selected work\n', 1)[1].split('\n## ', 1)[0]
    more = profile.split('## More case studies\n', 1)[1]
    cards = re.findall(r'<article>(.*?)</article>', html, flags=re.S)
    rows = html.split('id="list">', 1)[1].split('id="empty"', 1)[0]
    projects = repositories(selected)
    other = repositories(more)
    assert len(cards) == len(projects) == 6
    assert [repositories(card) for card in cards] == [[name] for name in projects]
    assert len(other) == rows.count('class="row"') == 8
    assert repositories(rows) == other
    assert len(set(projects + other)) == 14
    charts = re.findall(r'\]\((assets/[^)]+\.svg)\)', selected)
    assert len(charts) == len(set(charts)) == 6
    assert all((ROOT / path).is_file() for path in charts)


def check():
    index = Index()
    html = (SITE / 'index.html').read_text(encoding='utf-8')
    index.feed(html)
    for url in index.links:
        link = urlsplit(url)
        if link.scheme == 'mailto':
            assert url == 'mailto:saurabhmalik1208@gmail.com', url
        elif link.scheme:
            assert link.scheme == 'https', url
        elif link.path:
            assert (SITE / link.path).is_file(), url
        else:
            assert link.fragment in index.ids, url

    dashboards = list((SITE / 'dashboards').glob('*.html'))
    assert len(dashboards) == 8
    for path in dashboards:
        assert path.relative_to(SITE).as_posix() in index.links, path.name
        assert '<script' in path.read_text(encoding='utf-8')
    # The study repositories run their own tests. Pages serves the four
    # standalone HTML files from the exact revisions recorded in sources.json.
    directory = ROOT / 'projects'
    sources = json.loads((directory / 'sources.json').read_text(encoding='utf-8'))
    profile = (ROOT / 'README.md').read_text(encoding='utf-8')
    check_selection(profile, html)
    catalog = (directory / 'README.md').read_text(encoding='utf-8')
    assert len({row['repository'] for row in sources.values()}) == 6
    assert sum('sha256' in row for row in sources.values()) == 4
    for slug, row in sources.items():
        repo = 'https://github.com/Galilio1208/' + row['repository']
        assert repo in index.links, repo
        bookmark = (directory / slug / 'README.md').read_text(encoding='utf-8')
        for doc in (profile, catalog, bookmark):
            assert f']({repo})' in doc, repo
        stale = f'Galilio1208/tree/main/projects/{slug}'
        assert stale not in profile and stale not in html, stale
        if 'sha256' in row:
            assert re.fullmatch('[0-9a-f]{40}', row['dashboard_commit'])
            data = (SITE / 'dashboards' / f'{slug}.html').read_bytes()
            assert sha256(data).hexdigest() == row['sha256'], slug
    for readme in ROOT.rglob('README.md'):
        if '.venv' in readme.parts:
            continue
        for path in re.findall(r'https://galilio1208.github.io/Galilio1208/([^)#]*)', readme.read_text(encoding='utf-8')):
            if path:
                assert (SITE / path).is_file(), path

    for pdf in ['saurabh-malik.pdf', 'saurabh-malik-resume.pdf']:
        assert pdf in index.links and (SITE / pdf).read_bytes().startswith(b'%PDF-')
    for target in ['mailto:saurabhmalik1208@gmail.com', 'saurabh-malik-resume.pdf']:
        assert target in index.links and target in (ROOT / 'README.md').read_text(encoding='utf-8')
    assert (SITE / 'preview.png').read_bytes().startswith(b'\x89PNG')
    rows = json.loads(re.search(r'const measures=(.+?);', html).group(1))
    assert len(rows) == 4
    assert [round(row[3]) for row in rows] == [360387, 209939, 153831, 90254]
    assert all(0 <= row[4] <= row[5] for row in rows)
    print(f'Checked six featured and eight additional projects, {len(index.links)} homepage '
          'targets, eight dashboard links and four order scopes.')


if __name__ == '__main__':
    check()
