"""Original, student-facing C11 exercises. A proof target uses text or left|right."""
def q(prompt, options, answer, why):
    return [prompt, options, answer, why]
def row(text, kind=None, target=None, why=''):
    return [text, kind, target, why]
def pair(labels, rows):
    return {'labels': labels, 'rows': rows}

LESSONS = {
'espacements': {
 'base':[
 q('Le personneld’accueil remet un plan à chaque visiteur. Quelle espace manque entre personnel et d’accueil ?', ['Sécable','Insécable'],0,'Il manque le blanc habituel entre personnel et d’accueil. Ajoute une espace sécable.'),
 q('Le balcon surplombe la rivière de 8m. Quelle espace lie 8 et m ?', ['Sécable','Insécable'],1,'Le nombre et le symbole de l’unité doivent rester sur la même ligne.'),
 q('Pour l’annonce imprimée, le théâtre offre un rabais de 20%. Le devis demande un blanc étroit avant %. Quelle espace choisis-tu ?', ['Fine insécable','Sécable','Aucune'],0,'La fine insécable est un petit blanc. Elle garde le nombre et le symbole sur la même ligne.'),
 q('Si le spectacle est annulé , les billets seront remboursés. Que fais-tu avant la virgule ?', ['Joindre','Ajouter une espace'],0,'La virgule se colle au mot qui précède.')],
 'middle_title':'Ajouter, joindre ou laisser ?',
 'middle':pair(['Ajouter une espace sécable','Joindre','Ne rien changer'],[
  ['Après la répétition, la régisseuse vérifieles micros et les haut-parleurs.',0,'Vérifie et les sont deux mots : ajoute une espace entre les deux.'],
  ['Dans son parcours sonore , l’artiste mêle des bruits de rue et des voix.',1,'Il n’y a pas d’espace avant la virgule.'],
  ['À la fin de la rencontre, les familles pourront poser leurs questions.',2,'La virgule est collée au mot qui la précède et suivie d’une espace.']]),
 'advanced':[
 q('Sur l’affiche imprimée du festival, le symbole % se retrouve seul au début d’une ligne. Une espace sécable le sépare du nombre. Le devis demande un blanc étroit. Que fais-tu?', ['Remplacer l’espace sécable par une fine insécable','Forcer un retour avant le symbole'],0,'La fine garde le nombre et le symbole ensemble sans imposer un retour.'),
 q('Un cartel indique la largeur d’une sculpture, mais cm tombe seul à la ligne. Que fais-tu ?', ['Garder l’espace sécable','Mettre une espace insécable'],1,'Si la ligne est trop courte, la mesure entière passe à la suivante.'),
 q('Une affiche imprimée invite les passants à entrer : « Venez découvrir le marché de nuit! » Que mets-tu avant le point d’exclamation dans InDesign ?', ['Rien','Une fine insécable'],1,'Pour les travaux imprimés du cours, la convention DIV demande une fine insécable avant le point d’exclamation, le point d’interrogation et le point-virgule.'),
 q('La dernière diapo demande « Qui souhaite prendre la parole? » Ton logiciel ne permet pas la fine. Que mets-tu avant le point d’interrogation ?', ['Rien','Une espace sécable'],0,'Colle le point d’interrogation au mot. Une espace sécable peut rejeter le signe à la ligne suivante.'),
 q('Sur la page d’un refuge, tu écris « La promenade est ouverte; la terrasse est fermée. » Que mets-tu avant le point-virgule ?', ['Une fine insécable','Rien'],1,'Dans ce cours, on colle le point-virgule au mot sur le Web.'),
 q('Dans un dépliant, certains deux-points sont précédés d’une fine insécable, d’autres d’une insécable de largeur normale. Que fais-tu ?', ['Je garde le mélange','J’uniformise avec l’une ou l’autre'],1,'Les deux espaces sont acceptées, mais garde la même devant les deux-points du document.')],
 'proof_intro':'Tu relis le programme imprimé d’une exposition. Le devis suit la convention DIV pour l’imprimé. Il demande une fine insécable avant % et avant les signes ;, ? et !. Annote seulement les écarts visibles.',
 'proof':[
 row('Samedi, la galerieouvrira ses portes dès le début de l’après-midi.','space','galerie|ouvrira','Ajoute une espace sécable entre galerie et ouvrira.'),
 row('Une projection de 4m de large occupe le mur du fond.','nbsp','4|m','Ajoute une insécable entre 4 et m.'),
 row('Les abonnés profitent d’un rabais de 15% à la billetterie.','fine','15|%','Le devis demande une fine insécable avant %.'),
 row('Après la visite , une médiatrice répondra aux questions du public.','join','visite| ,','Retire l’espace avant la virgule avec le signe joindre.'),
 row('Tu veux entendre les histoires derrière les portraits?','fine','portraits|?','Le devis demande une fine insécable avant le point d’interrogation.'),
 row('Le projecteur de secours pèse 24 kg.',why='Le nombre et son unité sont sur la même ligne et le blanc paraît normal. Sur papier, rien ne justifie une annotation.')],
 'detail':{
  'regle-1':['« La bibliothèquerouvre bientôt » devient « La bibliothèque rouvre bientôt ». Une espace déjà correcte ne reçoit aucun signe.'],
  'regle-2':['Dans « Suspends l’enseigne à 2 m du sol », m reste avec 2. Dans « L’entrée coûte 9 $ CA », garde aussi CA avec le symbole.'],
  'regle-3':['Compare le prix d’une visite guidée : « 19 $ » et « 19 $ ». Les deux blancs lient le montant au symbole, mais la fine est plus étroite. Suis le devis.'],
  'regle-4':['Compare « As-tu réservé ta place ? » en mise en page pour l’impression et « As-tu réservé ta place? » sur le Web ou dans un logiciel sans fine.'],
  'regle-5':['Dans « La visite (sur réservation), prévue samedi, dure une heure », la virgule se colle à la parenthèse fermante. L’espace sécable vient après la virgule.'],
  'regle-6':['Dans « Les invitésentrent par le vestibule », pose le signe entre le s d’invités et le e d’entrent, puis indique le type d’espace dans la marge.'],
  'regle-7':['Distingue un tiret qui ouvre une réplique et un tiret d’incise au milieu d’un paragraphe : la convention enseignée ici vise le second.']}},
'coupures': {
 'base':[
 q('Quel cas est une césure ?', ['ma- / quette','8 / cm'],0,'Une césure coupe un mot. 8 et cm sont deux éléments liés.'),
 q('Quel groupe doit rester ensemble ?', ['30 kg','plie la feuille'],0,'Un nombre et son unité restent ensemble.'),
 q('L’épreuve contient « ma quette ». Quel signe utilises-tu ?', ['Joindre','Sur la ligne suivante'],0,'Joindre enlève l’espace fautive à l’intérieur du mot.'),
 q('Quel mot peut tenir sur deux lignes sans changer son orthographe ?', ['com- / position','com / position'],0,'Le trait de césure indique que le mot continue sur la ligne suivante.')],
 'middle_title':'Classe les coupures',
 'middle':pair(['Césure d’un mot','Groupe mal coupé','Saut acceptable'],[
  ['com- / position',0,'Le mot est coupé à un endroit possible.'],
  ['12 / h 15',1,'L’heure entière doit rester ensemble.'],
  ['Prépare / la maquette.',2,'La coupure tombe entre deux mots indépendants.']]),
 'advanced':[
 q('Un mot ne doit jamais se couper dans InDesign. Où mets-tu le tiret conditionnel ?', ['Au début du mot','Au milieu du mot'],0,'Juste avant la première lettre, le tiret conditionnel empêche la césure.'),
 q('On demande de remonter km, mais 30 km ne tient pas sur la ligne du haut. Que fais-tu ?', ['Laisser km seul','Faire passer 30 km ensemble'],1,'L’infographe suit l’annotation si possible. Sinon, il garde le groupe ensemble.')],
 'proof_intro':'Tu relis le guide d’un festival de randonnée. Quand deux éléments doivent rester ensemble, ramène le groupe sur celle des deux lignes où il y a le plus de place. Une même ligne de l’épreuve peut s’afficher sur plusieurs rangées à l’écran : fie-toi à sa marge.',
 'proof':[
 row('Le parcours du festival fait 12',why='Ici, la ligne peut accueillir km. Pose le signe de report sur la ligne où se trouve km.'),
 row('km et longe le fleuve jusqu’à l’ancien quai.','prev','km','Fais remonter km pour le garder avec 12 sur la ligne la moins chargée.'),
 row('Pour repérer les points d’eau et les aires de repos, consultez la p.','next','p.','Fais descendre p. pour le garder avec 18 sur la ligne la moins chargée.'),
 row('18, où figure la carte.',why='Le report s’annote sur la ligne où se trouve p., juste au-dessus.'),
 row('Le bali sage est revu chaque matin. Les béné-','join','bali| sage','Joins bali et sage : balisage est un seul mot. La césure béné-voles, elle, est correcte.'),
 row('voles répondent aux questions près du point de départ.',why='Ne change rien : voles termine le mot bénévoles, coupé correctement à la fin de la ligne précédente.')],
 'detail':{
  'regle-1':['« Ma quette » au milieu d’une ligne n’est pas une césure : aucun changement de ligne ne justifie l’espace.'],
  'regle-2':['Compare « com- / position », une césure qui peut se lire, et « a- / romate », qui laisse une seule lettre avant le trait.'],
  'regle-3':['Garde un sigle comme PME en un seul bloc. Ne le coupe pas en « PM- / E ».'],
  'regle-4':['Dans 14 h 05, mets une espace insécable entre 14 et h, puis entre h et 05. Si le groupe ne tient pas, fais-le passer entier à l’autre ligne.'],
  'report':['Le groupe « 30 km » peut remonter ou descendre selon la place disponible. Le signe demande un déplacement; il ne donne pas une commande d’InDesign.'],
  'regle-5':['Avant « photogravure », un tiret conditionnel interdit la césure. Entre « photo » et « gravure », il propose un point de coupure.']}},
'nombres':{
 'base':[
 q('Tu annonces une quantité dans un texte courant. Quelle forme convient ?', ['Il reste 8 maquettes.','Il reste huit maquettes.'],1,'Dans le cours, on écrit en lettres les nombres de un à dix en texte courant.'),
 q('Le carton pèse huit kilogrammes. Comment écrire la mesure ?', ['8 kg','huit kg','8kg'],0,'Avec un symbole d’unité, écris le nombre en chiffres et lie-le au symbole.'),
 q('Quel prix est bien composé ?', ['$12.50','12,50 $','12.50 $'],1,'La virgule marque les décimales et le symbole suit le montant.'),
 q('Quelle forme convient dans une date ?', ['4 septembre 2026','4 septembre 26'],0,'Écris l’année au complet.')],
 'middle_title':'À quoi sert le nombre ?',
 'middle':pair(['Une quantité','Un identifiant','Une année'],[
  ['12 500 exemplaires',0,'On compte des exemplaires; les chiffres de la quantité sont groupés.'],
  ['Dossier 12500',1,'Le numéro désigne un dossier; on ne groupe pas ses chiffres.'],
  ['En 2026',2,'On écrit les quatre chiffres de l’année ensemble.']]),
 'advanced':[
 q('Deux ateliers tirent entre six et douze affiches. Quelle forme facilite la comparaison ?', ['de six à 12 affiches','de 6 à 12 affiches'],1,'Les chiffres facilitent la comparaison. Tu peux aussi écrire les deux nombres en lettres, comme dans « de six à douze affiches ».'),
 q('La fiche indique une rotation et une température. Quelle ligne est juste ?', ['Tourner de 90°. Conserver à 20 °C.','Tourner de 90 °. Conserver à 20°C.'],0,'Le degré d’angle se colle au nombre. On sépare °C du nombre par une insécable.'),
 q('Quel passage respecte les dates et les titres ?', ['Le 1ᵉʳ juin, le roman paraît.','Le 1 juin, le roman paraît.'],0,'Pour le premier jour, écris 1ᵉʳ, avec les lettres surélevées. Pour les autres jours, écris le nombre seul.')],
 'proof_intro':'Le devis d’impression demande une fine insécable avant les symboles % et $.',
 'proof':[
 row('Le carton pèse 8kg.','nbsp','8|kg','Insère une insécable entre 8 et kg.'),
 row('Le devis prévoit 15% de perte.','fine','15|%','Insère la fine insécable avant % selon le devis d’impression.'),
 row('Le gabarit tourne de 90 °.','join','90| °','Retire l’espace avant le degré d’angle.'),
 row('Le tirage coûte 25,50 $.',why='Le montant est lisible, la virgule et le blanc sont à leur place et le symbole reste avec le prix. Rien à annoter sur papier.')],
 'detail':{
 'regle-1':['« Sept épreuves » dans une phrase, mais « 7 cm » si on donne une mesure avec son symbole.'],
 'regle-2':['Dans « 8 à 13 affiches », ce sont les valeurs qu’on compare. Dans « huit affiches et 13 ateliers », les deux quantités ne décrivent pas la même chose.'],
 'regle-3':['Transforme « 15 personnes ont signé » en « Au total, 15 personnes ont signé » si tu tiens à garder les chiffres.'],
 'regle-4':['Dans 12 500,432 567, compte les chiffres par trois à partir de la virgule, dans chaque direction. La virgule sépare les décimales, pas les milliers.'],
 'regle-5':['Dans « 12 500 exemplaires », on compte des objets. Dans « le dossier 12500 », on reconnaît un dossier. C’est pourquoi on ne sépare pas les chiffres de la même façon.'],
 'regle-6':['Dans « Le test coûte 24 $. », le point de la phrase se colle au symbole.'],
 'regle-7':['Dans « un budget de 3 millions de dollars », écris le mot millions au long. Tu peux écrire seulement « 3 millions » si le texte précise déjà la monnaie utilisée.'],
 'regle-8':['Le blanc se place entre 12 et k$, jamais entre k et $. Dans un texte courant, préfère « 12 000 $ ».'],
 'regle-9':['Dans « Louis XIV », garde les chiffres romains en grandes capitales. Pour le siècle, le cours demande les petites capitales, puis le e en exposant.'],
 'regle-10':['Compare « le 1ᵉʳ juin 2026 » et « le 2 juin 2026 » : seul le premier jour est ordinal.'],
 'regle-11':['90° représente un angle, 20 °C une température. Le signe ° est collé à C, mais le groupe °C ne se colle pas au nombre.'],
 'regle-12':['Dans « le rapport 2025-2026 », écris les deux années au complet.']}},
'abreviations':{
 'base':[
 q('Quelle abréviation de page est correcte ?', ['p. 7','p 7'],0,'Le point indique que la fin du mot a été retranchée.'),
 q('Quel symbole est correct dans une étiquette ?', ['5 kgs','5 kg.','5 kg'],2,'Sur cette étiquette, le symbole kg ne prend ni point ni s.'),
 q('Quel titre convient devant le nom de maître Lavoie ?', ['Mᵉ Lavoie','Mᵉ. Lavoie'],0,'On garde le e, la dernière lettre de maître. On ne met donc pas de point après cette abréviation.'),
 q('Quelle forme du sigle est juste ?', ['Pme','PME'],1,'Dans cet exemple, on écrit les initiales en capitales.'),
 q('Dans l’aide-mémoire, quelle forme abrégée convient pour « figure » ?', ['fig','fig.'],1,'Il manque la fin du mot. Le point marque cette coupure.'),
 q('Quel repère vas-tu écrire sur le plan de salle ?', ['Sortie nᵒ. 4','Sortie nᵒ 4'],1,'Le o de numéro est écrit plus petit et surélevé. Puisqu’on garde la dernière lettre du mot, on n’ajoute pas de point.'),
 q('Quel courriel garde les deux signes nécessaires ?', ['Le devis a-t-il été approuvé par Atelier du Canal inc.?','Le devis a-t-il été approuvé par Atelier du Canal inc?'],0,'Le point appartient à l’abréviation inc. Le point d’interrogation appartient à la phrase : garde les deux.')],
 'middle_title':'Associe la forme à son sens',
 'middle':pair(['Page','Minute','Petite et moyenne entreprise'],[
  ['p.',0,'p. abrège page ou pages, selon le contexte.'],
  ['min',1,'min est un symbole d’unité de temps.'],
  ['PME',2,'PME est formé des initiales du nom.']]),
 'advanced':[
 q('Tu renvoies à deux pages. Quelle forme retient le cours ?', ['Voir p. 8 et 9.','Voir pp. 8 et 9.'],0,'La même abréviation p. sert pour une page ou plusieurs.'),
 q('Quelle phrase est correcte ?', ['Le test dure 15 min.','Le test dure 15 mins.'],0,'Le point ferme la phrase. Le symbole ne change pas au pluriel.'),
 q('Le dépliant renvoie aux kiosques 4 et 5. Quel repère est bien composé ?', ['Kiosques nᵒˢ 4 et 5','Kiosques #4 et #5'],0,'Pour numéros, écris le o et le s en exposant, sans point et sans croisillon.'),
 q('Le cartel indique l’angle du support, puis la température de la salle. Quelle ligne est juste ?', ['45 ° et 18°C','45° et 18 °C'],1,'Pour l’angle, ° se colle au nombre. Pour la température, °C reste en bloc et une espace insécable le lie au nombre.'),
 q('La notice d’un appareil indique sa tension. Quelle forme correspond au symbole du volt ?', ['230 v','230 V'],1,'La majuscule ou la minuscule fait partie du symbole. Écris V pour volt, mais s pour seconde.'),
 q('La consigne se termine par une liste de matériaux. Quelle fin est bien ponctuée ?', ['du carton, du vinyle, etc…','du carton, du vinyle, etc.'],1,'Une virgule précède etc. Son point ferme déjà la phrase; pas de points de suspension.')],
 'proof':[
 row('Voir p.7 pour le détail.','nbsp','p.|7','Lie p. au numéro de page avec une insécable.'),
 row('Le socle de l’exposition supporte une sculpture de 6kg.','nbsp','6|kg','Lie 6 et kg avec une insécable.'),
 row('La plaque indique une alimentation de 24 v.','cap','v','Le symbole du volt est une capitale : V.'),
 row('Le tableau aide les pME.','cap','pME','Mets la première lettre en capitale pour obtenir PME.'),
 row('La séance dure 30 min.',why='Le symbole reste invariable. Le point ferme la phrase.'),
 row('Le projecteur est incliné à 45° vers la scène.',why='Pour un angle, le symbole ° se colle au nombre.')],
 'detail':{
 'regle-1':['Dans appartement → app., on retranche artement. La coupure se fait avant le a, après une consonne; le point remplace la fin supprimée.'],
 'regle-7':['Pour compagnie, conserve le C initial et les lettres finales ie. Le e final reste présent : ne mets pas de point, que les lettres finales soient en exposant ou en bas de casse.'],
 'regle-8':['Dans qqch., le h n’est pas la dernière lettre de chose : le point est nécessaire. Dans qqn, le n final de quelqu’un est conservé : pas de point.'],
 'regle-9':['Pour annoncer plusieurs pages, écris p. 6 et 7. La forme MM. est consacrée pour messieurs, mais elle ne justifie pas pp. pour pages.'],
 'regle-10':['Dans 1ᵉʳ et 1ʳᵉ, les lettres er et re sont en exposant. Le chiffre reste sur la ligne de base.'],
 'regle-11':['Dans 30°, le signe ° remplace degré. Ne le confonds pas avec le o en exposant de nᵒ, qui appartient à l’abréviation de numéro.'],
 'regle-2':['M. Roy signifie Monsieur Roy; Mᵉ Roy signifie Maître Roy. Dans les deux cas, le titre reste lié au nom.'],
 'regle-3':['Compare « plan nᵒ 6 » et « plans nᵒˢ 6 et 7 ». L’abréviation change de forme au pluriel, contrairement à p. dans « p. 18 et 19 ».'],
 'regle-4':['Dans « Du papier, des règles, etc. », le point de etc. sert aussi de point final : ne le double pas.'],
 'regle-5':['Compare GPS, lu lettre par lettre, et REER, qui se prononce comme un mot. Les deux sont des sigles, mais seul REER est aussi un acronyme.'],
 'regle-6':['Dans « Le test dure 15 min. », le point ferme la phrase. Sur une étiquette qui ne contient que « 15 min », il n’y a pas de point.']}},
'capitales':{
 'base':[
 q('Quel jour est écrit correctement ?', ['le lundi','le Lundi'],0,'Un jour de la semaine reste en minuscule.'),
 q('Choisis la bonne forme dans une phrase.', ['La Directrice arrive.','La directrice arrive.'],1,'Quand on parle de la personne, sa fonction reste en minuscule.'),
 q('Où est la capitale dans cette adresse ?', ['rue des Érables','Rue des érables'],0,'Rue reste en minuscule; le nom de la voie prend une capitale.'),
 q('Quel titre garde son accent en capitales ?', ['EPREUVE À CORRIGER','ÉPREUVE À CORRIGER'],1,'Une capitale conserve ses accents.')],
 'middle_title':'Jour, fonction ou voie ?',
 'middle':pair(['Jour','Fonction','Voie'],[
 ['vendredi',0,'Le nom d’un jour reste ordinairement en minuscule.'],
 ['la directrice',1,'Une fonction se compose en minuscule quand on parle de la personne.'],
 ['rue des Érables',2,'Le type de voie reste en minuscule; Érables est le nom distinctif.']]),
 'advanced':[
 q('Tu nommes le ministère dans un texte. Quelle forme choisis-tu ?', ['le Ministère de la Culture et des Communications','le ministère de la Culture et des Communications'],1,'Ministère reste générique; les éléments distinctifs prennent la capitale.'),
 q('Le ministère de la Justice a déjà été nommé. Quelle phrase peut désigner ce ministère précis sans répéter le nom au complet ?', ['Le Ministère publiera la décision lundi.','Notre Ministère publiera la décision lundi.'],0,'Après le nom complet, tu peux écrire le ministère ou le Ministère si le contexte est clair. Avec notre, garde la minuscule : notre ministère.'),
 q('Tu écris directement à la directrice. Quelle formule choisis-tu ?', ['Madame la Directrice,','Madame la directrice,'],0,'Dans la formule d’appel, le titre de fonction prend la capitale.'),
 q('Dans un rapport, tu nommes un organisme. Quelle forme convient ?', ['Bibliothèque et Archives Nationales du Québec','Bibliothèque et Archives nationales du Québec'],1,'Dans ce nom officiel, Bibliothèque, Archives et Québec prennent la capitale; nationales reste en minuscule.'),
 q('Le récit inventé commence par le mot Les. Quelle est la bonne casse du titre ?', ['Les nuits de Québec','Les Nuits de Québec'],0,'Selon la règle générale du cours, on met la capitale au premier mot du titre et au nom propre Québec, pas à nuits.'),
 q('Indique une date au milieu d’une phrase.', ['On livre le Mardi 14 mai.','On livre le mardi 14 mai.'],1,'Les jours et les mois restent en minuscules dans une date au milieu d’une phrase.'),
 q('Écris le nom de la voie dans cette adresse.', ['12, 8ᵉ Avenue','12, 8ᵉ avenue'],0,'Après un ordinal qui sert de nom à la voie, Avenue commence par une capitale.'),
 q('Ici, sud fait partie du nom officiel de la rue. Quelle forme choisis-tu ?', ['rue du Parc Sud','rue du Parc sud'],0,'Le point cardinal prend une capitale quand il fait partie du nom de la voie.'),
 q('Ici, nord indique seulement une direction. Quelle forme choisis-tu ?', ['On roule vers le Nord.','On roule vers le nord.'],1,'Le nom d’une direction s’écrit en minuscule.'),
 q('Tu parles d’une personne originaire de Gaspésie.', ['Une Gaspésienne présente son travail.','Une gaspésienne présente son travail.'],0,'Gaspésienne nomme ici une habitante; le nom prend une capitale.'),
 q('Tu décris une entreprise de Gaspésie.', ['Une entreprise Gaspésienne imprime le dépliant.','Une entreprise gaspésienne imprime le dépliant.'],1,'Gaspésienne décrit ici l’entreprise; l’adjectif reste en minuscule.'),
 q('Quel texte écris-tu sur une affiche des fêtes ?', ['Congé du jour de l’An','Congé du Jour de l’an'],0,'Dans le nom de cette fête, jour reste en minuscule et An prend une capitale.'),
 q('Ce titre est entièrement en capitales. Quelle forme est juste ?', ['CA SE PASSE À L’ATELIER','ÇA SE PASSE À L’ATELIER'],1,'Même en capitales, le Ç garde sa cédille et le À garde son accent.')],
 'proof':[
 row('L’école prépare une exposition.',why='Aucune correction : école et exposition sont des noms communs.'),
 row('L’équipe se réunit le Mardi.','lower','Mardi','Écris mardi avec une minuscule au milieu de la phrase.'),
 row('La Directrice présente le projet.','lower','Directrice','On parle de la directrice : sa fonction reste en minuscule.'),
 row('Le projet reçoit l’appui du Ministère de la Culture et des Communications.','lower','Ministère','Dans ce nom, ministère est le mot générique et garde la minuscule.'),
 row('Le jury invite une gaspésienne.','cap','gaspésienne','Mets une capitale à Gaspésienne : le mot nomme une habitante.'),
 row('Une artiste gaspésienne signe l’affiche.',why='Aucune correction : gaspésienne décrit l’artiste, donc l’adjectif reste en minuscule.'),
 row('Son atelier se trouve rue des érables.','cap','érables','Mets une capitale à Érables, le nom distinctif de la voie.'),
 row('Le public entre par la 8ᵉ avenue.','cap','avenue','Écris 8ᵉ Avenue : le générique prend une capitale après l’ordinal.'),
 row('La salle donne sur le Nord.','lower','Nord','Écris nord avec une minuscule : c’est une direction.'),
 row('Un dessin montre le lac des sables.','cap','sables','Mets une capitale à Sables, le nom distinctif du lac.'),
 row('L’exposition se termine en Juin.','lower','Juin','Écris juin avec une minuscule : c’est un mois au milieu d’une phrase.'),
 row('Vendredi, on range les panneaux.',why='Aucune correction : Vendredi prend la capitale parce qu’il ouvre la phrase.')],
 'detail':{
 'regle-1':['« Le ministère de la Culture et des Communications » donne le nom complet. « Notre ministère » parle du même service sans utiliser son nom complet. Le premier mot garde sa minuscule dans les deux cas.'],
 'regle-2':['Le premier mot du titre prend une majuscule même si c’est un petit mot comme un article. Les mots qui présentent l’œuvre ne font pas partie du titre.'],
 'regle-3':['Compare « On commence vendredi 14\xa0mai » et « Vendredi 14\xa0mai, on commence ». Dans le deuxième exemple, le jour prend une majuscule parce qu’il commence la phrase.'],
 'regle-4':['« 25,\xa0rue des Érables Est » donne le nom d’une voie. « On va vers l’est » indique seulement une direction.'],
 'regle-5':['Dans « Il écrit à la directrice », on parle de la personne. Dans une lettre qui commence par « Madame la Directrice, », on s’adresse à elle.'],
 'regle-6':['« Une Gaspésienne » nomme une personne selon son origine. Dans « une artiste gaspésienne », le deuxième mot donne une information sur l’artiste : il décrit son origine.'],
 'regle-7':['« La Journée mondiale du livre » est le nom officiel d’une activité. « La journée sera longue » ne donne le nom d’aucune activité.'],
 'regle-8':['Dans « ÉPREUVE À RÉVISER », les accents restent visibles même si toutes les lettres sont en capitales.'],
 'regle-9':['Dans « le lac des Sables », le premier mot indique le type de lieu. Le reste du nom permet de reconnaître ce lac parmi les autres.'],
 'regle-10':['« La Lune tourne autour de la Terre » parle d’astronomie. « Le jardin est au clair de lune » est une expression de la vie courante.'],
 'regle-11':['« La Renaissance » nomme une période de l’histoire. « La renaissance du quartier » parle d’un quartier qui reprend vie.'],
 'regle-12':['« La Cour supérieure rend sa décision » nomme un tribunal précis. « Un tribunal rend sa décision » ne dit pas de quel tribunal il s’agit.'],
 'regle-13':['« La Médaille de la bravoure » est le nom officiel d’une distinction. « Une médaille d’or » indique seulement le type de médaille.'],
 'regle-14':['Dans « la chapelle Sixtine », le premier mot indique le type de bâtiment. Le deuxième permet de reconnaître cette chapelle.'],
 'regle-15':['« Un Riopelle figure au catalogue » parle d’une œuvre de l’artiste. « Du cheddar figure au menu » nomme un type de fromage.'],
 'regle-16':['Sous un portrait, vérifie comment le nom complet s’écrit. Par exemple : « Charles de Gaulle », avec la particule en minuscule après le prénom.']}},
'adressage':{
 'base':[
 q('Dans un texte courant, que mets-tu après le numéro ?', ['25, rue des Érables','25 rue des Érables'],0,'Une virgule sépare le numéro d’immeuble de la voie.'),
 q('Quelle forme de province garde-t-on dans le cours ?', ['Laval Québec','Laval (Québec)'],1,'Sur la papeterie du CFPV et dans les exercices du C11, écris (Québec) au long, entre parenthèses.'),
 q('Quel code postal est bien composé ?', ['H7N-1A1','H7N 1A1'],1,'Sépare les deux groupes par une espace insécable, pas un trait d’union.'),
 q('Quelle forme convient quand le nom de la voie commence par un ordinal ?', ['8ᵉ avenue','8ᵉ Avenue'],1,'Avenue prend la capitale et reste sur la même ligne que l’ordinal.')],
 'middle_title':'Remets le bloc d’adresse en ordre',
 'order':{'items':['LAVAL (Québec) H7N 1A1','ATELIER DES RIVES','25 RUE DES ÉRABLES'],'answer':[1,2,0],'why':'Place le destinataire en haut, le numéro et la voie au milieu, puis la ville, la province et le code postal.'},
 'advanced':[
 q('Le bureau est dans le local 4. Quelle ligne suit le modèle du bloc postal du cours ?', ['4-25 RUE DES ÉRABLES','APP. 4-25 RUE DES ÉRABLES'],0,'Si l’unité précède le numéro, le trait d’union suffit. N’ajoute pas APP.'),
 q('Dans InDesign, quelle espace sépare la province du code postal dans le cours ?', ['Une espace fine','Une espace demi-cadratin','Deux espaces sécables'],1,'Écris « (Québec) H7N 1A1 », avec une seule espace demi-cadratin après la parenthèse.')],
 'proof':[
 row('L’atelier est au 25 rue des Érables.','add_comma','25| rue','Dans un texte courant, ajoute la virgule après le numéro d’immeuble.'),
 row('La boutique donne sur la 8ᵉAvenue.','nbsp','8ᵉ|Avenue','L’espace insécable garde le nombre 8ᵉ et le mot Avenue sur la même ligne.'),
 row('La livraison part au 42, Rue des Pins.','lower','Rue','Le mot Rue indique le type de voie. Comme il est placé avant le nom, il doit commencer par une minuscule.'),
 row('LAVAL (Québec) H7N 1A1',why='Le blanc est visible avant le code et les deux groupes du code restent ensemble. Sur papier, aucune correction n’est justifiée.')],
 'detail':{
 'regle-1':['Dans « 25A, rue des Érables », la lettre fait partie du numéro : elle se colle aux chiffres.'],
 'regle-2':['Compare « avenue des Pins » et « 8ᵉ Avenue ». Après le nombre qui indique le rang, le mot Avenue prend une majuscule. Une espace insécable les garde sur la même ligne.'],
 'regle-3':['Dans « rue des Érables Est », Est fait partie du nom. Dans « rouler vers l’est », c’est une direction.'],
 'regle-4':['En texte courant : « 25, rue des Érables, app. 4 ». Dans le modèle de bloc du cours : « 4-25 RUE DES ÉRABLES ».'],
 'regle-5':['Dans « (Québec) H7N 1A1 », le blanc avant le code est un demi-cadratin; celui à l’intérieur du code est une insécable.'],
 'regle-6':['Une ligne pour le destinataire, une pour le numéro et la voie, une pour la municipalité, la province et le code.']}}
}
