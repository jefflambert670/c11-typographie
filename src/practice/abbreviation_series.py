"""Original practice for Abréviations. References are the printed Modulo pages."""
from .number_series import row

RULES = {
    'cut': (1, '118', 'Quand tu enlèves la fin du mot, remplace les lettres enlevées par un point.'),
    'end': (7, '118', 'Si tu enlèves des lettres au milieu du mot et gardes sa dernière lettre, ne mets pas de point.'),
    'single': (9, '118', 'Dans M., on garde seulement la première lettre de Monsieur. Le point remplace les lettres enlevées.'),
    'pages': (3, '119', 'Pour une ou plusieurs pages, écris p. Une espace insécable garde p. avec le numéro de page.'),
    'number': (3, '118', 'Dans l’abréviation de numéro, le o est plus petit et surélevé : il est en exposant. C’est la dernière lettre du mot, donc il n’y a pas de point.'),
    'numbers': (3, '118', 'Pour numéros, mets le o et le s final en exposant, plus petits et surélevés. N’ajoute pas de point.'),
    'final': (4, '119', 'À la fin d’une phrase qui donne une information, le point de l’abréviation termine aussi la phrase. N’ajoute pas un deuxième point.'),
    'other': (4, '119', 'Garde le point de l’abréviation. Ajoute ensuite la virgule ou le point d’interrogation que la phrase demande.'),
    'etc': (4, '118-119 et 133', 'Et cetera s’abrège etc. Dans une liste au fil d’une phrase, mets une virgule avant cette abréviation.'),
    'sigle': (5, '120', 'Un sigle est fait des premières lettres d’un nom. Dans cet exercice, écris ces lettres en capitales, sans points entre elles.'),
    'unit': (6, '121', 'Le symbole d’unité ne change pas au pluriel et ne prend pas de point pour être abrégé. Une espace insécable le garde avec le nombre.'),
    'volt': (6, '121', 'La majuscule fait partie du symbole du volt : écris V.'),
    'temp': (6, '253', 'Pour une température, mets une espace insécable entre le nombre et °C. Pour un angle comme 30°, colle le signe ° au nombre.'),
    'angle': (6, '253', 'Pour un angle, colle le signe ° au nombre, sans espace.'),
    'example': (1, '120', 'Par exemple s’abrège p. ex. Une espace insécable garde les deux parties sur la même ligne.'),
}

def s(good, alternate, rule, good_at_start=False):
    assert good != alternate and rule in RULES
    return {'choices': [good, alternate], 'start': 0 if good_at_start else 1, 'rule': rule}

SERIES = [
 ('Les formes de base', [
    row('Le plan du musée renvoie à la {0} 4.', s('fig.','fig','cut')),
    row('Le guide de montage renvoie aux {0} 6 et 7.', s('p.','pp.','pages')),
    row('L’équipe a réservé l’{0} 3 pour le tournage.', s('app.','app','cut')),
    row('Le réceptionniste a remis le colis à {0} Lavoie.', s('M.','M','single')),
    row('Le fourgon peut transporter une caisse de {0}.', s('25 kg','25 kgs','unit')),
    row('Le véhicule de service utilise un {0} pour trouver le chantier.', s('GPS','Gps','sigle')),
    row('Ajoute la mention « {0} » si le délai n’est qu’approximatif.', s('env.','env','cut')),
    row('Pour expliquer le schéma, renvoie à la {0} 12.', s('p.','p','pages')),
    row('La visite guidée dure {0}.', s('40 min','40 mins','unit',True)),
    row('La régie a placé le groupe dans l’{0} 8.', s('app.','app','cut',True)),
 ]),
 ('Les signes et le contexte', [
    row('Le devis cite le modèle {0} 27 à la {1} 12.', s('nᵒ','nᵒ.','number'), s('p.','p','pages')),
    row('Le coffret contient des mèches, des forets, des vis, {0}', s('etc.','etc..','final')),
    row('Le billet a-t-il été émis par Les Scènes du Canal {0}', s('inc.?','inc?','other')),
    row('Préviens {0} Fortin : elle recevra le prototype demain.', s('Mᵐᵉ','Mᵐᵉ.','end')),
    row('L’adaptateur fournit {0} à l’éclairage du comptoir.', s('12 V','12 v','volt')),
    row('La balance indique {0} pour l’ensemble des échantillons.', s('3 kg','3kg','unit')),
    row('L’école a invité plusieurs {0} du quartier au salon.', s('PME','P.M.E.','sigle')),
    row('Le centre expose plusieurs procédés, {0} la sérigraphie.', s('p. ex.','p. ex','example')),
    row('Sur le croquis, la rampe est inclinée de {0}.', s('15°','15 °','angle',True)),
    row('Le plan nomme le siège social d’Atelier du Parc {0}', s('inc.','inc..','final',True)),
 ]),
 ('Plusieurs choix dans une phrase', [
    row('Le passage des câbles apparaît à la {0} 9, à la {1} 2.', s('p.','p','pages'), s('fig.','fig','cut')),
    row('Le plan indique les portes {0} 4 et 5, près de l’{1} 2.', s('nᵒˢ','nᵒˢ.','numbers'), s('app.','app','cut')),
    row('La fiche électrique indique {0}, et la sonde mesure {1}.', s('24 V','24 v','volt'), s('18 °C','18°C','temp')),
    row('La trousse contient deux lampes, des piles, des filtres{0}', s(', etc.',' etc.','etc')),
    row('L’épreuve a-t-elle été signée par Le Studio des Rives {0}', s('inc.?','inc?','other')),
    row('Après le champ {0} souligne le numéro de téléphone à vérifier.', s('tél.,','tél,','other')),
    row('L’atelier reçoit {0} Mercier pour la remise de son dossier.', s('M.','M','single',True)),
    row('Le rapport demande de vérifier les {0} 18 et 19, puis de relire le {1} 3.', s('p.','pp.','pages'), s('chap.','chap','cut')),
    row('Pour l’installation, garde une bobine de {0} et programme un essai de {1}.', s('10 m','10 ms','unit'), s('15 min','15 mins','unit')),
    row('Son {0} l’a guidée jusqu’à l’entrée des livraisons.', s('GPS','G.P.S.','sigle',True)),
 ]),
 ('La relecture d’un document', [
    row('Le compte rendu de {0} Lavoie renvoie aux {1} 8 et 9, puis à la {2} 3.', s('M.','M','single'), s('p.','pp.','pages'), s('fig.','fig','cut')),
    row('Pour régler le capteur {0} 12, maintiens la salle à {1} et oriente le réflecteur à {2}.', s('nᵒ','nᵒ.','number'), s('20 °C','20°C','temp'), s('30°','30 °','angle')),
    row('La rallonge de {0} alimente la lampe à {1}; laisse-la refroidir {2}.', s('8 m','8 ms','unit'), s('12 V','12 v','volt'), s('5 min','5 mins','unit')),
    row('Au formulaire, repère le champ {0} puis vérifie le contrat de Graphisme de l’Est {1}', s('tél.,','tél,','other'), s('inc.','inc..','final')),
    row('Le magasin loue plusieurs appareils, {0} un projecteur et un scanner.', s('p. ex.','p. ex','example')),
    row('Les postes {0} 3 et 6 testent les applications conçues pour les {1}.', s('nᵒˢ','nᵒˢ.','numbers'), s('PME','Pme','sigle')),
    row('La responsable appelle {0} Nguyen à propos de l’{1} 2.', s('Mᵐᵉ','Mᵐᵉ.','end',True), s('app.','app','cut',True)),
    row('Le guide recommande plusieurs matériaux : du liège, du feutre, du carton{0}', s(', etc.',' etc.','etc')),
    row('Les affichettes signalent la {0} 5 et les {1} 15 et 16 du guide.', s('fig.','fig','cut',True), s('p.','pp.','pages',True)),
    row('L’équipe d’Affichage des Collines a-t-elle validé le bon de commande d’Impression du Quai {0}', s('inc.?','inc?','other')),
 ]),
]
assert len({r['text'] for _,rows in SERIES for r in rows}) == 40
assert all(len(rows)==10 for _,rows in SERIES)
