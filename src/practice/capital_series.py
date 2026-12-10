"""Original C11 capital practice in four progressively mixed series."""
from .number_series import row

RULES = {
    'ministry': (1, '160-161', 'Dans le nom complet d’un ministère canadien, ministère reste en minuscule; le nom qui le distingue prend la capitale.'),
    'short': (1, '160-161', 'Le Ministère peut reprendre un ministère déjà nommé et clairement identifiable. Avec notre ou votre, écris ministère en minuscule.'),
    'org': (1, '154-155', 'Dans la dénomination officielle de cet organisme, le premier mot du nom prend une capitale. Une mention générique garde la minuscule.'),
    'title': (2, '172-173', 'Dans ces titres, mets une capitale au premier mot et aux noms propres. N’en ajoute pas à un nom commun qui suit.'),
    'day': (3, '250-251', 'Dans une date ou au milieu d’une phrase, le jour et le mois restent en minuscules. Au début d’une phrase, la première lettre prend la capitale.'),
    'street': (4, '174-175', 'En texte courant, le mot qui indique le type de voie reste généralement en minuscule. Le nom distinctif garde sa capitale.'),
    'avenue': (4, '174-175 et 248', 'Quand le type de voie suit un ordinal qui identifie la voie, il prend une capitale. Garde l’ordinal et le mot ensemble.'),
    'direction': (4, '167-168', 'Un point cardinal reste en minuscule pour une direction. Il prend une capitale s’il fait partie du nom officiel de la voie.'),
    'job': (5, '173-174', 'Quand tu parles de la personne, écris sa fonction en minuscule. Dans une formule d’appel, la fonction prend une capitale.'),
    'people': (6, '166-167', 'Le nom d’une personne désignée par son origine prend une capitale; l’adjectif qui décrit une personne ou une chose garde la minuscule.'),
    'holiday': (7, '157-159', 'Le nom distinctif d’une fête prend la capitale. Dans jour de l’An, le mot jour reste en minuscule.'),
    'accents': (8, '144', 'Mettre un mot en capitales ne fait pas disparaître ses accents, son tréma ni sa cédille.'),
    'place': (9, '174-175', 'Dans ce nom de lieu, le mot lac ou mont désigne le type de lieu et reste en minuscule. Le nom distinctif prend la capitale.'),
}

def s(good, alternate, rule, good_at_start=False, italic=False):
    assert good != alternate and rule in RULES
    part = {'choices': [good, alternate], 'start': 0 if good_at_start else 1, 'rule': rule}
    if italic:
        part['italic'] = True
    return part

SERIES = [
 ('Reconnaître le rôle du mot', [
    row('L’équipe ouvre la galerie le {0} matin.', s('vendredi','Vendredi','day')),
    row('La {0} a validé le plan d’installation.', s('directrice','Directrice','job')),
    row('Un {0} est venu présenter son projet à la classe.', s('Montréalais','montréalais','people')),
    row('Une équipe {0} a fabriqué les présentoirs.', s('montréalaise','Montréalaise','people')),
    row('Le camion attend devant la salle, {0}.', s('rue des Tilleuls','Rue des tilleuls','street')),
    row('Le périple continue vers le {0} après la halte.', s('nord','Nord','direction')),
    row('Sur la maquette, le panneau d’accueil porte le titre {0}.', s('ENTRÉE','ENTREE','accents')),
    row('La nouvelle carte est publiée pour {0}.', s('Noël','noël','holiday')),
    row('{0}, l’équipe termine le montage.', s('Mercredi','mercredi','day',True)),
    row('Le sentier longe le {0}.', s('lac Saint-Louis','Lac saint-louis','place',True)),
 ]),
 ('Le nom officiel et le contexte', [
    row('Le courrier est adressé au {0}.', s('ministère de la Justice','Ministère de la justice','ministry')),
    row('Le ministère de la Culture et des Communications a reçu la demande. La réponse du {0} suivra demain.', s('Ministère','MINISTÈRE','short',True)),
    row('Il a écrit au ministère de la Justice. Notre {0} fera le suivi lundi.', s('ministère','Ministère','short')),
    row('La demande part à {0}.', s('Bibliothèque et Archives nationales du Québec','Bibliothèque et archives Nationales du Québec','org')),
    row('Le club de lecture présente le roman fictif {0}.', s('Le ciel de Montréal','Le Ciel de Montréal','title',italic=True)),
    row('L’atelier se trouve au {0} et ouvre en {1}.', s('9, 8ᵉ Avenue','9, 8ᵉ avenue','avenue'), s('juin','Juin','day')),
    row('Dans sa lettre, Thomas écrit : « {0}, je vous présente notre projet. »', s('Madame la Directrice','Madame la directrice','job')),
    row('Le client précise que le nom officiel sur la carte est {0}.', s('rue du Parc Est','rue du Parc est','direction')),
    row('Le club organise un concours pour les {0}.', s('Gaspésiens','gaspésiens','people',True)),
    row('Le dépliant annonce une pause pour le {0}.', s('jour de l’An','Jour de l’an','holiday')),
 ]),
 ('Une relecture cumulative', [
    row('La {0} rencontrera les artistes le {1} après le montage.', s('directrice','Directrice','job'), s('jeudi','Jeudi','day')),
    row('Le {0} appuie la création du film fictif {1}.', s('ministère de la Culture et des Communications','Ministère de la Culture et des Communications','ministry'), s('Un été à Québec','Un Été à Québec','title',italic=True)),
    row('La rampe donne sur la {0}; une flèche oriente le public vers l’{1}.', s('10ᵉ Avenue','10ᵉ avenue','avenue'), s('est','Est','direction')),
    row('Une {0} présente le portfolio que son équipe {1} a préparé.', s('Lavalloise','lavalloise','people'), s('lavalloise','Lavalloise','people')),
    row('La rencontre se tient en {0}, au pavillon du {1}.', s('avril','Avril','day'), s('lac des Sables','Lac des sables','place')),
    row('Le carton publié par {0} a été revu.', s('Bibliothèque et Archives nationales du Québec','Bibliothèque et Archives Nationales du Québec','org',True)),
    row('La bannière annonçant {0} portera la mention {1}.', s('Noël','noël','holiday'), s('ACCÈS LIBRE','ACCES LIBRE','accents')),
    row('Notre {0} a livré les affiches à temps.', s('directrice','Directrice','job')),
    row('Le public peut suivre la {0} jusqu’au stationnement.', s('rue des Érables','Rue des érables','street')),
    row('Le premier kiosque ouvre dès {0} matin.', s('lundi','Lundi','day',True)),
 ]),
 ('Prête à partir à l’impression', [
    row('Le {0} reçoit la {1} de l’école le {2}.', s('ministère de la Justice','Ministère de la justice','ministry'), s('directrice','Directrice','job'), s('mardi','Mardi','day')),
    row('Sur l’affiche, le film fictif {0} est annoncé pour {1} à l’adresse {2}.', s('La lumière du port','La Lumière du port','title',italic=True), s('décembre','Décembre','day'), s('12, 8ᵉ Avenue','12, 8ᵉ avenue','avenue')),
    row('L’artiste {0} photographie le {1}; le soleil se couche à l’{2}.', s('montréalaise','Montréalaise','people'), s('lac Saint-Louis','Lac saint-louis','place'), s('ouest','Ouest','direction')),
    row('L’équipe annonce un congé pour le {0}; l’affiche portera la mention {1}.', s('jour de l’An','Jour de l’an','holiday'), s('FERMÉ','FERME','accents')),
    row('Le dossier nomme le ministère de la Justice. Le devis sera revu par le {0}.', s('Ministère','MINISTÈRE','short')),
    row('Sur l’enveloppe, la mention {0} distingue la destinataire du service du courrier.', s('Madame la Directrice','Madame la directrice','job')),
    row('La troupe joue la pièce fictive {0} en {1}.', s('Les bateaux de papier','Les Bateaux de papier','title',italic=True), s('octobre','Octobre','day',True)),
    row('Le carton mentionne le {0} et l’organisme {1}.', s('ministère de la Santé et des Services sociaux','Ministère de la Santé et des Services Sociaux','ministry'), s('Bibliothèque et Archives nationales du Québec','Bibliothèque et archives nationales du Québec','org')),
    row('La visite commence le {0}, du côté {1} du bâtiment.', s('vendredi','Vendredi','day',True), s('sud','Sud','direction',True)),
    row('Au retour, dirige-toi vers la {0}.', s('rue des Érables','Rue des érables','street',True)),
 ]),
]
assert len({r['text'] for _, rows in SERIES for r in rows}) == 40
assert all(len(rows) == 10 for _, rows in SERIES)
