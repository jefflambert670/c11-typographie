"""Build the static C11 site from the editable course sources."""
from pathlib import Path
import re
import runpy
import shutil
import sys

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / 'src'
COURSE = SOURCE / 'correction_epreuves'
DOCS = ROOT / 'docs'

DOCS.mkdir(exist_ok=True)
(DOCS / 'assets').mkdir(exist_ok=True)
(DOCS / 'correction-epreuves').mkdir(exist_ok=True)
shutil.copy2(SOURCE / 'accueil.html', DOCS / 'index.html')
for reference in sorted((SOURCE / 'references').glob('*.html')):
    destination = DOCS / reference.stem
    destination.mkdir(exist_ok=True)
    shutil.copy2(reference, destination / 'index.html')
shutil.copy2(SOURCE / 'site.css', DOCS / 'assets/site.css')
shutil.copy2(SOURCE / 'favicon.svg', DOCS / 'assets/favicon.svg')
(DOCS / '.nojekyll').touch()
sys.path.insert(0, str(COURSE))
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
activity.write_text(html)
print('Built docs/index.html and docs/correction-epreuves/index.html')
