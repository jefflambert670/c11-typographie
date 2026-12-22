"""C11: four original spacing series; Modulo references use printed pages."""
from .number_series import row

RULES = {
    'after_comma': (1, '234', 'Colle la virgule au mot qui la précède. Mets ensuite une espace sécable, le blanc habituel entre les mots.'),
    'sentence': (1, '234', 'Si une nouvelle phrase suit le point, mets une seule espace sécable après ce point.'),
    'unit': (2, '235', 'Une espace insécable garde le nombre et son symbole d’unité sur la même ligne.'),
    'name': (2, '240', 'Une espace insécable garde le titre abrégé, comme M., et le nom sur la même ligne.'),
    'quotes_web': (2, '233-234', 'À l’intérieur des guillemets français, mets une espace insécable après le guillemet ouvrant et avant le guillemet fermant. Sur le Web dans ce cours, elle est de largeur normale. Le tableau imprimé du Modulo utilise la fine.'),
    'colon_web': (2, '234', 'Avant le deux-points, mets une espace insécable. Dans ces exemples Web, elle est de largeur normale. Le tableau imprimé du Modulo utilise une fine.'),
    'colon_print': (2, '234', 'Les consignes de ce travail demandent une fine, comme le tableau du Modulo. Dans le cours, une insécable de largeur normale est aussi acceptée si tu utilises la même partout dans le document.'),
    'symbol_fine': (3, '235', 'Pour ce document imprimé, mets la fine insécable demandée avant le symbole. Le nombre et le symbole doivent rester ensemble.'),
    'high_web': (4, '234', 'Sur le Web dans ce cours, colle ce signe au mot. Le tableau imprimé du Modulo utilise une fine insécable. Ne mets pas d’espace sécable avant le signe.'),
    'high_print': (4, '234', 'Pour ce travail, applique la convention DIV pour l’imprimé. Mets une fine insécable avant ce signe.'),
    'decimal': (5, '234', 'La virgule qui sépare les décimales se colle aux chiffres avant et après elle.'),
    'apostrophe': (5, '234', 'L’apostrophe qui remplace des lettres, comme dans l’école, se colle aux caractères de chaque côté.'),
    'paren': (5, '234-235', 'Ne mets pas d’espace juste à l’intérieur des parenthèses. Si une virgule suit la parenthèse fermante, colle-la à cette parenthèse.'),
    'time': (5, '235', 'Dans une heure écrite au format numérique, colle le deux-points aux chiffres de chaque côté.'),
    'url': (5, '233 et 235', 'Une adresse Web ne contient pas d’espaces, même autour du deux-points ou des barres obliques.'),
    'incise': (7, '218-219 et 234', 'Dans cette phrase, ajoute l’espace ordinaire qui manque avant le premier tiret. Le texte continue après l’incise, et les autres espaces sont déjà en place. Vérifie le contexte chaque fois que tu rencontres un tiret.'),
}

N = '\u00a0'
F = '\u202f'
D = '\u2014'

def s(good, bad, rule, good_at_start=False, labels=None):
    assert good != bad and rule in RULES
    part = {'choices': [good, bad], 'start': 0 if good_at_start else 1, 'rule': rule}
    if labels:
        part['choice_labels'] = list(labels)
    return part

normal = ('Espace insécable de largeur normale', 'Espace sécable')
fine = ('Espace fine insécable', 'Espace sécable')
fine_vs_nb = ('Espace fine insécable', 'Espace insécable de largeur normale')
single = ('Une seule espace', 'Deux espaces')

SERIES = [
 ('Relire les blancs autour des signes', [
    row('La géologue compare des échantillons de {0} avant de rédiger son rapport.', s('granite, de schiste','granite , de schiste','after_comma')),
    row('Le laboratoire a terminé ses {0} résultats seront présentés mardi.', s('analyses. Les','analyses.  Les','sentence')),
    row('Le conseil a reporté les travaux {0} au prochain printemps.', s('(sauf urgence)','( sauf urgence )','paren')),
    row('Le compte rendu cite trois métiers : {0} et lithographe.', s('relieur, éditeur','relieur,éditeur','after_comma')),
    row('Le carton est {0} le transporter.', s('sec. On peut','sec.On peut','sentence')),
    row('Notre table est près de {0} du musée.', s('l’entrée','l’ entrée','apostrophe')),
    row('Cette plaque transparente mesure {0} de large.', s('4,5'+N+'cm','4, 5'+N+'cm','decimal')),
    row('Dépose les documents {0} remets la clé au service.', s('(dossier vert), puis','(dossier vert) , puis','paren')),
    row('Avant la randonnée, la guide vérifie {0} et la météo locale.', s('l’itinéraire','l’ itinéraire','apostrophe',True)),
    row('Inscris le nom de {0} de reprendre le montage.', s('l’artiste avant','l’ artiste avant','apostrophe',True)),
 ]),
 ('Repérer les blancs manquants ou superflus', [
    row('La caisse de transport pèse {0}.', s('24'+N+'kg','24kg','unit',True)),
    row('La restauratrice demande une bande de {0}.', s('12'+N+'cm','12cm','unit')),
    row('Le coursier doit remettre l’enveloppe à {0}.', s('M.'+N+'Harel','M.Harel','name')),
    row('Sur le site, le formulaire indique {0} le numéro du dossier.', s('ceci'+N+': inscris','ceci: inscris','colon_web')),
    row('Dans le devis imprimé, l’étiquette porte un prix de {0}.', s('8,75'+F+'$','8,75$','symbol_fine')),
    row('Le technicien installe une caméra à {0} du sol, loin de la {1} vérifie le cadrage.', s('2'+N+'m','2-m','unit'),s('source de chaleur, puis','source de chaleur , puis','after_comma')),
    row('Sur la page Web, l’enseignante écrit {0} «'+N+'Reviens demain.'+N+'»', s('ceci'+N+':','ceci:','colon_web')),
    row('L’heure d’ouverture du kiosque s’affiche à l’écran : {0}.', s('08:30','08 : 30','time')),
    row('La bobine de fil pèse {0} sur la balance.', s('5'+N+'kg','5 kg','unit',True,normal)),
    row('L’adresse affichée est {0} dans la brochure.', s('https://exemple.ca','https ://exemple.ca','url',True)),
 ]),
 ('Le support change la règle', [
    row('Sur la carte imprimée dans InDesign, on lit : La salle est {0} Le café ferme à dix-sept heures.', s('ouverte'+F+'!','ouverte!','high_print',labels=('Fine insécable avant !','Aucune espace avant !'))),
    row('Sur le site, le formulaire demande : As-tu confirmé ton {0}', s('inscription?','inscription ?','high_web',labels=('Aucune espace avant ?','Espace sécable avant ?'))),
    row('Sur le dépliant imprimé dans InDesign : Le billet est {0} attends près de la rampe.', s('prêt'+F+';','prêt;','high_print',labels=('Fine insécable avant ;','Aucune espace avant ;'))),
    row('Sur le site, la régie annonce : Le son est {0} la projection peut commencer.', s('réglé;','réglé ;','high_web',labels=('Aucune espace avant ;','Espace sécable avant ;'))),
    row('Dans ce dépliant imprimé, le devis demande la fine avant le deux-points : {0} puis {1}', s('Départ'+F+': galerie nord','Départ: galerie nord','colon_print'), s('retour'+F+': sortie principale.','retour: sortie principale.','colon_print')),
    row('Dans une affiche imprimée, la fine est demandée avant les symboles. Le tarif tombe à {0} avec un rabais de {1}.', s('23'+F+'$','23$','symbol_fine'),s('15'+F+'%','15%','symbol_fine')),
    row('Sur le site, la technicienne écrit {0} {1}', s('ceci'+N+':','ceci:','colon_web'),s('«'+N+'Essai réussi.'+N+'»','«Essai réussi.»','quotes_web')),
    row('Sur l’affiche imprimée dans InDesign, la consigne demande : Où est le {0} Près de l’entrée.', s('vestiaire'+F+'?','vestiaire?','high_print',labels=('Fine insécable avant ?','Aucune espace avant ?'))),
    row('Sur le site, le studio confirme : À demain dans le {0}', s('hall!','hall !','high_web',True,('Aucune espace avant !','Espace sécable avant !'))),
    row('Dans le métro, le panneau numérique indiquait {0} au moment du départ.', s('17:42','17 : 42','time',True)),
 ]),
 ('Relire plusieurs détails', [
    row('L’astronome prévoit une {0} sera fixée à {1} du sol {2}', s('observation. La caméra','observation.  La caméra','sentence'),s('2,5'+N+'m','2, 5'+N+'m','decimal'),s('(sur un trépied).','( sur un trépied ).','paren')),
    row('Sur le site du théâtre, on lit {0} {1} Le guichet reste ouvert jusqu’à {2}.', s('ceci'+N+':','ceci:','colon_web'),s('«'+N+'Place libre!'+N+'»','«Place libre!»','quotes_web'),s('20:45','20 : 45','time')),
    row('Pour le carton imprimé dans InDesign, on lit : Tu nous suis au {0} Apporte un câble de {1} et {2} fixation du panneau.', s('vestiaire'+F+'?','vestiaire?','high_print',labels=('Fine insécable avant ?','Aucune espace avant ?')),s('6'+N+'m','6m','unit'),s('une vis, puis vérifie la','une vis , puis vérifie la','after_comma')),
    row('Le rapport comporte une précision. Le banc {0} porte une {1} cadre.', s('principal '+D+' encore en chantier '+D,'principal'+D+' encore en chantier '+D,'incise'),s('étiquette près de l’angle du','étiquette près de l’ angle du','apostrophe')),
    row('Le devis imprimé pour {0} demande une espace fine avant le symbole monétaire. Le plan coûte {1}.', s('M.'+N+'Dumas','M.Dumas','name'),s('4'+F+'$','4$','symbol_fine')),
    row('La fiche décrit trois échantillons {0} indique la largeur du dernier : {1}.', s('(dont un en verre), puis','(dont un en verre) , puis','paren'),s('8,5'+N+'cm','8, 5'+N+'cm','decimal')),
    row('Dans l’infolettre du site, le comité écrit {0} avant d’annoncer que la {1} commence bientôt.', s('«'+N+'Bienvenue!'+N+'»','«Bienvenue!»','quotes_web'),s('séance (sur inscription)','séance ( sur inscription )','paren')),
    row('La billetterie bascule vers {0} à {1}, avant la représentation.', s('https://exemple.ca','https ://exemple.ca','url'),s('18:15','18 : 15','time')),
    row('Sur la table, le coffret rouge contient une masse de {0}.', s('4'+N+'kg','4 kg','unit',True,normal)),
    row('Sur le site, le comité demande : Tu seras dans la {0}', s('grande salle?','grande salle ?','high_web',True,('Aucune espace avant ?','Espace sécable avant ?'))),
 ]),
]
assert len({r['text'] for _, rows in SERIES for r in rows}) == 40
assert all(len(rows) == 10 for _, rows in SERIES)
