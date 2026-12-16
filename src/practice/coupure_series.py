"""Exemples en contexte. ⏎ matérialise la fin de ligne, sans caractère imprimé."""
from .number_series import row

RULES = {
    'join': (1, '236', 'Ce mot s’écrit en un seul bloc. Enlève l’espace placée par erreur à l’intérieur : ce n’est pas une coupure de fin de ligne.'),
    'syllable': (2, '237-239', 'Si tu dois couper ce mot, choisis une séparation permise entre les syllabes. Ne laisse pas une lettre seule. Garde des parties assez longues pour que le mot se lise facilement.'),
    'apostrophe': (2, '239', 'Dans cet exemple, ne coupe pas le mot juste avant ou juste après l’apostrophe.'),
    'compound': (2, '238', 'Ce mot composé a déjà un trait d’union. Si tu dois le couper en fin de ligne, utilise ce trait sans en ajouter un autre.'),
    'short': (3, '238-239', 'Garde ce mot court entier. La coupure laisserait des parties trop petites.'),
    'sigle': (3, '240', 'Ne sépare pas les lettres d’un sigle ou d’une abréviation. Si le groupe ne tient pas, fais-le passer entier à l’autre ligne.'),
    'unit': (4, '240', 'Garde le nombre et le symbole d’unité sur la même ligne. Utilise une espace insécable au lieu de forcer un saut entre les deux.'),
    'title': (4, '240', 'Une espace insécable garde le titre abrégé ou l’initiale avec le nom. Ils ne doivent pas être séparés en fin de ligne.'),
    'abbr': (4, '240', 'Garde l’abréviation et le numéro qu’elle annonce sur la même ligne, avec une espace insécable entre eux.'),
    'number': (4, '240', 'Ne coupe pas un nombre entre ses groupes de chiffres ou dans ses décimales. Au besoin, fais passer le nombre entier à l’autre ligne.'),
    'hour': (4, '240', 'Garde les éléments de l’heure sur la même ligne. Utilise des espaces insécables entre les nombres et le symbole.'),
    'up': ('report', None, 'La ligne du dessus a de la place pour le symbole. Fais-le remonter et recopie le signe dans la marge de sa ligne de départ. Avec une autre mise en page, tout le groupe pourrait plutôt descendre.'),
    'down': ('report', None, 'La ligne du dessus est pleine. Fais descendre le premier élément avec le second sur la ligne suivante. Recopie le signe dans la marge de la ligne de départ.'),
    'optional': (5, '237', 'Un tiret conditionnel apparaît seulement si le mot est coupé à cet endroit. Un trait d’union ordinaire resterait visible même après un changement de mise en page.'),
}

def s(correct, alternate, rule, good_at_start=False):
    assert correct != alternate and rule in RULES
    return {'choices': [correct, alternate], 'start': int(not good_at_start), 'rule': rule}

SERIES = [
    ('Mots coupés ou séparés', [
        row('À l’accueil, le visiteur cherche son {0} dans son sac.', s('portefeuille','porte feuille','join')),
        row('Le jury attend les prix près du {0} d’étage.', s('plan','pl- ⏎ an','short')),
        row('La {0} révisée entrera en production vendredi.', s('typogra- ⏎ phie','t- ⏎ ypographie','syllable')),
        row('Près de l’entrée du studio, l’assistante installe un {0}.', s('portemanteau','porte manteau','join')),
        row('Le responsable a laissé un {0} dans la cuisine de l’atelier.', s('tire- ⏎ bouchon','tire-- ⏎ bouchon','compound')),
        row('Le formulaire indique que l’{0} ouvrira vendredi.', s('atelier','- ⏎ atelier','apostrophe')),
        row('Le comité soutient les {0} de la région.', s('PME','P- ⏎ ME','sigle')),
        row('Le régisseur demande de tenir un {0} prêt à l’accueil.', s('lot','l- ⏎ ot','short')),
        row('La maquettiste compare un {0} aux autres formats.', s('trip- ⏎ tyque','t- ⏎ riptyque','syllable',True)),
        row('La photo du vernissage a fait le {0} du quartier.', s('tour','t- ⏎ our','short',True)),
    ]),
    ('Les groupes qui restent ensemble', [
        row('La caisse de transport pèse {0}.', s('24 kg','24 ⏎ kg','unit')),
        row('Pour régler la presse, ouvre le guide à la {0}.', s('p. 18','p. ⏎ 18','abbr')),
        row('La caisse isotherme maintient les échantillons à {0}.', s('8 °C','8 ⏎ °C','unit')),
        row('La visite de la réserve débute à {0}.', s('14 h 30','14 h ⏎ 30','hour')),
        row('Le tirage annoncé de {0} exemplaires est confirmé.', s('12 500','12 ⏎ 500','number')),
        row('La technicienne règle la température à {0} et place la boîte à {1} du mur.', s('19 °C','19 ⏎ °C','unit'), s('3 m','3 ⏎ m','unit')),
        row('La consigne au bas du bon désigne la {0}.', s('fig. 7','fig. ⏎ 7','abbr')),
        row('Sur le carton d’archives, le portrait est attribué à {0}.', s('J. Tremblay','J. ⏎ Tremblay','title')),
        row('Le car quitte la gare à {0} même le samedi.', s('9 h 15','9 ⏎ h 15','hour',True)),
        row('L’entrepreneur confirme qu’il a loué la salle {0}.', s('nᵒ 3','nᵒ ⏎ 3','abbr',True)),
    ]),
    ('Choisir quoi déplacer', [
        row('La première ligne est pleine et la suivante a de la place : {0} du site à pied.', s('Le dépôt est à ⏎ 2 km','Le dépôt est à 2 ⏎ km','down')),
        row('Il reste de la place en haut de cette épreuve : {0} une heure.', s('La projection commence à 16 h ⏎ et dure','La projection commence à 16 ⏎ h et dure','up')),
        row('Le paragraphe tient après recomposition : {0} une caisse de {1}.', s('Mme Bélanger ⏎ attend','Mme ⏎ Bélanger attend','title'), s('4 kg','4 ⏎ kg','unit')),
        row('La colonne étroite impose une césure : cette {0} doit rester lisible.', s('atmo- ⏎ sphère','a- ⏎ tmosphère','syllable')),
        row('L’illustratrice revoit le {0} du cahier et le {1} sous le dessin.', s('sommaire','som maire','join'), s('mot','m- ⏎ ot','short')),
        row('La ligne du bas a assez de place : {0} en annexe.', s('Consulte la ⏎ p. 24','Consulte la p. ⏎ 24','down')),
        row('L’étiquette du meuble indique {0} et la note précise {1}.', s('78,45 $','78, ⏎ 45 $','number'), s('taxes comprises','ta xes comprises','join')),
        row('Dans cette légende étroite, le nom reste entier : l’œuvre est signée {0}.', s('A. Morin','A. ⏎ Morin','title')),
        row('Le groupe passe à la ligne suivante : {0} de toile.', s('La couturière réserve ⏎ 3 m','La couturière réserve 3 ⏎ m','unit',True)),
        row('La remarque « {0} » indique que la coupure disparaîtra si le mot tient.', s('trait d’union conditionnel','trait d’union tapé dans le mot','optional',True)),
    ]),
    ('Relire une épreuve prête à composer', [
        row('La responsable de la {0} remet à {1} une boîte de {2}.', s('biblio- ⏎ thèque','b- ⏎ ibliothèque','syllable'), s('M. Côté','M. ⏎ Côté','title'), s('4 kg','4 ⏎ kg','unit')),
        row('Le catalogue remis à {0} annonce {1} visites et indique la {2}.', s('Mme Rousseau','Mme ⏎ Rousseau','title'), s('27 540','27 ⏎ 540','number'), s('fig. 22','fig. ⏎ 22','abbr')),
        row('L’{0} du soir commence à {1} et permet de présenter les {2} locales.', s('animation','- ⏎ animation','apostrophe'), s('19 h 45','19 ⏎ h 45','hour'), s('PME','P- ⏎ ME','sigle')),
        row('La facture indique {0} et le schéma renvoie à la {1}.', s('125,75 $','125, ⏎ 75 $','number'), s('p. 34','p. ⏎ 34','abbr')),
        row('L’adjoint prépare le {0} qui donne accès au {1}.', s('passe- ⏎ partout','passe-- ⏎ partout','compound'), s('hall','ha- ⏎ ll','short')),
        row('Le carton destiné à {0} rappelle l’ouverture à {1}.', s('D. Lavoie','D. ⏎ Lavoie','title'), s('7 h 30','7 h ⏎ 30','hour')),
        row('Le dossier comporte une {0} des couleurs et un croquis du {1}.', s('comparaison','compara ison','join'), s('sol','s- ⏎ ol','short')),
        row('Le devis précise qu’il faudra {0} de câble avant {1}.', s('25 m','25 ⏎ m','unit'), s('11 h','11 ⏎ h','hour')),
        row('Le technicien consulte la {0} pendant que le client patiente.', s('p. 42','p. ⏎ 42','abbr',True)),
        row('Le tirage de {0} affiches sera livré par lots.', s('31 200','31 ⏎ 200','number',True)),
    ]),
]
assert len({r['text'] for _, rows in SERIES for r in rows}) == 40
assert all(len(rows) == 10 for _, rows in SERIES)
