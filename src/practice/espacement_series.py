"""C11: four original spacing series; Modulo references use printed pages."""
from .number_series import row

RULES = {
    'after_comma': (1, '234', 'Colle la virgule au mot qui précède, puis laisse une espace sécable.'),
    'sentence': (1, '234', 'Après un point, mets une seule espace sécable si une phrase commence sur la même ligne.'),
    'unit': (2, '235', 'L’espace insécable évite de séparer la valeur et son symbole d’unité en fin de ligne.'),
    'name': (2, '240', 'L’espace insécable garde le titre de civilité abrégé et le nom sur la même ligne.'),
    'quotes_web': (2, '233-234', 'Protège les deux extrémités de la citation. Sur le Web dans le cours, utilise une espace insécable de largeur normale à l’intérieur de chaque guillemet. Le tableau imprimé du Modulo emploie la fine insécable.'),
    'colon_web': (2, '234', 'Devant le deux-points, garde une espace insécable. Dans ces exemples Web, elle est de largeur normale; dans le tableau imprimé, le Modulo montre une fine insécable.'),
    'colon_print': (2, '234', 'Le devis choisit la fine, comme dans le tableau du Modulo. Pour le cours, une insécable de largeur normale est aussi possible si on la garde partout dans le document.'),
    'symbol_fine': (3, '235', 'Dans ce contexte imprimé, applique la fine insécable indiquée dans le devis avant le symbole. Ne sépare pas le nombre de son symbole.'),
    'high_web': (4, '234', 'Sur le Web dans le cours, on colle le signe au mot. Le tableau imprimé du Modulo montre plutôt une fine insécable. N’utilise pas d’espace sécable avant ce signe.'),
    'high_print': (4, '234', 'Pour ce travail imprimé dans InDesign, mets une fine insécable avant ce signe, comme dans le tableau imprimé du Modulo.'),
    'decimal': (5, '234', 'Une virgule décimale est collée aux chiffres des deux côtés.'),
    'apostrophe': (5, '234', 'L’apostrophe d’élision se colle aux caractères qui l’entourent.'),
    'paren': (5, '234-235', 'Ne mets pas d’espace à l’intérieur des parenthèses. Si une virgule suit la parenthèse fermante, colle-la à la parenthèse.'),
    'time': (5, '235', 'Dans l’heure affichée au format numérique, le deux-points se colle aux chiffres des deux côtés.'),
    'url': (5, '233 et 235', 'Ne mets pas d’espace dans une adresse Web, notamment autour du deux-points et des barres obliques.'),
    'incise': (7, '218-219 et 234', 'Dans le cours, mets une espace avant le tiret cadratin d’incise en texte courant. Le Modulo décrit aussi d’autres usages du tiret dans ces pages.'),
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
 ('Tenir ensemble sur une ligne', [
    row('La structure temporaire supporte une charge de {0}.', s('35'+N+'kg','35 kg','unit',labels=normal)),
    row('La restauratrice demande une bande de {0}.', s('12'+N+'cm','12 cm','unit',labels=normal)),
    row('Le coursier doit remettre l’enveloppe à {0}.', s('M.'+N+'Harel','M. Harel','name',labels=normal)),
    row('Sur le site, le formulaire indique {0} le numéro du dossier.', s('ceci'+N+': inscris','ceci : inscris','colon_web',labels=normal)),
    row('Dans le devis imprimé, l’étiquette porte un prix de {0}.', s('8,75'+F+'$','8,75 $','symbol_fine',labels=fine)),
    row('Le technicien installe une caméra à {0} du sol, loin de la {1} vérifie le cadrage.', s('2'+N+'m','2 m','unit',labels=normal),s('source de chaleur, puis','source de chaleur , puis','after_comma')),
    row('Sur la page Web, l’enseignante écrit {0} «'+N+'Reviens demain.'+N+'»', s('ceci'+N+':','ceci :','colon_web',labels=normal)),
    row('L’heure d’ouverture du kiosque s’affiche à l’écran : {0}.', s('08:30','08 : 30','time')),
    row('La bobine de fil pèse {0} sur la balance.', s('5'+N+'kg','5 kg','unit',True,normal)),
    row('L’adresse affichée est {0} dans la brochure.', s('https://exemple.ca','https ://exemple.ca','url',True)),
 ]),
 ('Le support change la règle', [
    row('Sur la carte imprimée dans InDesign, on lit : La salle est {0} Le café ferme à dix-sept heures.', s('ouverte'+F+'!','ouverte!','high_print',labels=('Fine insécable avant !','Aucune espace avant !'))),
    row('Sur le site, le formulaire demande : As-tu confirmé ton {0}', s('inscription?','inscription ?','high_web',labels=('Aucune espace avant ?','Espace sécable avant ?'))),
    row('Sur le dépliant imprimé dans InDesign : Le billet est {0} attends près de la rampe.', s('prêt'+F+';','prêt;','high_print',labels=('Fine insécable avant ;','Aucune espace avant ;'))),
    row('Sur le site, la régie annonce : Le son est {0} la projection peut commencer.', s('réglé;','réglé ;','high_web',labels=('Aucune espace avant ;','Espace sécable avant ;'))),
    row('Dans ce dépliant imprimé, le devis demande la fine avant le deux-points : {0} puis {1}', s('Départ'+F+': galerie nord','Départ'+N+': galerie nord','colon_print',labels=fine_vs_nb), s('retour'+F+': sortie principale.','retour'+N+': sortie principale.','colon_print',labels=fine_vs_nb)),
    row('Dans une affiche imprimée, la fine est demandée avant les symboles. Le tarif tombe à {0} avec un rabais de {1}.', s('23'+F+'$','23 $','symbol_fine',labels=fine),s('15'+F+'%','15 %','symbol_fine',labels=fine)),
    row('Sur le site, la technicienne écrit {0} {1}', s('ceci'+N+':','ceci :','colon_web',labels=normal),s('«'+N+'Essai réussi.'+N+'»','«Essai réussi.»','quotes_web')),
    row('Sur l’affiche imprimée dans InDesign, la consigne demande : Où est le {0} Près de l’entrée.', s('vestiaire'+F+'?','vestiaire?','high_print',labels=('Fine insécable avant ?','Aucune espace avant ?'))),
    row('Sur le site, le studio confirme : À demain dans le {0}', s('hall!','hall !','high_web',True,('Aucune espace avant !','Espace sécable avant !'))),
    row('Dans le métro, le panneau numérique indiquait {0} au moment du départ.', s('17:42','17 : 42','time',True)),
 ]),
 ('Relire plusieurs détails', [
    row('L’astronome prévoit une {0} sera fixée à {1} du sol {2}', s('observation. La caméra','observation.  La caméra','sentence'),s('2,5'+N+'m','2, 5'+N+'m','decimal'),s('(sur un trépied).','( sur un trépied ).','paren')),
    row('Sur le site du théâtre, on lit {0} {1} Le guichet reste ouvert jusqu’à {2}.', s('ceci'+N+':','ceci :','colon_web',labels=normal),s('«'+N+'Place libre!'+N+'»','«Place libre!»','quotes_web'),s('20:45','20 : 45','time')),
    row('Pour le carton imprimé dans InDesign, on lit : Tu nous suis au {0} Apporte un câble de {1} et {2} fixation du panneau.', s('vestiaire'+F+'?','vestiaire?','high_print',labels=('Fine insécable avant ?','Aucune espace avant ?')),s('6'+N+'m','6 m','unit',labels=normal),s('une vis, puis vérifie la','une vis , puis vérifie la','after_comma')),
    row('Le rapport comporte une précision. Le banc {0} porte une {1} cadre.', s('principal '+D+' encore en chantier '+D,'principal'+D+' encore en chantier '+D,'incise'),s('étiquette près de l’angle du','étiquette près de l’ angle du','apostrophe')),
    row('Le devis imprimé pour {0} demande une espace fine avant le symbole monétaire. Le plan coûte {1}.', s('M.'+N+'Dumas','M. Dumas','name',labels=normal),s('4'+F+'$','4 $','symbol_fine',labels=fine)),
    row('La fiche décrit trois échantillons {0} indique la largeur du dernier : {1}.', s('(dont un en verre), puis','(dont un en verre) , puis','paren'),s('8,5'+N+'cm','8, 5'+N+'cm','decimal')),
    row('Dans l’infolettre du site, le comité écrit {0} avant d’annoncer que la {1} commence bientôt.', s('«'+N+'Bienvenue!'+N+'»','«Bienvenue!»','quotes_web'),s('séance (sur inscription)','séance ( sur inscription )','paren')),
    row('La billetterie bascule vers {0} à {1}, avant la représentation.', s('https://exemple.ca','https ://exemple.ca','url'),s('18:15','18 : 15','time')),
    row('Sur la table, le coffret rouge contient une masse de {0}.', s('4'+N+'kg','4 kg','unit',True,normal)),
    row('Sur le site, le comité demande : Tu seras dans la {0}', s('grande salle?','grande salle ?','high_web',True,('Aucune espace avant ?','Espace sécable avant ?'))),
 ]),
]
assert len({r['text'] for _, rows in SERIES for r in rows}) == 40
assert all(len(rows) == 10 for _, rows in SERIES)
