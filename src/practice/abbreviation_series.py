"""Original practice for Abréviations. References are the printed Modulo pages."""
from .number_series import row

RULES = {
    'cut': (1, '118', 'Quand tu retranches la fin du mot, le point marque la coupure.'),
    'end': (1, '118', 'Si tu gardes la dernière lettre du mot après avoir retranché des lettres à l’intérieur, n’ajoute pas de point.'),
    'single': (1, '118', 'Une abréviation comme M. ne conserve que la première lettre; le point marque ce qui a été retranché.'),
    'pages': (3, '119', 'Pour une page ou plusieurs pages, écris p., puis lie-le au numéro de page avec une espace insécable.'),
    'number': (3, '118', 'Dans l’abréviation de numéro, le o est en exposant. Comme c’est la dernière lettre du mot, il n’y a pas de point.'),
    'numbers': (3, '118', 'Dans l’abréviation de numéros, le o et le s final sont en exposant. Il n’y a pas de point.'),
    'final': (4, '119', 'À la fin d’une phrase déclarative, le point de l’abréviation sert aussi de point final. N’en tape pas un deuxième.'),
    'other': (4, '119', 'Le point de l’abréviation reste en place devant la virgule ou le point d’interrogation exigé par la phrase.'),
    'etc': (4, '118-119 et 133', 'Et cetera s’abrège etc. Dans une énumération en cours de phrase, une virgule précède l’abréviation.'),
    'sigle': (5, '120', 'Dans les sigles de cet exercice, garde les initiales en capitales sans point entre elles.'),
    'unit': (6, '121', 'Le symbole d’unité est invariable et ne prend pas de point abréviatif. Lie-le à la valeur par une espace insécable.'),
    'volt': (6, '121', 'La casse fait partie du symbole : le volt s’écrit V, en capitale.'),
    'temp': (6, '253', 'Pour une température, une espace insécable sépare le nombre du bloc °C. En revanche, pour un angle comme 30°, le degré se colle au nombre.'),
    'angle': (6, '253', 'Pour un angle, le symbole ° se colle au nombre.'),
    'example': (1, '120', 'Par exemple s’abrège p. ex. Une espace insécable garde les deux éléments ensemble.'),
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
