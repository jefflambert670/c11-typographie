"""Original C11 practice. References are printed pages, not PDF indices."""
RULES = {
    'little': (1, '247', 'Dans un texte courant, le C11 écrit normalement les nombres de 1 à 10 en lettres. Le manuel présente ce seuil comme une convention possible.'),
    'start': (3, '252-253', 'Au début d’une phrase, écris le nombre en lettres ou reformule la phrase pour déplacer le nombre.'),
    'groups': (4, '257-258', 'Dans une quantité, sépare les chiffres par tranches de trois, à partir de la virgule.'),
    'id': (5, '258', 'Un numéro sert de repère : ne sépare pas ses chiffres par tranches.'),
    'year': (12, '258', 'Une année s’écrit d’un seul bloc : ne sépare pas ses chiffres par tranches.'),
    'price': (6, '257-258', 'En français, la virgule sépare les décimales. Le symbole du dollar suit le montant, lié par une espace insécable.'),
    'hours': (10, '250-252', 'En texte courant, écris l’heure avec h en minuscule et lie le nombre d’heures au h.'),
    'date': (10, '118 et 251', 'Le premier jour du mois s’écrit avec un ordinal. Les autres jours s’écrivent en chiffres sans exposant.'),
    'unit': (11, '120-121', 'Écris le nombre en chiffres devant le symbole et lie-les par une espace insécable. Le symbole ne prend pas de s au pluriel.'),
    'percent': (11, '256', 'Dans ces exemples chiffrés, une espace insécable lie le nombre au symbole %.'),
    'temp': (11, '253', 'En degrés Celsius, ° et C restent ensemble. Une espace insécable sépare le nombre de °C.'),
    'angle': (11, '253', 'Pour un angle, le symbole ° se colle au nombre.'),
}

def slot(good, alternate, rule, good_at_start=False):
    assert good != alternate and rule in RULES
    return {'choices': [good, alternate], 'start': 0 if good_at_start else 1, 'rule': rule}

def row(text, *parts):
    import re
    assert [int(n) for n in re.findall(r'\{(\d+)\}', text)] == list(range(len(parts)))
    return {'text': text, 'parts': list(parts)}

s = slot
SERIES = [
 ('Les repères de base', [
    row('Le cinéma de quartier a rouvert en {0}.', s('2012','2 012','year')),
    row('L’équipe prépare {0} maquettes pour le client.', s('six','6','little')),
    row('La réserve abrite {0} photographies.', s('16 300','16300','groups')),
    row('La liste des matériaux figure à la page {0}.', s('1024','1 024','id')),
    row('L’atelier ferme à {0} le vendredi.', s('17 h','17h','hours')),
    row('Le sac de farine pèse {0}.', s('5 kg','5 kgs','unit')),
    row('Ce laissez-passer coûte {0}.', s('14,50 $','14.50 $','price')),
    row('La dernière navette part à {0}.', s('21 h','21h','hours')),
    row('Le pavillon date de {0}.', s('1976','1 976','year',True)),
    row('Le dossier {0} contient les plans de la salle.', s('2208','2 208','id',True)),
 ]),
 ('Les chiffres en contexte', [
    row('Le musée a reçu {0} personnes en {1}.', s('28 400','28400','groups'), s('2024','2 024','year')),
    row('Le rabais de {0} fait passer le prix à {1}.', s('20 %','20%','percent'), s('16,80 $','$16.80','price')),
    row('La sortie publique est prévue le {0}.', s('1ᵉʳ juin','1 juin','date')),
    row('Le service technique a réservé le local {0}.', s('1406','1 406','id')),
    row('L’abri garde le matériel à {0} pendant la nuit.', s('12 °C','12°C','temp')),
    row('Le support pivote de {0} pour diriger la lumière.', s('45°','45 °','angle')),
    row('La bibliothèque ouvre à {0} le samedi.', s('10 h','10h','hours',True)),
    row('{0} bénévoles ont monté les kiosques avant l’ouverture.', s('Trente-deux','32','start')),
    row('Pour le montage, apporte une bobine de {0}.', s('4 m','4 ms','unit')),
    row('Le concert de {0} a lancé la programmation extérieure.', s('2018','2 018','year',True)),
 ]),
 ('La révision cumulative', [
    row('Le studio a tiré {0} cartes; le bon de commande porte le numéro {1}.', s('14 650','14650','groups'), s('3152','3 152','id')),
    row('{0} exposants ont confirmé leur présence pour le {1}.', s('Vingt-sept','27','start'), s('1ᵉʳ octobre','1 octobre','date')),
    row('La température du local est de {0}; incline le réflecteur à {1}.', s('18 °C','18 ° C','temp'), s('30°','30 °','angle')),
    row('En {0}, le théâtre a réduit ses tarifs de {1}.', s('2025','2 025','year'), s('15 %','15%','percent')),
    row('Le livre illustré coûte {0} au comptoir.', s('29,95 $','29.95 $','price')),
    row('Le groupe a repéré {0} erreurs sur les épreuves.', s('sept','7','little')),
    row('Le colis contient des rouleaux de {0}.', s('8 m','8 ms','unit',True)),
    row('La séance de lecture commence à {0}.', s('18 h','18h','hours')),
    row('L’archive compte {0} images, conservées depuis {1}.', s('41 800','41800','groups'), s('2008','2 008','year')),
    row('L’infolettre annonce la réouverture pour le {0}.', s('14 mai','14ᵉ mai','date',True)),
 ]),
 ('La dernière relecture', [
    row('En {0}, la coopérative a vendu {1} entrées à {2} chacune.', s('2023','2 023','year'), s('12 400','12400','groups'), s('8,75 $','8.75 $','price')),
    row('{0} photographes ont travaillé à {1} du sol sur une plateforme inclinée de {2}.', s('Quatorze','14','start'), s('3 m','3 ms','unit'), s('15°','15 °','angle')),
    row('Le devis numéro {0} prévoit un rabais de {1}, valable jusqu’au {2}.', s('2305','2 305','id'), s('12 %','12%','percent'), s('1ᵉʳ juillet','1 juillet','date')),
    row('La serre ouvre à {0}; à l’intérieur, on maintient {1}.', s('9 h','9h','hours'), s('22 °C','22°C','temp')),
    row('Les techniciens ont imprimé {0} panneaux pour le festival d’hiver.', s('huit','8','little')),
    row('La réserve municipale conserve {0} cartes anciennes depuis {1}.', s('32 750','32750','groups'), s('1996','1 996','year')),
    row('Pour la charpente, commande du bois d’une longueur de {0}.', s('6 m','6 ms','unit',True)),
    row('Le tarif de groupe baisse à {0} pour la représentation du {1}.', s('19,25 $','19.25 $','price'), s('12 août','12ᵉ août','date')),
    row('Le rapport de {0} décrit le dossier {1}.', s('2021','2 021','year',True), s('1984','1 984','id',True)),
    row('Le réseau annonce un gain de {0} à la suite du remplacement des éclairages.', s('8 %','8%','percent')),
 ]),
]
assert len({r['text'] for _,rows in SERIES for r in rows}) == 40
assert all(len(rows)==10 for _,rows in SERIES)
