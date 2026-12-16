"""Pratique C11 : quatre séries d’italique. Pages imprimées du Modulo."""
from .number_series import row

RULES = {
    'title': (1, '193', 'Dans une phrase, mets le titre complet en italique. Le mot qui présente l’œuvre reste en caractères droits s’il ne fait pas partie du titre.'),
    'punct': (1, '193', 'Le titre est en italique. Un signe qui termine la phrase sans appartenir au titre garde le style de la phrase.'),
    'part': (2, '193', 'Si tu nommes un chapitre ou un article avec l’œuvre complète, mets le titre de la partie entre guillemets et en caractères droits. Mets le titre de l’œuvre complète en italique.'),
    'foreign': (3, '190-191', 'Dans un texte en français, mets en italique le mot ou l’expression encore utilisé comme un mot étranger.'),
    'loan': (3, '190-191', 'Un mot devenu courant en français, comme pizza ou matador, reste en caractères droits.'),
    'vehicle': (4, '189-190', 'Mets en italique le nom donné à ce véhicule précis. Le type de véhicule et sa marque restent en caractères droits.'),
    'model': (4, '189-190', 'La marque et le modèle peuvent désigner plusieurs véhicules. Ils restent en caractères droits.'),
    'word': (5, '191-192', 'Dans ces exercices, mets en italique le mot ou la lettre dont on parle, par exemple pour expliquer son orthographe.'),
    'ordinary': (5, '191-192', 'Si le mot parle d’une chose et non de sa propre façon de s’écrire, garde les caractères droits.'),
    'note': (6, '192', 'Dans une phrase, mets le nom de la note de musique en italique. Le mot qui la précise reste droit.'),
    'alteration': (6, '192', 'Les mots dièse, bémol, bécarre, majeur et mineur précisent la note. Dans ces phrases, ils restent en caractères droits.'),
    'variable': (6, '185', 'Une variable est une lettre qui représente une valeur. Mets cette lettre en italique.'),
    'symbol': (6, '185 et 121', 'Le symbole d’une unité reste en caractères droits, même à côté d’une variable en italique.'),
    'stage': (7, '187-188', 'Une didascalie indique un geste ou une façon de jouer au théâtre. Elle est en italique et le personnage ne la dit pas à voix haute.'),
    'reply': (7, '187-188', 'La réplique reste en caractères droits : ce sont les mots que le personnage dit à voix haute.'),
    'quote': (8, '186-187', 'Les guillemets signalent déjà les paroles citées en français. Dans cet exercice, garde ces paroles en caractères droits.'),
    'emphasis': (8, '195', 'Si les consignes demandent de faire ressortir une expression en italique, applique ce style seulement à cette expression.'),
}

def s(text, rule, italic=True, good_at_start=False):
    assert text and rule in RULES
    labels = ['En italique', 'En romain']
    if not italic:
        labels.reverse()
    return {
        'choices': [text, text],
        'italic_choices': [italic, not italic],
        'choice_labels': labels,
        'start': 0 if good_at_start else 1,
        'rule': rule,
    }

SERIES = [
    ('Reconnaître un titre, un mot et une citation', [
        row('Pour le club de lecture, Sofia emprunte le roman {0} à la bibliothèque.', s('Matilda', 'title')),
        row('La troupe répète {0} avant la générale de vendredi.', s('L’Avare', 'title')),
        row('Dans la légende, le mot {0} devrait être écrit au pluriel.', s('vitrail', 'word')),
        row('À la pause, le traiteur sert de la {0} aux bénévoles.', s('pizza', 'loan', False)),
        row('La gardienne du musée explique : « {0} »', s('La dernière visite commence à quinze heures.', 'quote', False)),
        row('Pour sa présentation, Malik choisit le film {0}.', s('La Guerre des tuques', 'title')),
        row('La maquettiste vérifie si la lettre {0} est bien lisible dans ce caractère.', s('g', 'word')),
        row('La libraire recommande le {0} {1} à une jeune lectrice.', s('roman', 'ordinary', False), s('Le Petit Prince', 'title', True, True)),
        row('Un {0} quitte le port avant le lever du soleil.', s('yacht', 'loan', False, True)),
        row('En classe, nous regardons le film {0} avec les sous-titres.', s('Ratatouille', 'title', True, True)),
    ]),
    ('Comparer les usages', [
        row('La preuve a été préparée avec la variable {0}, qui représente la largeur du bloc.', s('l', 'variable')),
        row('L’étiquette indique que la masse du colis est de 8 {0}.', s('kg', 'symbol', False)),
        row('Au théâtre, la mention {0} n’est pas lue à voix haute.', s('(Elle recule de deux pas.)', 'stage')),
        row('Pour accorder sa guitare, Ana joue un {0} {1}.', s('fa', 'note'), s('dièse', 'alteration', False)),
        row('Pour illustrer son propos sur la course, l’auteur conserve le terme anglais {0} dans le texte.', s('negative split', 'foreign')),
        row('La navette baptisée {0} fait sa première traversée.', s('Étoile du Nord', 'vehicle')),
        row('Pour livrer le décor, on a loué un {0}.', s('Ford Transit', 'model', False)),
        row('L’article « Une forêt en ville » paraît dans le magazine {0}.', s('Québec Science', 'title')),
        row('Le mot {0} peut être un nom ou un verbe selon la phrase.', s('marche', 'word', True, True)),
        row('Une fanfare termine le concert avec un morceau en {0} mineur.', s('ré', 'note', True, True)),
    ]),
    ('Distinguer deux rôles dans la même phrase', [
        row('La fiche oppose le mot {0}, qui contient deux accents, à la {1} sur laquelle on pose les livres.', s('étagère', 'word'), s('étagère', 'ordinary', False)),
        row('La revue {0} publie l’article {1} dans son numéro de septembre.', s('Les Débrouillards', 'title'), s('« Un jardin sur le toit »', 'part', False)),
        row('Dans le conducteur, {0} indique le geste, tandis que {1} est la réplique.', s('(Il baisse la voix.)', 'stage'), s('Je reviens ce soir.', 'reply', False)),
        row('Pour le concert, le cor doit jouer en {0} {1}, puis attendre le signal.', s('si', 'note'), s('bémol', 'alteration', False)),
        row('Sur le plan, la variable {0} désigne une distance exprimée en {1}.', s('d', 'variable'), s('m', 'symbol', False)),
        row('Le guide montre où le navire baptisé {0} a accosté après la tempête.', s('L’Aurore', 'vehicle')),
        row('La directrice annonce : « {0} » Le texte d’accueil est déjà en français.', s('Les portes ouvrent à dix-neuf heures.', 'quote', False)),
        row('Le devis demande d’accentuer la mention {0}, plutôt que le nom du fichier.', s('version approuvée', 'emphasis')),
        row('L’édition du roman {0} utilisée en classe donne une courte notice sur Victor Hugo.', s('Les Misérables', 'title', True, True)),
        row('La troupe organise un {0} pour fêter la première.', s('méchoui', 'loan', False, True)),
    ]),
    ('Relire des textes de production', [
        row('Dans le programme du théâtre, la pièce {0} a pour indication de jeu {1}. La réplique commence ensuite par {2}', s('Roméo et Juliette', 'title'), s('(Elle s’approche du balcon.)', 'stage'), s('Quelqu’un est là?', 'reply', False)),
        row('Dans un dossier sur les voyages, le yacht baptisé {0} arrive au quai à côté d’un camion {1}. Le reportage paraît dans {2}.', s('Le Vent du large', 'vehicle'), s('Volvo', 'model', False), s('Québec Science', 'title')),
        row('Sur la même page, le luthier accorde la note {0} {1}, puis cite le mot {2} pour en expliquer la terminaison.', s('do', 'note'), s('dièse', 'alteration', False), s('luthier', 'word')),
        row('Le bilan indique que la variable {0} représente une durée mesurée en {1}; le devis demande de faire ressortir les mots {2} en italique.', s('t', 'variable'), s('s', 'symbol', False), s('mesure provisoire', 'emphasis')),
        row('Le chapitre {0} est extrait du roman fictif {1}. La fiche reprend aussi cette phrase de la libraire : « {2} »', s('« Le quai désert »', 'part', False), s('Les lumières du port', 'title'), s('Je le conseille aux lecteurs curieux.', 'quote', False)),
        row('Dans la chronique de cinéma, Ariane conserve le terme anglais {0} pour parler d’une scène qui précède le générique. Dans la scène, les personnages mangent une {1}.', s('cold open', 'foreign'), s('pizza', 'loan', False)),
        row('As-tu vu le film {0}?', s('Les Choristes', 'punct')),
        row('Dans le lexique, {0} désigne la surface sur laquelle on marche; dans le compte rendu du concert, {1} est le nom de la note jouée par la violoniste.', s('sol', 'word'), s('sol', 'note')),
        row('Le conservateur écrit : « {0} » Le vernissage est annoncé dans le quotidien {1}.', s('L’entrée est gratuite samedi.', 'quote', False, True), s('Le Devoir', 'title', True, True)),
        row('Le texte de la pièce contient la consigne {0} avant la réplique {1}', s('(Il consulte le plan.)', 'stage', True, True), s('On peut commencer.', 'reply', False, True)),
    ]),
]

assert len({item['text'] for _, lot in SERIES for item in lot}) == 40
assert all(len(lot) == 10 for _, lot in SERIES)
