"""Build the common, no-hint practice layout for the C11 reference pages."""
from html import escape
import json
from pathlib import Path
import re
from practice.lessons import LESSONS
from practice.series_signs import actions
from practice.paragraph_spacing import render_paragraph_spacing
from practice.hidden_demo import render_hidden_demo
from practice.number_series import RULES as NUMBER_RULES, SERIES as NUMBER_SERIES
from practice.abbreviation_series import RULES as ABBR_RULES, SERIES as ABBR_SERIES
from practice.capital_series import RULES as CAP_RULES, SERIES as CAP_SERIES
from practice.espacement_series import RULES as SPACE_RULES, SERIES as SPACE_SERIES
from practice.coupure_series import RULES as CUT_RULES, SERIES as CUT_SERIES
from practice.italic_series import RULES as ITAL_RULES, SERIES as ITAL_SERIES
from practice.address_series import RULES as ADDR_RULES, SERIES as ADDR_SERIES

SERIES_BY_SECTION = {
    "espacements": (SPACE_RULES, SPACE_SERIES),
    "coupures": (CUT_RULES, CUT_SERIES),
    "italiques": (ITAL_RULES, ITAL_SERIES),
    "adressage": (ADDR_RULES, ADDR_SERIES),
    "capitales": (CAP_RULES, CAP_SERIES),
    "nombres": (NUMBER_RULES, NUMBER_SERIES),
    "abreviations": (ABBR_RULES, ABBR_SERIES),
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

def render_series(slug):
    if slug not in SERIES_BY_SECTION:
        return '', '', ''
    rules, rows = SERIES_BY_SECTION[slug]
    series_link = '<a href="#series">Séries de 10 phrases</a>'
    rows = [[title,[{**row, 'parts':[{**part,'actions':actions(part,slug)}
                                     for part in row['parts']]} for row in items]] for title,items in rows]
    series_data = json.dumps({'rules': rules, 'series': rows, 'slug': slug}, ensure_ascii=False).replace('<', '\\u003c')
    script_version = '?v=16' if slug == 'espacements' else '?v=15'
    decision = '<p>Si une phrase est déjà juste, choisis « Rien à corriger » sous cette phrase.</p>' if slug == 'espacements' else ''
    orientation = '<p>Séries 1 à 4 : les cas courants. Séries 5 à 8 : des cas plus variés, puis un mélange de règles.</p>' if slug == 'capitales' else ''
    if slug == 'coupures':
        orientation = '<p>Le repère ⏎ montre la fin de ligne dans l’épreuve. Il ne fait pas partie du texte imprimé.</p>'
    if slug in {'espacements', 'adressage', 'coupures', 'nombres', 'abreviations'}:
        guide = '#demo-indesign' if slug == 'espacements' else '../espacements/#demo-indesign'
        orientation += f'<p><strong>Comme sur papier :</strong> annote seulement les défauts visibles. Un blanc normal ou un groupe qui tient sur la ligne ne suffit pas pour conclure qu’une espace est du mauvais type. <a href="{guide}">Voir la différence avec InDesign</a>.</p>'
    annotation_version = 2 if slug == 'nombres' else 1
    shared = '' if slug == "espacements" else (f'<script defer src="../assets/c11-annotation.js?v={annotation_version}"></script>'
        '<script defer src="../assets/c11-div-signs.js?v=3"></script>')
    series = f'''<section class="rp-section" id="series" aria-labelledby="series-title">
<h3 id="series-title">Séries de 10 phrases</h3>
<p>Relis dix phrases à la fois. Certaines sont déjà justes.</p>{decision}{orientation}
<p>Sur ordinateur, la petite palette suit la phrase que tu pointes ou utilises. Les noms des signes restent dans la banque au début de la série.<span class="cs-palette-mobile-help">Sur petit écran, la palette reste en haut. Fais-la glisser pour voir les autres signes.</span></p>
<ol class="c11-instructions"><li>Repère une erreur et choisis un signe DIV.</li><li>Pose le signe dans le texte. Pour un passage plus long, sélectionne-le ou utilise « Étendre la sélection ».</li><li>Reporte les signes dans la marge de la même phrase, dans l’ordre du texte. Pour les déplacer, glisse-les ou touche un signe et utilise les flèches.</li><li>Vérifie la série. Le corrigé et les références apparaissent sous chaque phrase.</li></ol>
<details id="cs-keys"><summary>Au clavier</summary><p>Sur une phrase, utilise les flèches pour parcourir le texte (Maj pour étendre la sélection), puis Entrée pour passer aux commandes.</p></details>
<div class="rp-btns cs-lots" role="group" aria-label="Choisir une série"></div>
<p><a href="../correction-epreuves/">Revoir les signes de correction DIV</a></p>
<p class="cs-status" role="status" tabindex="-1"></p><div class="cs-host"></div>
<noscript>Active JavaScript pour faire les séries.</noscript></section>
<script type="application/json" id="series-data">{series_data}</script>{shared}<script defer src="../assets/c11-series.js{script_version}"></script>'''
    return series_link, series, f'<link rel="stylesheet" href="../assets/c11-series.css?v=15">' + ('<link rel="stylesheet" href="../assets/c11-hidden.css?v=3">' if slug == "espacements" else "")


def render_reference(slug, source):
    from report_catalog import section_catalog
    config=json.dumps(section_catalog(slug),ensure_ascii=False).replace('<','\\u003c')
    progress_version = 6 if slug in {'espacements', 'nombres'} else 5
    source=source.replace('</head>', '<script id="c11-progress-config" type="application/json">'+config+f'</script><link rel="stylesheet" href="../assets/c11-progress.css?v=2"><script defer src="../assets/c11-progress.js?v={progress_version}"></script></head>',1)
    if slug == 'italiques':
        series_link, series, series_css = render_series(slug)
        before, remainder = source.split('</head>', 1)
        remainder = remainder.replace('<a href="#aller-plus-loin">Pour aller plus loin</a>', '<a href="#aller-plus-loin">Pour aller plus loin</a>'+series_link, 1)
        remainder = remainder.replace('<noscript><p>Active JavaScript pour faire les exercices interactifs.', series+'<noscript><p>Active JavaScript pour faire les exercices interactifs.', 1)
        css = f'<link rel="stylesheet" href="../assets/{PRACTICE_CSS}?v=4">'
        return before+css+series_css+'</head>'+remainder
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
    before = before.replace('</head>', f'<link rel="stylesheet" href="../assets/{PRACTICE_CSS}?v=4"></head>', 1)
    proof = resolve_marks(src)
    bank = {key: {'label': MARKS[key], 'word': key in WORD_MARKS, **{k: signs[key][k] for k in ['texte','marge']}}
            for key in dict.fromkeys(line['key'] for line in proof if line['key'])}
    config = json.dumps({**{k: v for k,v in src.items() if k not in {'detail','proof','proof_intro'}},
                         'proof':proof,'bank':bank}, ensure_ascii=False).replace('<','\\u003c')
    # The scoped typography pass in build.py also normalizes the examples and feedback in this JSON.
    title2 = escape(src['middle_title'])
    additional = escape(src.get('proof_intro',''))
    series_link, series, series_css = render_series(slug)
    if series_css:
        before = before.replace('</head>', series_css+'</head>', 1)
    comparison_link = ''
    comparison = ''
    demo = ''
    if slug == 'espacements':
        before = before.replace('</head>', '<link rel="stylesheet" href="../assets/c11-paragraph-spacing.css?v=6"></head>', 1)
        comparison_link = '<a href="#espaces-justifies">Paragraphes justifiés</a>'
        comparison = render_paragraph_spacing()
        demo = render_hidden_demo()
    decision = '<p>Si une ligne est déjà juste, choisis « Rien à corriger » sous cette ligne.</p>' if slug == 'nombres' else ''
    practice = f'''
<div class="rp-workshop" aria-labelledby="exercices">
<header class="rp-workshop-head">
<p class="rp-kicker">Pratique · C11</p>
<h2 id="exercices">Exercices</h2>
<p>Commence par les cas simples, puis essaie l’épreuve sans indices.</p>
<nav aria-label="Accès rapide aux exercices"><a href="#pratique">L’essentiel</a><a href="#signes">Épreuve sans indices</a><a href="#aller-plus-loin">Pour aller plus loin</a>{series_link}{comparison_link}</nav>
</header>
<section class="rp-section" id="pratique" aria-labelledby="rp-essential"><h3 id="rp-essential">L’essentiel</h3>
<div class="rp-card"><h4>1. Choisis la bonne réponse</h4><ol class="c11-instructions"><li>Choisis une réponse.</li><li>Lis l’explication.</li><li>Touche « Exemple suivant ».</li></ol><div id="rp-base"></div></div>
<div class="rp-card"><h4>2. {title2}</h4><div id="rp-middle"></div></div></section>
<section class="rp-section" id="signes" aria-labelledby="rp-proof-title"><h3 id="rp-proof-title">Épreuve sans indices</h3>
<p>Comme sur papier, annote seulement les défauts visibles. Certaines lignes sont déjà correctes.</p>{decision}
{f'<p>{additional}</p>' if additional else ''}
<ol class="c11-instructions"><li>Lis l’épreuve et repère ce qui doit être corrigé.</li><li>Choisis un signe de correction.</li><li>Touche l’endroit à corriger dans le texte.</li><li>Reporte le même signe dans la marge de cette ligne.</li><li>Quand tu as terminé, touche « Vérifier mes annotations ».</li></ol>
<details class="c11-instruction-help"><summary>Au clavier</summary><ul class="c11-instructions"><li>Tab pour atteindre une ligne ou sa marge.</li><li>← et → pour te déplacer dans la ligne.</li><li>Entrée pour poser le signe.</li></ul></details>
<div id="rp-proof"></div><p class="num-sources"><a href="../correction-epreuves/">Revoir la méthode et les signes DIV</a></p></section>
<section class="rp-section" id="aller-plus-loin" aria-labelledby="rp-advanced-title"><h3 id="rp-advanced-title">Pour aller plus loin</h3>
<div class="rp-card"><h4>Décide dans un contexte de travail</h4><ol class="c11-instructions"><li>Lis la situation.</li><li>Compare les options et choisis ta réponse.</li><li>Lis l’explication avant de passer à la suite.</li></ol><div id="rp-advanced"></div></div></section>
{comparison}{series}<noscript><p>Active JavaScript pour faire les activités. Le mémo et ses détails restent accessibles.</p></noscript></div>
<p class="num-top"><a href="#memo">Revenir au tableau mémo</a></p>
<script type="application/json" id="rp-data">{config}</script>
<script defer src="../assets/{PRACTICE_JS}?v={6 if slug == "nombres" else 5}"></script>
'''
    return before+details+demo+practice+after
