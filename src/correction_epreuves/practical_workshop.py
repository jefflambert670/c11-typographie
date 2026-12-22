import json
import re
from pathlib import Path
from course_assets import assets
from lesson_insert import INSERT_SIGN
from lesson_words import WORD_SIGN

ROOT = Path(__file__).resolve().parent


def add_practical_workshop(html, letter_sign, delete_sign):
    a = assets()
    mark = letter_sign.replace('class="c11-trace"', 'class="c11-quiz-sign"')
    cards = [
        dict(id='word_noir', label='Remplacer un mot par noir', kind='word', glyph=WORD_SIGN, note=WORD_SIGN+'<span>noir</span>'),
        dict(id='letter_e', label='Remplacer une lettre par ê', kind='letter', glyph=mark, note=mark+'<span>ê</span>'),
        dict(id='fine', label='Ajouter une espace fine', kind='insert', glyph=INSERT_SIGN, note=INSERT_SIGN+a['fine']),
        dict(id='italic', label='Mettre un mot en italique', kind='italic', glyph=a['italic'], note='<img class="source-label" alt="Consigne italique encerclée" src="'+a['labels']['italic']+'">'),
        dict(id='delete_letter', label='Enlever une lettre', kind='letter', glyph=mark, note=delete_sign),
        dict(id='space', label='Ajouter une espace sécable', kind='insert', glyph=INSERT_SIGN, note=INSERT_SIGN+a['hash']),
        dict(id='insert_r', label='Ajouter la lettre r', kind='insert', glyph=INSERT_SIGN, note=INSERT_SIGN+'<span>r</span>'),
        dict(id='nbsp', label='Ajouter une espace insécable', kind='insert', glyph=INSERT_SIGN, note=INSERT_SIGN+a['nbsp']),
        dict(id='caps', label='Mettre un mot en capitales', kind='caps', glyph=a['caps'], note='<img class="source-label" alt="Consigne capitales encerclée" src="'+a['labels']['caps']+'">'),
    ]
    lines = [
        ['Dans', 'la', 'foret,', 'un', 'lappin', 'blanc', 'regagne', 'son', 'terrier.'],
        ['Près', 'de', 'la', 'pote,', 'le', 'roman', 'Matilda', 'de', 'Roald', 'Dahl', 'est', 'en', 'vitrine.'],
        ['Leclub', 'apporte', 'une', 'caisse', 'de', '10', 'kg.'],
    ]
    expected = [
        dict(key='c:0:2:3', card='letter_e', kind='letter', line=0, order=0, word='w:0:2', label='Le e de « foret »'),
        dict(key='c:0:4:3', acceptedKeys=['c:0:4:2', 'c:0:4:3'], card='delete_letter', kind='letter', line=0, order=1, word='w:0:4', label='Un des deux p de « lappin »'),
        dict(key='w:0:5', card='word_noir', kind='word', line=0, order=2, word='w:0:5', label='Le mot « blanc »'),
        dict(key='g:1:3:2', card='insert_r', kind='insert', line=1, order=0, word='w:1:3', label='Entre le o et le t de « pote »'),
        dict(key='w:1:6', card='italic', kind='italic', line=1, order=1, word='w:1:6', label='Le titre « Matilda »'),
        dict(key='g:2:0:2', card='space', kind='insert', line=2, order=0, word='w:2:0', label='Entre « Le » et « club »'),
        dict(key='s:2:5', card='nbsp', kind='insert', line=2, order=1, word='w:2:5', label='L’espace entre 10 et kg'),
    ]
    bank = ''.join('<button class="wp-card" data-wp-card="'+c['id']+'" draggable="true" aria-pressed="false"><span class="wp-card-visual" aria-hidden="true">'+c['note']+'</span><span>'+c['label']+'</span></button>' for c in cards)
    workshop = '''<div id="wp-workshop-view"><div id="c11-practical-workshop" class="workshop" data-result="ready">
<p class="c11-kicker">Révision · Atelier pratique</p><h2 tabindex="-1">À toi de corriger l’épreuve</h2>
<p class="course-intro">Tu peux revenir aux leçons en tout temps. Tes annotations restent en place pendant cette visite.</p>
<div class="wp-brief"><h3>Ta commande : 7 corrections</h3><p>Corrige l’orthographe et la séparation des mots. Le lapin doit être <strong>noir</strong>, le titre du roman <em>Matilda</em> doit être en italique et <strong>10&nbsp;kg</strong> doit rester sur une même ligne. Dans cet exercice, c’est la commande qui demande de lier le nombre et l’unité.</p></div>
<ol class="wp-instructions c11-instructions"><li>Repère les erreurs dans le texte.</li><li>Glisse la carte sur la lettre, le mot ou l’espace à corriger.</li><li>Glisse la même carte dans la marge de cette ligne.</li><li>Dans la marge, place les signes du texte vers l’extérieur.</li><li>Quand tu as terminé, clique sur « Vérifier mon travail ».</li></ol>
<details class="c11-instruction-help"><summary>Annoter sans glisser</summary><p><strong>Au clic</strong></p><ol class="c11-instructions"><li>Choisis une carte.</li><li>Clique sur l’endroit à corriger.</li><li>Clique dans la case de marge.</li></ol><p><strong>Au clavier</strong></p><ol class="c11-instructions"><li>Utilise Tab pour atteindre une carte, puis Entrée pour la choisir.</li><li>Utilise Tab pour atteindre le texte ou la marge.</li><li>Déplace-toi avec les flèches.</li><li>Appuie sur Entrée pour déposer la carte.</li></ol></details><p class="wp-help">Tu peux réutiliser les cartes. Certaines ne servent pas dans cette épreuve.</p>
<div class="wp-tools"><button id="wp-check" class="c11-control c11-forward">Vérifier mon travail</button><button id="wp-undo" class="c11-control" disabled>Annuler un geste</button><button id="wp-erase" class="c11-control" aria-pressed="false">Effacer un signe</button><button id="wp-zones" class="c11-control" aria-pressed="false">Voir les emplacements</button><button id="wp-reset" class="c11-control" disabled>Recommencer</button><button class="memo-button" data-open-memo>Fiche mémo</button></div>
<p id="wp-selection" class="wp-selection" aria-live="polite">Choisis un signe dans la banque pour commencer.</p>
<div class="wp-layout"><aside class="wp-bank" aria-labelledby="wp-bank-title"><h3 id="wp-bank-title">Banque de signes</h3><p>Texte : repérage<br>Marge : rectification</p><div class="wp-bank-cards">'''+bank+'''</div></aside>
<div class="wp-board-column"><p class="wp-scroll-help">L’épreuve garde ses lignes. Sur un petit écran, fais défiler horizontalement pour atteindre les deux marges.</p><div id="wp-board-scroll" class="wp-board-scroll" tabindex="0" role="region" aria-label="Épreuve à annoter, avec ses deux marges"><div id="wp-proof" class="wp-paper"></div></div><details class="c11-instruction-help"><summary>Modifier une annotation</summary><ul class="c11-instructions"><li>Pour déplacer un signe, glisse-le au bon endroit.</li><li>Pour le retirer, choisis « Effacer un signe » et clique sur le signe posé.</li></ul></details></div></div>
<div id="wp-feedback" class="wp-feedback" tabindex="-1" hidden></div><p id="wp-live" class="sr-only" role="status" aria-live="polite"></p>
<div id="wp-corrected" class="wp-corrected" hidden><h3>Voici ton texte corrigé <span id="wp-complete">Réussi</span></h3><p>Dans la forêt, un lapin noir regagne son terrier.<br>Près de la porte, le roman <em>Matilda</em> de Roald Dahl est en vitrine.<br>Le club apporte une caisse de 10&nbsp;kg.</p><p class="wp-help">Les sept corrections et leurs indications en marge sont bien placées.</p></div>
<p class="wp-source">Signes tirés de <cite>C10-correction-et-signes-DIV-2025.pdf</cite>, pages 1 et 2. Ordre des marges : exemples des pages 3 et 4.</p>
</div></div>'''
    match = re.search(r'(<section id="c11-lesson-review"[^>]*>)(.*?)(</section>)', html, re.S)
    assert match
    modes = '<div class="wp-modes" role="group" aria-label="Activité de révision"><button class="course-case" data-practice-view="workshop" aria-pressed="true">Atelier pratique</button><button class="course-case" data-practice-view="quiz" aria-pressed="false">Quiz de reconnaissance</button></div>'
    replacement = match[1]+modes+workshop+'<div id="wp-quiz-view" hidden>'+match[2]+'</div>'+match[3]
    html = html[:match.start()]+replacement+html[match.end():]
    html = html.replace('<span id="c11-review-done" class="c11-lesson-badge" hidden>Terminé</span>', '<span id="c11-review-done" class="c11-lesson-badge" hidden>Quiz terminé</span>')
    route = "if(hash==='corriger-des-mots'){select('words');return;}"
    assert route in html
    html = html.replace(route, route+"if(hash==='atelier'){select('review');return;}", 1)
    css = (ROOT/'practical_workshop.css').read_text()
    js = (ROOT/'practical_workshop.js').read_text()
    data = json.dumps(dict(cards=cards, lines=lines, expected=expected), ensure_ascii=False)
    html = html.replace('</head>', '<style>'+css+'</style></head>', 1)
    html = html.replace('</body>', '<script>(()=>{const DATA='+data+';\n'+js+'\n})();</script></body>', 1)
    return html
