"""Collect a new, dated sample of role descriptions from public employer job boards.

Run with --output path.csv. Optional --cache DIR reuses a local snapshot named
by board ID. Raw descriptions are used transiently and never written to the CSV.
The static portfolio build reads the reviewed CSV and never polls these boards.
"""
import argparse
import csv
import html
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen

BOARDS = {
    'affirm':'Affirm', 'airbnb':'Airbnb', 'anthropic':'Anthropic', 'asana':'Asana',
    'block':'Block', 'brex':'Brex', 'carta':'Carta', 'chime':'Chime',
    'cloudflare':'Cloudflare', 'datadog':'Datadog', 'discord':'Discord',
    'doordashusa':'DoorDash', 'duolingo':'Duolingo', 'flexport':'Flexport',
    'gitlab':'GitLab', 'gusto':'Gusto', 'instacart':'Instacart', 'klaviyo':'Klaviyo',
    'linear':'Linear', 'lyft':'Lyft', 'mongodb':'MongoDB', 'notion':'Notion',
    'okta':'Okta', 'openai':'OpenAI', 'oscar':'Oscar Health', 'perplexity':'Perplexity',
    'pinterest':'Pinterest', 'ramp':'Ramp', 'reddit':'Reddit', 'robinhood':'Robinhood',
    'samsara':'Samsara', 'sofi':'SoFi', 'stripe':'Stripe', 'toast':'Toast', 'twilio':'Twilio'
}
ASHBY = {'linear', 'notion', 'openai', 'perplexity', 'ramp'}
GROUPS = {
    'Analysts': r'(?:data|business|product|bi|insights|business intelligence) analyst',
    'Analytics engineering': r'analytics engineer',
    'Data science and evaluation': r'data scientist|decision scientist|answer quality',
    'Market intelligence': r'(?:market|competitive) intelligence'
}
SIGNALS = {
    'SQL': r'sql',
    'Python': r'python',
    'Reporting': r'dashboards?|reporting|data visualization|tableau|power bi|looker',
    'Experimentation': r'experiment(?:s|ation)?|a[/ -]b test(?:ing|s)?|causal inference',
    'Quality controls': r'data quality|data validation|data governance|data lineage|quality checks?|data integrity',
    'Evaluation methods': r'evals?|model evaluation|evaluating (?:ai|models|llms)|evaluation (?:and monitoring|frameworks?|pipelines?|harness(?:es)?|sets?)'
}


def clean(text):
    return ' '.join(html.unescape(re.sub('<[^>]+>', ' ', html.unescape(text))).split())


def classify(title):
    if re.search(r'\b(?:internships?|interns?)\b', title, re.I):
        return None
    for group, pattern in GROUPS.items():
        if re.search(r'\b(?:' + pattern + r')\b', title, re.I):
            return group


def collect(board, cache, date):
    ashby = board in ASHBY
    if cache:
        jobs = json.loads((cache / (board + '.json')).read_text())['jobs']
    else:
        endpoint = (f'https://api.ashbyhq.com/posting-api/job-board/{board}' if ashby else
                    f'https://boards-api.greenhouse.io/v1/boards/{board}/jobs?content=true')
        with urlopen(endpoint, timeout=35) as response:
            jobs = json.load(response)['jobs']
    rows = {}
    for job in jobs:
        title = clean(job['title'])
        group = classify(title)
        if not group or job.get('isListed') is False:
            continue
        body = clean(job.get('descriptionPlain' if ashby else 'content') or '')
        if not body:
            continue
        url = job['jobUrl' if ashby else 'absolute_url']
        # Block's job feed uses HTTP for its public careers pages.
        if url.startswith('http://block.xyz/'):
            url = 'https://' + url[len('http://'):]
        stamp = job['publishedAt' if ashby else 'updated_at']
        row = dict(snapshot=date, employer=BOARDS[board], group=group, title=title,
                   date_type='published' if ashby else 'updated', date=stamp[:10], url=url)
        for metric, pattern in SIGNALS.items():
            row[metric] = int(bool(re.search(r'\b(?:' + pattern + r')\b', body, re.I)))
        key = title.casefold()
        # A single observation per employer and title. Prefer the latest record.
        rank = (datetime.fromisoformat(stamp.replace('Z', '+00:00')), url)
        if key not in rows or rank > rows[key][0]:
            rows[key] = (rank, row)
    return [item[1] for item in rows.values()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--snapshot', default=datetime.now(timezone.utc).date().isoformat())
    args = parser.parse_args()
    rows = [row for board in BOARDS for row in collect(board, args.cache, args.snapshot)]
    rows.sort(key=lambda r: (r['employer'], r['title']))
    with args.output.open('x', newline='', encoding='utf-8') as out:
        writer = csv.DictWriter(out, fieldnames=rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows), 'roles at', len({r['employer'] for r in rows}), 'employers')
    for group in ['All'] + list(GROUPS):
        selected = [r for r in rows if group in ('All', r['group'])]
        print(group, len(selected), {s:sum(r[s] for r in selected) for s in SIGNALS})


if __name__ == '__main__':
    main()
