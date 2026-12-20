# Bilan de classe C11

**Version en ligne, sans installation : [ouvrir le bilan de classe](https://jefflambert670.github.io/c11-typographie/bilan-classe/).** Elle lit les PDF dans le navigateur, sans les téléverser. Elle fonctionne sur un autre ordinateur où les rapports sont disponibles. La version Web accepte les huit sections, y compris Correction d’épreuves, et peut les regrouper dans une même sélection. Les instructions ci-dessous concernent la version Python locale conservée en complément, limitée aux rapports Abréviations v3.

Double-cliquer sur **Lancer.command**, puis choisir les PDF originaux téléchargés dans Abréviations. L’outil ouvre une fenêtre de navigateur à une adresse locale `127.0.0.1`. Créer le bilan, le relire et télécharger **Bilan-classe-Abreviations.md**. Ce fichier texte est le seul document de groupe à donner au LLM. Les élèves remettent toujours un seul PDF nominatif.

Les PDF sont lus en mémoire, sans fichier temporaire ni service externe. Le serveur écoute uniquement sur la boucle locale, sur un port libre. Aucun nom, nom de fichier, identifiant de dossier, horodatage de remise ou détail individuel n’entre dans le bilan. Les textes des repères et les notions proviennent du catalogue public du cours, jamais de champs libres des PDF. Les PDF originaux sont préservés. Le navigateur affiche localement les noms des fichiers choisis pour permettre leur gestion; ces noms ne sont pas exportés.

Le lecteur accepte les rapports C11 Abréviations v3 de deux pages avec 62 questions. Il vérifie les questions, le catalogue et les totaux. Un PDF illisible ou incompatible bloque le bilan, avec son numéro dans la liste, plutôt que de l’omettre silencieusement. Une réimpression, un PDF numérisé ou une autre section doit être remplacé par le téléchargement original.

Un seul export, le plus récent, est retenu par dossier de navigateur. Deux versions contradictoires au même horodatage doivent être départagées manuellement. Le dossier n’identifie pas une personne : il faut choisir un seul rapport par élève. Un élève utilisant plusieurs navigateurs peut avoir plusieurs dossiers, et un navigateur partagé sans effacement peut mélanger plusieurs élèves.

Les taux utilisent les questions évaluées : J + JA + AR + ARM. Les non évaluées et modifiées sont comptées séparément. Les notions multiples peuvent apparaître dans plusieurs lignes de notion; ces lignes ne doivent pas être additionnées pour obtenir le total. Le bilan est sans noms, ce qui ne garantit pas un anonymat irréversible, notamment pour un petit groupe. Vérifier le contenu et les règles du centre avant partage.

Pour arrêter : Ctrl+C dans la fenêtre du lanceur. Le bouton d’effacement vide la sélection et le bilan de la fenêtre, sans effacer les PDF originaux.

## Préparation sur un autre ordinateur

Utiliser une copie du dépôt et un environnement Python local avec les dépendances de `requirements.txt`, dont pdfplumber. Le lanceur cherche `.venv-build` puis `.venv`; il n’installe rien globalement. Après création de l’environnement, `python outils/bilan-classe/app.py` lance aussi l’outil. Le code n’est pas publié dans `docs/` et les rapports ne vont jamais dans le dépôt. Le catalogue est reconstruit à partir des sources publiques du cours par `python src/build.py`.
