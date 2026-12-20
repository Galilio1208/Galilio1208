"""Check published relative links, dashboard copies and the homepage scope example."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import json
import re

ROOT = Path(__file__).resolve().parent
SITE = ROOT / 'docs'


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
    for app in (ROOT / 'projects').glob('*/dashboard.html'):
        assert app.read_bytes() == (SITE / 'dashboards' / (app.parent.name + '.html')).read_bytes()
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
    print(f'Checked {len(index.links)} homepage targets, eight dashboard links and four order scopes.')


if __name__ == '__main__':
    check()
