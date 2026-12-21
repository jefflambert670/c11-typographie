"""Generate the home dashboard's public question signatures, without learner data."""
import json
import re


def attach_home(html, catalogs, docs):
    source = (docs / 'abreviations/index.html').read_text()
    def data(id):
        return json.loads(re.search(r'<script[^>]*id="' + id + r'"[^>]*>(.*?)</script>', source, re.S)[1])
    practice, series = data('rp-data'), data('series-data')
    signatures = {}
    def signature(id, definition, solution, why):
        signatures[id] = json.dumps([definition, solution, why], ensure_ascii=False, separators=(',', ':'))
    for key in ['base', 'advanced']:
        for n, q in enumerate(practice[key], 1):
            signature(f'rp-{key}-{n}', q, q[1][q[2]], q[3])
    for n, row in enumerate(practice['middle']['rows'], 1):
        signature(f'middle-{n}', row, practice['middle']['labels'][row[1]], row[2])
    for n, row in enumerate(practice['proof'], 1):
        solution = (f"{practice['bank'][row['key']]['label']}, position {row['pos'] + 1}, avec report en marge."
                    if row['key'] else 'Aucun changement.')
        signature(f'proof-{n}', row, solution, row['why'])
    for lot, (_, rows) in enumerate(series['series'], 1):
        for n, row in enumerate(rows, 1):
            fixed = re.sub(r'\{(\d+)\}', lambda m: row['parts'][int(m[1])]['choices'][0], row['text'])
            why = ' '.join(series['rules'][p['rule']][2] for p in row['parts'] if p['start'] != 0)
            signature(f'series-{lot}-{n}', row, fixed, why)
    order = ['correction-epreuves', 'espacements', 'coupures', 'italiques', 'nombres', 'abreviations', 'capitales', 'adressage']
    config = []
    for slug in order:
        catalog = catalogs[slug]
        config.append({'slug': slug, 'title': catalog['section'], 'questions': [
            {'id': q['id'], 'signature': signatures[q['id']] if slug == 'abreviations' else q['revision']}
            for q in catalog['questions'].values()]})
    payload = json.dumps(config, ensure_ascii=False).replace('<', '\\u003c')
    return html.replace('</body>', '<script id="home-progress-config" type="application/json">' + payload + '</script></body>', 1)
