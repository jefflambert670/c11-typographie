"""Build the common, no-hint practice layout for the C11 reference pages."""
from html import escape
import json
from pathlib import Path
import re
from practice.lessons import LESSONS
from practice.number_series import RULES as NUMBER_RULES, SERIES as NUMBER_SERIES
from practice.abbreviation_series import RULES as ABBR_RULES, SERIES as ABBR_SERIES
from practice.capital_series import RULES as CAP_RULES, SERIES as CAP_SERIES

SERIES_BY_SECTION = {
    "capitales": (CAP_RULES, CAP_SERIES, "Touche un mot ou un groupe de mots pour revoir ses capitales. Laisse les formes justes telles quelles."),
    "nombres": (NUMBER_RULES, NUMBER_SERIES, "Touche un nombre pour modifier sa graphie. Laisse les nombres justes tels quels."),
    "abreviations": (ABBR_RULES, ABBR_SERIES, "Touche une forme pour la modifier. Laisse les abréviations, sigles et symboles justes tels quels."),
}

MARKS = {'space': 'Ajouter une espace sécable', 'nbsp': 'Ajouter une espace insécable',
         'fine': 'Ajouter une espace fine', 'join': 'Joindre', 'cap': 'Mettre en capitale',
         'lower': 'Mettre en minuscule', 'next': 'Sur la ligne suivante',
         'prev': 'Sur la ligne précédente', 'add_comma': 'Ajouter une virgule'}
WORD_MARKS = {'cap', 'lower', 'next', 'prev'}
PRACTICE_CSS = 'c11-pratique.css'
PRACTICE_JS = 'c11-pratique.js'

def resolve_marks(lesson):
    result = []
    for line, key, target, why in lesson['proof']:
        if key is None:
            position = None
        elif '|' in target:
            left, right = target.split('|')
            assert line.count(left + right) == 1, (line, target)
            position = line.index(left + right) + len(left)
        else:
            assert key in WORD_MARKS and line.count(target) == 1, (line, target)
            position = line.index(target)
        result.append(dict(text=line, key=key, pos=position, why=why))
    return result

def render_reference(slug, source):
    if slug not in LESSONS:
        return source
    src = LESSONS[slug]
    signs = json.loads(re.search(r'const signs=(\{.*?\});', source, re.S)[1])
    practice_start = min(source.index(f'<section id="{key}"') for key in ('signes', 'pratique'))
    detail_start = source.index('<section aria-labelledby="detail">')
    before = source[:detail_start]
    after = source[source.index('</main>', practice_start):]
    after = re.sub(r'<script>.*?</script>', '', after, flags=re.S)
    details = source[detail_start:practice_start].rstrip()
    assert details.endswith('</section>')
    details = re.sub(r'^<section aria-labelledby="detail">\s*<h2 id="detail">.*?</h2>', '', details, count=1, flags=re.S).removesuffix('</section>')
    rule_pat = r'<section\b[^>]*\bid="(regle-\d+|report)"[^>]*>\s*<h3[^>]*>(.*?)</h3>(.*?)</section>'
    def reveal(m):
        ident, title, inner = m.groups()
        extra = src['detail'].get(ident, [])
        assert extra, (slug, ident)
        body = ''.join(f'<p>{escape(value, quote=False)}</p>' for value in extra)
        new = f'<aside class="rp-example"><h4>Pour l’appliquer</h4>{body}</aside>'
        hit = re.search(r'<p class="num-sources">', inner)
        if hit:
            inner = inner[:hit.start()] + new + inner[hit.start():]
        else:
            inner += new
        inner = re.sub(r'<a href="(#memo(?:-r\d+|-report))">',r'<a href="\1" data-rp-back>',inner)
        return f'<details id="{ident}" class="rp-rule" name="rp-rules"><summary>{title}</summary><div class="rp-rule-body">{inner}</div></details>'
    details, count = re.subn(rule_pat, reveal, details, flags=re.S)
    assert count == len(src['detail']), (slug, count)
    details = f'<details class="rp-details" id="detail"><summary>En savoir plus sur les règles</summary><div class="rp-rules"><p>Ouvre une règle pour voir des exemples et des cas à surveiller.</p>{details}</div></details>'
    before, n = re.subn(r'<p class="num-top"><a href="#(?:signes|pratique)">.*?</p>', '<p class="num-top"><a class="rp-jump" href="#exercices">Aller aux exercices ↓</a></p>', before, count=1, flags=re.S)
    assert n, slug
    before = before.replace('</head>', f'<link rel="stylesheet" href="../assets/{PRACTICE_CSS}"></head>', 1)
    proof = resolve_marks(src)
    bank = {key: {'label': MARKS[key], 'word': key in WORD_MARKS, **{k: signs[key][k] for k in ['texte','marge']}}
            for key in dict.fromkeys(line['key'] for line in proof if line['key'])}
    config = json.dumps({**{k: v for k,v in src.items() if k not in {'detail','proof','proof_intro'}},
                         'proof':proof,'bank':bank}, ensure_ascii=False).replace('<','\\u003c')
    # The scoped typography pass in build.py also normalizes the examples and feedback in this JSON.
    title2 = escape(src['middle_title'])
    additional = escape(src.get('proof_intro',''))
    series_link = ''
    series = ''
    if slug in SERIES_BY_SECTION:
        rules, rows, instruction = SERIES_BY_SECTION[slug]
        series_link = '<a href="#series">Séries de 10 phrases</a>'
        series_data = json.dumps({'rules': rules, 'series': rows}, ensure_ascii=False).replace('<', '\\u003c')
        script_version = '?v=3' if slug == 'capitales' else ''
        before = before.replace('</head>', f'<link rel="stylesheet" href="../assets/c11-series.css{script_version}"></head>', 1)
        orientation = '<p>Séries 1 à 4 : les cas courants. Séries 5 à 8 : des cas plus variés, puis un mélange de règles.</p>' if slug == 'capitales' else ''
        series = f'''<section class="rp-section" id="series" aria-labelledby="series-title">
<h3 id="series-title">Séries de 10 phrases</h3>
<p>Relis dix phrases à la fois. Certaines sont déjà justes.</p>{orientation}
<ol class="c11-instructions"><li>Choisis une série.</li><li>{instruction}</li><li>Vérifie la série. Le corrigé et les références apparaissent sous chaque phrase.</li></ol>
<div class="rp-btns cs-lots" role="group" aria-label="Choisir une série"></div>
<p class="cs-status" role="status" tabindex="-1"></p><div class="cs-host"></div>
<noscript>Active JavaScript pour faire les séries.</noscript></section>
<script type="application/json" id="series-data">{series_data}</script><script defer src="../assets/c11-series.js{script_version}"></script>'''
    practice = f'''
<div class="rp-workshop" aria-labelledby="exercices">
<header class="rp-workshop-head">
<p class="rp-kicker">Pratique · C11</p>
<h2 id="exercices">Exercices</h2>
<p>Commence par les cas simples, puis essaie l’épreuve sans indices.</p>
<nav aria-label="Accès rapide aux exercices"><a href="#pratique">L’essentiel</a><a href="#signes">Épreuve sans indices</a><a href="#aller-plus-loin">Pour aller plus loin</a>{series_link}</nav>
</header>
<section class="rp-section" id="pratique" aria-labelledby="rp-essential"><h3 id="rp-essential">L’essentiel</h3>
<div class="rp-card"><h4>1. Choisis la bonne réponse</h4><ol class="c11-instructions"><li>Choisis une réponse.</li><li>Lis l’explication.</li><li>Touche « Exemple suivant ».</li></ol><div id="rp-base"></div></div>
<div class="rp-card"><h4>2. {title2}</h4><div id="rp-middle"></div></div></section>
<section class="rp-section" id="signes" aria-labelledby="rp-proof-title"><h3 id="rp-proof-title">Épreuve sans indices</h3>
<p>Certaines lignes sont déjà correctes.</p>
{f'<p>{additional}</p>' if additional else ''}
<ol class="c11-instructions"><li>Lis l’épreuve et repère ce qui doit être corrigé.</li><li>Choisis un signe de correction.</li><li>Touche l’endroit à corriger dans le texte.</li><li>Reporte le même signe dans la marge de cette ligne.</li><li>Quand tu as terminé, touche « Vérifier mes annotations ».</li></ol>
<details class="c11-instruction-help"><summary>Au clavier</summary><ul class="c11-instructions"><li>Tab pour atteindre une ligne ou sa marge.</li><li>← et → pour te déplacer dans la ligne.</li><li>Entrée pour poser le signe.</li></ul></details>
<div id="rp-proof"></div><p class="num-sources"><a href="../correction-epreuves/">Revoir la méthode et les signes DIV</a></p></section>
<section class="rp-section" id="aller-plus-loin" aria-labelledby="rp-advanced-title"><h3 id="rp-advanced-title">Pour aller plus loin</h3>
<div class="rp-card"><h4>Décide dans un contexte de travail</h4><ol class="c11-instructions"><li>Lis la situation.</li><li>Compare les options et choisis ta réponse.</li><li>Lis l’explication avant de passer à la suite.</li></ol><div id="rp-advanced"></div></div></section>
{series}<noscript><p>Active JavaScript pour faire les activités. Le mémo et ses détails restent accessibles.</p></noscript></div>
<p class="num-top"><a href="#memo">Revenir au tableau mémo</a></p>
<script type="application/json" id="rp-data">{config}</script>
<script defer src="../assets/{PRACTICE_JS}?v=2"></script>
'''
    return before+details+practice+after
