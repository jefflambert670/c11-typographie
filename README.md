# C11, typographie

[Ouvrir le site C11](https://jefflambert670.github.io/c11-typographie/) · [Correction d’épreuves](https://jefflambert670.github.io/c11-typographie/correction-epreuves/)

Site pédagogique de Jeff Lambert pour la compétence 11. Les ressources de couleur et de Photoshop C04 sont dans un projet distinct.

## Progression locale et rapports dans les huit sections

Le nom du PDF téléchargé inclut le nom saisi, par exemple `Bilan-Abreviations-Prenom-Nom.pdf`, avec les caractères incompatibles remplacés par des tirets. Le nom ne demeure pas dans la sauvegarde.

Les 503 questions ou exercices enregistrent leur progression dans le navigateur, sans compte ni transmission : Abréviations (62), Capitales (112), Nombres (54), Espacements (63), Italiques (64), Adressage (51), Coupures (55) et Correction d’épreuves (42, dont l’atelier compté comme un exercice). Chaque section possède sa sauvegarde et son PDF. Les réponses, les reports en marge et le dernier exemple ou la dernière série sont restaurés. Le nom est demandé uniquement pour préparer le rapport PDF, puis retiré du formulaire après téléchargement. Il n’est jamais sauvegardé.

Le bilan distingue les réponses non faites, modifiées, justes et à revoir, les réponses différentes vérifiées, les indices et les corrigés affichés. Une vérification identique n’ajoute pas d’essai. Une vérification vide donnant un indice ou un corrigé n’est pas une tentative. Un corrigé affiché ne prouve pas sa lecture. Le PDF de deux pages comprend un tableau sommatif et un court bilan par notion, puis tous les résultats de la section sous forme de tableaux compacts. Un corrigé affiché sans tentative compte comme une question non évaluée, pas comme une mauvaise réponse. Le bilan distingue les réussites sans aide et après aide, avec au moins deux questions évaluées pour relever un point solide. Les erreurs de report en marge sont distinguées des questions liées aux règles.

Les données restent propres au navigateur et disparaissent si ses données sont effacées. Un bouton permet d’effacer la progression sur un appareil partagé. En cas de stockage indisponible, les exercices et le rapport restent utilisables pendant la visite avec un avertissement visible. Une modification de l’énoncé, de la solution ou de l’explication réinitialise uniquement la question concernée. Les anciennes sauvegardes d’Abréviations sont conservées.

Le bouton « Télécharger mon rapport PDF » enregistre directement le fichier, sans fenêtre d’impression. La génération utilise une copie locale de pdfmake 0.3.16 et de ses polices Roboto, chargées seulement lors de l’export; aucun service externe n’est utilisé. Les fichiers sont conservés dans `src/practice/vendor/`, puis copiés dans `docs/assets/vendor/` lors de la reconstruction. Le PDF est le seul fichier à remettre. Son texte est sélectionnable et ses tableaux comprennent tous les codes de question, des repères courts, les notions, la réussite sans aide ou après aide, les essais, les indices et les corrigés affichés. Les erreurs de marge et les réponses modifiées sont distinguées. Les consignes d’analyse de groupe figurent dans le PDF. L’identifiant de dossier permet de ne garder que l’export le plus récent d’une même progression; ce n’est pas une preuve d’identité. Aucun fichier JSON complémentaire n’est demandé. Validation ciblée : `node tests/progress.cjs`, inclus dans `npm test`. Le test génère deux PDF fictifs dans `/tmp/`, sans données réelles. Ensuite, `python tests/report-pdf.py`, avec les dépendances Python du projet, vérifie le PDF seul : les 62 lignes de données récupérables, les totaux, les aides et les états particuliers, sans JSON ni accès à la progression du navigateur.

Le site contient un accueil et une section de correction d’épreuves : méthode, lettres, mots, espaces, mise en forme et révision. L’atelier permet de placer les signes dans le texte et les deux marges.

## Tableau de progression sur l’accueil

L’accueil affiche les huit sections avec leur nombre d’exercices vérifiés, une barre de progression, les réponses à revoir et les états À commencer, En cours ou Terminée. Une section est terminée quand tous ses exercices ont une réponse vérifiée; les erreurs restent signalées séparément. Les indices ou corrigés seuls ne comptent pas comme exercices faits, et une réponse modifiée doit être vérifiée de nouveau. Le tableau utilise les sauvegardes existantes et ne crée aucune copie. Il se rafraîchit au retour sur l’accueil ou après un changement dans un autre onglet. Les définitions périmées sont exclues.

Cette progression reste propre au navigateur et à l’appareil. Jeff a choisi de conserver ce fonctionnement, sans transfert entre appareils pour l’instant. `node tests/home-progress.cjs` vérifie les états, la reprise réelle, les anciennes signatures d’Abréviations, les changements entre onglets, les données incompatibles ou inaccessibles et les largeurs 320/768/1440 px.

## Bilan de classe dans le navigateur

[Ouvrir le bilan de classe](https://jefflambert670.github.io/c11-typographie/bilan-classe/). Accessible depuis le lien « Enseignants : bilan de classe » de l’accueil. Sélectionner les PDF des sections souhaitées, créer le bilan et télécharger le fichier Markdown à remettre au LLM. Aucune installation ni compte requis.

La page est hébergée sur GitHub Pages; la lecture des PDF et le regroupement se font dans le navigateur de l’appareil utilisé. Les PDF ne sont jamais téléversés. Seuls le code du lecteur PDF.js 6.5.438 et le catalogue public sont chargés depuis le site. Aucun CDN, service d’analyse, stockage du navigateur ni serveur de résultats. Les PDF doivent être disponibles sur l’appareil utilisé; le site ne les sauvegarde pas.

Le lecteur contrôle les questions et les totaux selon le catalogue de chaque section, refuse les fichiers invalides et garde le dernier export par section et dossier. Il accepte les anciens rapports Abréviations v3 et les nouveaux rapports v4 des autres sections. Une sélection peut mélanger les huit sections : le Markdown produit un bilan séparé pour chacune, sans additionner leurs élèves. Les identifiants ne sont utilisés qu’en mémoire pour éviter les doublons; le bilan exporté ne contient que les statistiques de groupe et les libellés publics du catalogue. Les précautions relatives aux petits groupes restent applicables.

Sources : `src/bilan_classe/`, copiées dans `docs/bilan-classe/` lors de la reconstruction. `node tests/web-class.cjs`, inclus dans `npm test`, vérifie la lecture de cinq PDF fictifs, les 62 questions, les doublons, les états particuliers, les fichiers invalides, les requêtes réseau limitées aux ressources publiques autorisées et le stockage vide. `C11_WEB_CLASS_URL` permet de répéter ce test sur le site publié.

`node tests/all-progress.cjs` vérifie les huit sauvegardes, les huit PDF de deux pages, leur regroupement en 503 lignes, le dédoublonnage par section et l’absence de noms ou identifiants dans l’export.

La [version Python locale](outils/bilan-classe/README.md) et son lanceur restent disponibles en complément pour les anciens rapports Abréviations v3 uniquement. Utiliser la version Web pour les huit sections. Ses tests sont `python tests/class-report.py` après génération des PDF fictifs, puis `node tests/local-class.cjs`.

## Organisation

- `docs/` : site prêt à publier sur GitHub Pages.
- `src/accueil.html` : accueil modifiable.
- `src/references/` : fiches et exercices autonomes par notion, copiés dans `docs/` lors de la reconstruction.
- `src/site.css` : présentation commune.
- `src/correction_epreuves/` : sources des démonstrations, quiz et atelier.
- `src/correction_epreuves/reference/` : document C10 de 2025 et visuels utilisés pour vérifier les tracés.
- `tests/` : vérification des interactions et de la navigation.

## Modifier et reconstruire

Pour une première utilisation, créer un environnement Python local et y installer `requirements.txt`. Le site publié ne nécessite ni Python ni serveur applicatif.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python src/build.py
```

Modifier les sources, puis reconstruire `docs/`. Les changements directs au HTML généré de l’activité seront remplacés à la reconstruction.

## Prévisualiser

```sh
python3 -m http.server 8000 --directory docs
```

Ouvrir `http://localhost:8000/`. Les liens sont relatifs et fonctionnent aussi sous le sous-dossier GitHub Pages du projet.

## Vérifier

Les tests utilisent Playwright et Google Chrome. Installer les dépendances de développement avec `npm install`, puis lancer `npm test`.

L’atelier ne transmet pas les réponses. Ses placements dans le texte et les marges sont sauvegardés dans le navigateur, comme ceux des autres exercices. Le service d’hébergement peut conserver ses propres journaux techniques.

## Publication

GitHub Pages est configuré sur `main`, dossier `/docs`. Une mise à jour de ce dossier sur `main` déclenche la publication. Aucun accès de modification n’est nécessaire pour les élèves ou les collègues qui consultent le site.

Le projet peut être repris dans Codex ou Claude Code. Lire `AGENTS.md` avant de modifier les activités.
