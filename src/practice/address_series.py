"""Quatre séries originales d’adressage pour le C11.
Les renvois donnent les pages imprimées du Modulo; le corrigé identifie les
conventions du cours quand le manuel décrit aussi d’autres présentations.
"""
from .number_series import row

RULES = {
    'civic_text': (1, '247-248', 'Dans une phrase, écris le numéro d’immeuble en chiffres. Mets une virgule entre le numéro et le nom de la voie.'),
    'civic_block': (1, '247-249', 'Dans le bloc postal du C11, ne mets pas de virgule entre le numéro d’immeuble et la voie. Le Modulo montre aussi d’autres façons de présenter un bloc postal.'),
    'civic_number': (1, '247-248 et 258', 'Le numéro sert à reconnaître l’immeuble, pas à compter une quantité. Garde ses chiffres ensemble, sans espaces.'),
    'civic_letter': (1, '249', 'Si une lettre fait partie du numéro d’immeuble, colle-la aux chiffres.'),
    'street': (2, '178 et 248', 'Dans une phrase, le mot qui indique le type de voie reste généralement en minuscule quand il est avant le nom. Le nom de la voie garde sa majuscule.'),
    'ordinal': (2, '178 et 248', 'Un ordinal indique un rang, comme 8ᵉ. Si le type de voie vient après ce nombre, il prend une majuscule. Une espace insécable garde 8ᵉ et Avenue ensemble dans le C11.'),
    'cardinal': (3, '167-168 et 249', 'Si nord, sud, est ou ouest fait partie du nom officiel de la voie, garde sa majuscule et sa place dans le nom. Pour une simple direction, garde la minuscule.'),
    'unit_text': (4, '249-250', 'Dans une phrase, place l’appartement ou le bureau après la voie, précédé d’une virgule. N’utilise pas le signe # à la place du mot.'),
    'unit_block': (4, '249-250', 'Dans le modèle compact du C11, place le numéro d’appartement ou de bureau avant le numéro d’immeuble, avec un trait d’union entre eux. N’ajoute pas app. ni bureau devant. Le Modulo montre aussi des unités écrites au long.'),
    'province': (5, '248-249', 'Dans ce cours, écris (Québec) au long, avec l’accent et les parenthèses. N’écris pas QC.'),
    'demi': (5, '248-249', 'Le manuel prévoit un blanc de deux espaces avant le code postal. Dans InDesign, le C11 utilise un seul demi-cadratin, un blanc de largeur fixe. La recherche GREP qui réduit les doubles espaces ne change pas ce caractère.'),
    'postal_inner': (5, '248', 'Mets une espace insécable entre les deux groupes de trois caractères du code postal. Ne mets pas de trait d’union.'),
    'postal_case': (5, '248', 'Les lettres du code postal sont des capitales, même si le reste de l’adresse contient aussi des minuscules.'),
    'block': (6, '248-249', 'Sur l’enveloppe du C11, écris d’abord le nom de la personne ou de l’organisme qui reçoit le courrier. Place ensuite le numéro et la voie, puis la municipalité, la province et le code postal. Aligne les lignes à gauche.'),
}


def s(good, alternate, rule, good_at_start=False, choice_labels=None):
    assert good != alternate and rule in RULES
    fields = {'choices': [good, alternate], 'start': 0 if good_at_start else 1, 'rule': rule}
    if choice_labels:
        assert len(choice_labels) == 2
        fields['choice_labels'] = choice_labels
    return fields


SERIES = [
 ('Les repères dans un texte courant', [
    row('Dans le courriel, l’adresse du studio est {0}.', s('25, rue des Érables', '25 rue des Érables', 'civic_text')),
    row('Sur le carton d’invitation, écris que le vernissage a lieu au {0}.', s('406, boulevard des Découvreurs', '406 boulevard des Découvreurs', 'civic_text')),
    row('Le centre culturel vient d’ouvrir au {0}.', s('12670, rue des Ateliers', '12 670, rue des Ateliers', 'civic_number')),
    row('La notice donne rendez-vous au {0}.', s('150A, avenue des Pins', '150 A, avenue des Pins', 'civic_letter')),
    row('Le réparateur est installé {0}, tout près de la gare.', s('rue des Hirondelles', 'Rue des Hirondelles', 'street')),
    row('Le nouveau parcours longe l’{0} avant de traverser le parc.', s('avenue des Mélèzes', 'avenue des mélèzes', 'street')),
    row('La navette s’arrête sur la {0}.', s('8ᵉ Avenue', '8ᵉ avenue', 'ordinal')),
    row('La carte indique que le nom officiel est {0}.', s('rue des Érables Est', 'rue des Érables est', 'cardinal')),
    row('La rencontre a lieu au {0}, au rez-de-chaussée.', s('38, chemin de la Rivière', '38 chemin de la Rivière', 'civic_text', True)),
    row('Le kiosque d’information donne sur la {0}.', s('6ᵉ Avenue', '6ᵉavenue', 'ordinal', True)),
 ]),
 ('Les unités et le bloc postal', [
    row('Dans le texte du dépliant, envoie le formulaire au 43, rue des Charmes{0}.', s(', bureau 4', ' bureau 4', 'unit_text')),
    row('Dans la phrase, inscris le point de collecte au 90, avenue des Navigateurs{0}.', s(', app. 7', ', #7', 'unit_text')),
    row('Sur l’enveloppe du C11, compose pour le local 4 du 150, rue des Bateliers : {0}.', s('4-150 RUE DES BATELIERS', '150-4 RUE DES BATELIERS', 'unit_block')),
    row('Sur l’enveloppe du C11, écris l’adresse du local 2 au 75, avenue des Tulipes : {0}.', s('2-75 AVENUE DES TULIPES', 'APP. 2-75 AVENUE DES TULIPES', 'unit_block')),
    row('Compare le courriel, qui donne {0}, et le bloc postal du C11, qui indique {1}.', s('18, rue de la Verrerie', '18 rue de la Verrerie', 'civic_text'), s('18 RUE DE LA VERRERIE', '18, RUE DE LA VERRERIE', 'civic_block')),
    row('Pour annoncer la tournée dans un texte, indique {0}; sur l’étiquette C11, compose {1}.', s('1590B, chemin des Dunes', '1590 B, chemin des Dunes', 'civic_letter'), s('1590B CHEMIN DES DUNES', '1590B, CHEMIN DES DUNES', 'civic_block')),
    row('Le document indique le local 3 par {0} dans la phrase et {1} sur l’enveloppe C11.', s('65, rue des Cyprès, bureau 3', '65, rue des Cyprès #3', 'unit_text'), s('3-65 RUE DES CYPRÈS', '3 65 RUE DES CYPRÈS', 'unit_block')),
    row('Pour porter le colis à l’appartement 7, utilise {0} sur la ligne de la voie du bloc postal C11.', s('7-32 RUE DES MIMOSAS', '32-7 RUE DES MIMOSAS', 'unit_block')),
    row('Au dos de la carte, la phrase donne le lieu de livraison : {0}.', s('78, rue des Violettes, app. 9', '78, rue des Violettes app. 9', 'unit_text', True)),
    row('Pour la livraison à l’unité 5 du 216, rue des Lanternes, le bloc postal C11 indique {0}.', s('5-216 RUE DES LANTERNES', '216-5 RUE DES LANTERNES', 'unit_block', True)),
 ]),
 ('La province et le code postal', [
    row('Le dernier rang de l’étiquette C11 commence par LAVAL {0}, suivi du code.', s('(Québec)', 'QC', 'province')),
    row('L’étiquette C11 pour Québec porte {0} sur la ligne de la voie. Sa dernière ligne commence par QUÉBEC {1}.', s('63 RUE DES FORGES', '63, RUE DES FORGES', 'civic_block'), s('(Québec)', 'Québec', 'province')),
    row('Sur l’étiquette imprimée, regarde comment la province est séparée du code dans {0}.', s('(Québec) H7N 1A1', '(Québec)H7N 1A1', 'demi')),
    row('Le code postal de l’étiquette témoin se lit {0}.', s('H2X 1T3', 'H2X-1T3', 'postal_inner')),
    row('Le code postal du centre d’exposition se lit {0} sur l’enveloppe.', s('G1R 2K3', 'G1R2K3', 'postal_inner')),
    row('Le bloc témoin indique {0} pour la voie et {1} pour le code postal.', s('710 RUE DES MARÉES', '710, RUE DES MARÉES', 'civic_block'), s('J4K 2P7', 'j4k 2p7', 'postal_case')),
    row('Dans le spécimen, corrige séparément la province, {0}, et les lettres du code postal, {1}.', s('(Québec)', 'QC', 'province'), s('H8P 2N3', 'h8p 2n3', 'postal_case')),
    row('Dans le bloc postal imprimé, contrôle le blanc avant le code dans {0}, puis la séparation du code {1} sur l’étiquette suivante.', s('(Québec) J6E 3K2', '(Québec)J6E 3K2', 'demi'), s('J6E 3K2', 'J6E-3K2', 'postal_inner')),
    row('La dernière ligne de l’étiquette imprimée se lit {0}.', s('LONGUEUIL (Québec) J4H 2L7', 'LONGUEUIL (Québec)J4H 2L7', 'demi', True)),
    row('En relisant le bloc destiné à l’imprimeur, tu vois le code {0}.', s('G6V 3P7', 'g6v 3p7', 'postal_case', True)),
 ]),
 ('Une dernière lecture avant impression', [
    row('Le texte du journal envoie les lecteurs au {0}; la ligne de la voie sur l’enveloppe C11 indique {1}.', s('340B, rue des Artisans', '340 B, rue des Artisans', 'civic_letter'), s('340B RUE DES ARTISANS', '340B, RUE DES ARTISANS', 'civic_block')),
    row('La librairie se trouve au {0}, sur la voie dont le nom officiel est {1}.', s('13500, avenue des Pionniers Ouest', '13 500, avenue des Pionniers Ouest', 'civic_number'), s('avenue des Pionniers Ouest', 'avenue des Pionniers ouest', 'cardinal')),
    row('Dans la brochure, écris le lieu {0}; dans le bloc postal du C11, place la ligne {1} après la voie.', s('8ᵉ Avenue', '8ᵉAvenue', 'ordinal'), s('MONTRÉAL (Québec) H2T 3L4', 'MONTRÉAL QC H2T 3L4', 'province')),
    row('Pour l’unité 8 du 92, rue des Bruants, le carton donne {0}; l’étiquette C11, elle, porte {1}.', s('92, rue des Bruants, app. 8', '92, rue des Bruants #8', 'unit_text'), s('8-92 RUE DES BRUANTS', 'APP. 8-92 RUE DES BRUANTS', 'unit_block')),
    row('Lis la dernière ligne du bloc imprimé, {0}, puis le code de l’étiquette de retour, {1}.', s('LÉVIS (Québec) G6W 2S4', 'LÉVIS (Québec)G6W 2S4', 'demi'), s('G1K 3P6', 'G1K-3P6', 'postal_inner')),
    row('Sur l’enveloppe, place {0}, puis la voie et la ligne de la municipalité.', s('le destinataire en haut', 'la province en haut', 'block')),
    row('Le plan identifie la voie {0}, mais la flèche du plan indique seulement {1}.', s('rue des Cèdres Nord', 'rue des Cèdres nord', 'cardinal'), s('une direction vers le nord', 'une direction vers le Nord', 'cardinal')),
    row('L’étiquette de retour C11 a pour voie {0} et pour dernière ligne {1}.', s('520 RUE DES PAPETIERS', '520, RUE DES PAPETIERS', 'civic_block'), s('SHERBROOKE (Québec) J1H 2M4', 'SHERBROOKE (Québec) j1h 2m4', 'postal_case')),
    row('Le guide indique que le lieu se trouve au {0}, près du passage piéton.', s('4210C, boulevard des Églantiers', '4 210 C, boulevard des Églantiers', 'civic_number', True)),
    row('Sur le bloc d’expédition C11, la voie est {0} : le livreur se rend au local 6 du 272.', s('6-272 RUE DES CORMORANS', '272-6 RUE DES CORMORANS', 'unit_block', True)),
 ]),
]

assert len({r['text'] for _, rows in SERIES for r in rows}) == 40
assert all(len(rows) == 10 for _, rows in SERIES)
