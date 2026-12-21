"""Build the static C11 site from the editable course sources."""
from pathlib import Path
import re
import runpy
import shutil
import sys

from reference_practice import PRACTICE_CSS, PRACTICE_JS, render_reference

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / 'src'
COURSE = SOURCE / 'correction_epreuves'
DOCS = ROOT / 'docs'

from report_catalog import write_catalog
catalogs=write_catalog(ROOT)


def french_quotes(html):
    # The references preserve deliberate fine nonbreaking spaces (U+202F).
    # Convert any ordinary interior spaces, including those in exercise feedback.
    html = re.sub(r'« +', '«\u00a0', html)
    return re.sub(r' +»', '\u00a0»', html)

sys.path.insert(0, str(COURSE))
from practice.series_signs import bank as series_bank
import json

def mobile_memo(html):
    # Keep the table semantics in browsers that infer roles from CSS display.
    roles = {'table': 'table', 'thead': 'rowgroup', 'tbody': 'rowgroup',
             'tr': 'row', 'td': 'cell'}
    def memo(match):
        return re.sub(r'<(table|thead|tbody|tr|td|th)\b([^>]*)>',
                      lambda tag: '<' + tag[1] + ' role="' +
                      (('rowheader' if 'scope="row"' in tag[2] else 'columnheader')
                       if tag[1] == 'th' else roles[tag[1]]) + '"' + tag[2] + '>',
                      match[0])
    return re.sub(r'<table class="num-table"[^>]*>.*?</table>', memo, html, flags=re.S)


DOCS.mkdir(exist_ok=True)
(DOCS / 'assets').mkdir(exist_ok=True)
(DOCS / 'correction-epreuves').mkdir(exist_ok=True)
(DOCS / 'assets/c11-div-signs.js').write_text('window.C11Signs = '+json.dumps(series_bank(), ensure_ascii=False)+';\n')
(DOCS / 'index.html').write_text(french_quotes((SOURCE / 'accueil.html').read_text()))
for reference in sorted((SOURCE / 'references').glob('*.html')):
    destination = DOCS / reference.stem
    destination.mkdir(exist_ok=True)
    html = mobile_memo(french_quotes(render_reference(reference.stem, reference.read_text())))
    (destination / 'index.html').write_text(html)
shutil.copy2(SOURCE / 'site.css', DOCS / 'assets/site.css')
for asset in (PRACTICE_CSS, PRACTICE_JS, "c11-annotation.js", "c11-series.css", "c11-series.js", "c11-progress.js", "c11-progress.css", "c11-home-progress.js", "c11-home-progress.css", "c11-italiques.js", "c11-course-progress.js", "c11-paragraph-spacing.css", "c11-paragraph-spacing.js", "c11-hidden.css", "InDesignHidden-Regular.otf", "InDesignHidden-LICENCE.txt"):
    shutil.copy2(SOURCE / 'practice' / asset, DOCS / 'assets' / asset)
shutil.copytree(SOURCE / 'practice' / 'vendor', DOCS / 'assets' / 'vendor', dirs_exist_ok=True)
shutil.copytree(SOURCE / 'bilan_classe', DOCS / 'bilan-classe', dirs_exist_ok=True)
shutil.copy2(ROOT / 'outils/bilan-classe/catalogue.json', DOCS / 'bilan-classe/catalogue.json')
shutil.copy2(SOURCE / 'favicon.svg', DOCS / 'assets/favicon.svg')
(DOCS / '.nojekyll').touch()
runpy.run_path(str(COURSE / 'build_demo.py'), run_name='__main__')

activity = DOCS / 'correction-epreuves/index.html'
html = activity.read_text()
html = re.sub(r'<title>.*?</title>', '<title>Correction d’épreuves | C11 Typographie</title>', html, count=1, flags=re.S)
html = html.replace('<html lang="fr">', '<html lang="fr-CA">', 1)
html = html.replace('</head>', '<meta name="description" content="Apprends les signes de correction d’épreuves avec des démonstrations, des quiz et un atelier pratique."><meta name="theme-color" content="#164d80"><link rel="icon" type="image/svg+xml" href="../assets/favicon.svg"><style>'+ (SOURCE / 'site.css').read_text()+'</style></head>', 1)
header = '''<a class="portal-skip" href="#c11-main-content">Aller au contenu</a>
<header class="portal-chrome portal-header"><a class="portal-brand" href="../index.html" aria-label="C11, accueil de typographie"><span class="portal-brand-code">C11</span><span><span class="portal-brand-name">Typographie</span><span class="portal-brand-sub">Apprendre et pratiquer</span></span></a><nav class="portal-links" aria-label="Navigation du site C11"><a href="../index.html">Accueil</a><a href="index.html" aria-current="page">Correction d’épreuves</a></nav></header>'''
html = html.replace('<body>', '<body class="portal-activity">'+header, 1)
html = html.replace('<main>', '<main id="c11-main-content">', 1)
html = html.replace('<h1>C11 | Correction d’épreuves</h1>', '<p class="portal-kicker">Compétence 11 · Typographie</p><h1>Correction d’épreuves</h1>', 1)
html = html.replace('</body>', '<footer class="portal-chrome portal-footer"><span>C11 · Typographie</span><a href="../index.html">Retour à l’accueil C11</a></footer></body>', 1)
assert chr(0x2014) not in html
assert 'C10-correction-et-signes-DIV-2024.pdf' not in html
from course_progress import attach_course
html,course_catalog=attach_course(html)
catalogs['correction-epreuves']=course_catalog
(ROOT/'outils/bilan-classe/catalogues.json').write_text(json.dumps({'sections':catalogs},ensure_ascii=False,indent=2)+'\n')
shutil.copy2(ROOT/'outils/bilan-classe/catalogues.json',DOCS/'bilan-classe/catalogues.json')
activity.write_text(french_quotes(html))
from home_progress import attach_home
home=DOCS/'index.html'
home.write_text(attach_home(home.read_text(),catalogs,DOCS))
print('Built docs/index.html and docs/correction-epreuves/index.html')
