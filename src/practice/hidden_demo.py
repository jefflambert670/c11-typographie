"""The InDesign composition preview is reference material, not a paper proof."""
from html import escape

SAMPLES = [
    ('Espace sécable', '\uE020', 'Deux', ' ', 'mots'),
    ('Espace insécable', '\uE0A0', '24', '\u00A0', 'kg'),
    ('Espace fine insécable', '\uE209', '15', '\u202F', '%'),
    ('Espace demi-cadratin', '\uE202', '(Québec)', '\u2002', 'H7N\u00A01A1'),
]

def render_hidden_demo():
    entries = ''.join(
        f'<li><span class="c11-indesign-sample">{escape(before)}'
        f'<span class="c11-indesign-gap">{space}<span aria-hidden="true" class="c11-indesign-glyph c11-hidden-glyph">{glyph}</span></span>{escape(after)}</span>'
        f'<span class="c11-indesign-type">{label}</span></li>'
        for label, glyph, before, space, after in SAMPLES
    )
    return f'''<section class="rp-section c11-indesign" id="demo-indesign" aria-labelledby="demo-indesign-title">
<h2 id="demo-indesign-title">Sur papier ou dans InDesign?</h2>
<p><strong>Sur papier, annote seulement ce que tu vois.</strong> Si « 24 kg » tient sur une ligne et que le blanc paraît normal, ne marque rien. Si « 24 » finit une ligne et que « kg » commence la suivante, annote la coupure avec un signe de report.</p>
<p><strong>Dans InDesign, vérifie quel type d’espace a été inséré.</strong> Dans le menu <strong>Texte</strong>, choisis <strong>Afficher les caractères masqués</strong>. Ces repères montrent les espaces et les autres caractères qui ne s’impriment pas. Même si « 24 kg » tient déjà ensemble, il faut une insécable pour éviter qu’une modification de la mise en page sépare le nombre de son unité.</p>
<details><summary>Voir les caractères masqués dans des exemples</summary>
<ul class="c11-indesign-samples">{entries}</ul>
<p class="num-sources">Repères : <a href="https://www.indiscripts.com/post/2015/10/indesign-hidden-glyphs-as-a-typeface_">InDesign Hidden Regular, Marc Autret</a> · <a href="../assets/InDesignHidden-LICENCE.txt">CC BY-SA</a></p>
</details></section>'''
