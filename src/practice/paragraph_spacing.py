"""Contextual examples for comparing alignment without altering the text."""
from html import escape

SAMPLES = [
    ('Dans le studio', False,
     'La photographe  règle la lumière avant l’arrivée de son modèle. Elle éloigne le réflecteur de la fenêtre, puis vérifie que le fond ne projette aucune ombre sur le mur.',
     'Deux espaces séparent « photographe » et « règle ». Garde une seule espace.'),
    ('Une annonce au musée', True,
     'Le musée ouvre  ses portes plus tôt pendant le festival. La médiatrice attend le public près de la billetterie et présente, avant la visite, les œuvres qui viennent d’être restaurées.',
     'Deux espaces séparent « ouvre » et « ses ». Les autres blancs de la ligne sont des espaces simples que le logiciel a élargies pour aligner les deux bords.'),
    ('Le départ de la navette', True,
     'La navette part  du quai principal dès que les cyclistes ont chargé leurs vélos. Au premier arrêt, le chauffeur  descend pour aider les voyageurs à sortir leurs bagages.',
     'Il y a deux doubles espaces : entre « part » et « du », puis entre « chauffeur » et « descend ».'),
    ('Au marché de quartier', True,
     'Le marché réunit des producteurs du quartier et des artisans venus présenter leurs créations. Une bénévole remet un plan aux visiteurs pendant que les musiciens s’installent au bout de la rue.',
     'Il n’y a aucune double espace. Le logiciel a élargi les blancs pour aligner le texte. Personne n’a tapé une espace en trop.'),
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
<div class="cps-paper"><p class="cps-copy" tabindex="0" aria-describedby="cps-keyboard">{escape(sample)}</p><div class="cps-marks" aria-hidden="true"></div></div>
<div class="rp-btns">
<button type="button" class="rp-btn" data-close-sign aria-pressed="false">Rapprocher sans joindre</button>
<button type="button" class="rp-btn" data-unchanged aria-pressed="false">Rien à corriger</button>
<button type="button" class="rp-btn" data-check>Vérifier mes marques</button>
<button type="button" class="rp-btn" data-show-spaces aria-pressed="false" hidden>Afficher les espaces</button>
<button type="button" class="rp-btn" data-reset>Recommencer</button>
</div>
<p class="cps-status" role="status"></p>
<p class="cps-answer" id="cps-answer-{i}" hidden>{escape(answer)}</p></article>''')
    return f'''<section class="rp-section cps" id="espaces-justifies" aria-labelledby="cps-title">
<h3 id="cps-title">Repérer les doubles espaces dans un paragraphe</h3>
<p>Un paragraphe <strong>justifié</strong> est aligné à gauche et à droite. Le logiciel élargit les blancs entre les mots pour aligner les deux bords. Les espaces peuvent donc être plus larges sur une ligne que sur une autre, sans qu’il y ait d’erreur.</p>
<ol class="c11-instructions"><li>Compare les blancs entre les mots <strong>sur une même ligne</strong>, pas d’une ligne à l’autre.</li><li>Choisis le signe « Rapprocher sans joindre », puis pose-le sur chaque blanc où tu soupçonnes une double espace. Touche-le de nouveau pour retirer ta marque. Si le paragraphe est déjà juste, choisis « Rien à corriger ».</li><li>Vérifie tes marques. Après la correction seulement, affiche les espaces pour voir ce qu’InDesign montrerait : un point par espace sécable.</li></ol>
<details id="cps-keyboard"><summary>Au clavier</summary><p>Sur le paragraphe, déplace-toi d’un blanc à l’autre avec les flèches. Appuie sur Entrée pour poser ou retirer une marque.</p></details>
{''.join(cards)}
<p>Sur papier, un blanc qui paraît large ne suffit pas à prouver qu’une espace a été tapée en trop. <a href="#demo-indesign">Voir la démonstration InDesign</a>.</p>
<p class="num-sources">Modulo, p.&nbsp;91-93 et 234 · Caractères masqués : <a href="https://www.indiscripts.com/post/2015/10/indesign-hidden-glyphs-as-a-typeface_">InDesign Hidden Regular</a>, Marc Autret, <a href="../assets/InDesignHidden-LICENCE.txt">CC BY-SA</a> · <a href="https://helpx.adobe.com/fr/indesign/desktop/language-and-proofing/glyphs-characters-and-expressions/view-or-show-hidden-characters.html">Adobe : afficher les caractères masqués</a></p>
<noscript><p>Active JavaScript pour changer l’alignement et afficher les espaces.</p></noscript>
</section><script defer src="../assets/c11-annotation.js?v=3"></script><script defer src="../assets/c11-div-signs.js?v=3"></script><script defer src="../assets/c11-paragraph-spacing.js?v=8"></script>'''
