"""Contextual examples for comparing alignment without altering the text."""
from html import escape

SAMPLES = [
    ('Dans le studio', False,
     'La photographe  règle la lumière avant l’arrivée de son modèle. Elle éloigne le réflecteur de la fenêtre, puis vérifie que le fond ne projette aucune ombre sur le mur.',
     'Deux espaces séparent « photographe » et « règle ». Garde une seule espace.'),
    ('Une annonce au musée', True,
     'Le musée ouvre  ses portes plus tôt pendant le festival. La médiatrice attend le public près de la billetterie et présente, avant la visite, les œuvres qui viennent d’être restaurées.',
     'Deux espaces séparent « ouvre » et « ses ». Les autres blancs de cette ligne sont des espaces simples étirées par la justification.'),
    ('Le départ de la navette', True,
     'La navette part  du quai principal dès que les cyclistes ont chargé leurs vélos. Au premier arrêt, le chauffeur  descend pour aider les voyageurs à sortir leurs bagages.',
     'Il y a deux doubles espaces : entre « part » et « du », puis entre « chauffeur » et « descend ».'),
    ('Au marché de quartier', True,
     'Le marché réunit des producteurs du quartier et des artisans venus présenter leurs créations. Une bénévole remet un plan aux visiteurs pendant que les musiciens s’installent au bout de la rue.',
     'Aucun double espace. Les blancs plus larges viennent de la justification, pas d’une frappe en trop.'),
]

def render_paragraph_spacing():
    cards = []
    for i, (title, justified, sample, answer) in enumerate(SAMPLES, 1):
        mode = 'justify' if justified else 'left'
        left, right = ('false','true') if justified else ('true','false')
        cards.append(f'''<article class="rp-card cps-card" data-alignment="{mode}" aria-labelledby="cps-title-{i}">
<h4 id="cps-title-{i}">{escape(title)}</h4>
<div class="rp-btns cps-options" role="group" aria-label="Alignement du paragraphe">
<button type="button" class="rp-btn" data-align="left" aria-pressed="{left}">Aligné à gauche</button>
<button type="button" class="rp-btn" data-align="justify" aria-pressed="{right}">Justifié</button></div>
<div class="cps-paper"><p class="cps-copy">{escape(sample)}</p><div class="cps-marks" aria-hidden="true"></div></div>
<button type="button" class="rp-btn" data-show-spaces aria-pressed="false" aria-controls="cps-answer-{i}">Afficher les espaces</button>
<p class="cps-answer" id="cps-answer-{i}" hidden>{escape(answer)}</p></article>''')
    return f'''<section class="rp-section cps" id="espaces-justifies" aria-labelledby="cps-title">
<h3 id="cps-title">Repérer les doubles espaces dans un paragraphe</h3>
<p>La justification élargit les blancs pour aligner les deux bords du texte. Deux lignes peuvent donc avoir des espaces de largeurs différentes sans qu’il y ait de faute.</p>
<ol class="c11-instructions"><li>Compare les blancs entre les mots <strong>sur une même ligne</strong>, pas d’une ligne à l’autre.</li><li>Bascule entre les deux alignements. Le texte ne change pas. Certains paragraphes n’ont pas de double espace.</li><li>Affiche les espaces pour vérifier : un point par espace. Deux points côte à côte signalent deux espaces sécables.</li></ol>
{''.join(cards)}
<p>Dans InDesign, utilise <strong>Texte &gt; Afficher les caractères masqués</strong> pour confirmer. Un blanc qui paraît large ne suffit pas à prouver qu’une espace a été tapée en trop.</p>
<p class="num-sources">Modulo, p.&nbsp;91-93 et 234 · <a href="https://helpx.adobe.com/fr/indesign/desktop/language-and-proofing/glyphs-characters-and-expressions/view-or-show-hidden-characters.html">Adobe : afficher les caractères masqués</a></p>
<noscript><p>Active JavaScript pour changer l’alignement et afficher les espaces.</p></noscript>
</section><script defer src="../assets/c11-paragraph-spacing.js"></script>'''
