# C11, typographie

[Ouvrir le site C11](https://jefflambert670.github.io/c11-typographie/) · [Correction d’épreuves](https://jefflambert670.github.io/c11-typographie/correction-epreuves/)

Site pédagogique de Jeff Lambert pour la compétence 11. Les ressources de couleur et de Photoshop C04 sont dans un projet distinct.

## Progression locale dans Abréviations

Le nom du PDF téléchargé inclut le nom saisi, par exemple `Bilan-Abreviations-Prenom-Nom.pdf`, avec les caractères incompatibles remplacés par des tirets. Le nom ne demeure pas dans la sauvegarde.

Les 62 questions des exercices guidés, de l’épreuve et des quatre séries enregistrent leur progression dans le navigateur, sans compte ni transmission. Les réponses, les reports en marge et le dernier exemple ou la dernière série sont restaurés. Le nom est demandé uniquement pour préparer le rapport PDF, puis retiré du formulaire après téléchargement. Il n’est jamais sauvegardé.

Le bilan distingue les réponses non faites, modifiées, justes et à revoir, les réponses différentes vérifiées, les indices et les corrigés affichés. Une vérification identique n’ajoute pas d’essai. Une vérification vide donnant un indice ou un corrigé n’est pas une tentative. Un corrigé affiché ne prouve pas sa lecture. Le PDF de deux pages comprend un tableau sommatif et un court bilan par notion, puis les 62 résultats sous forme de tableaux compacts. Un corrigé affiché sans tentative compte comme une question non évaluée, pas comme une mauvaise réponse. Le bilan distingue les réussites sans aide et après aide, avec au moins deux questions évaluées pour relever un point solide. Les erreurs de report en marge sont distinguées des questions liées aux règles.

Les données restent propres au navigateur et disparaissent si ses données sont effacées. Un bouton permet d’effacer la progression sur un appareil partagé. En cas de stockage indisponible, les exercices et le rapport restent utilisables pendant la visite avec un avertissement visible. Une modification de l’énoncé, de la solution ou de l’explication réinitialise uniquement la question concernée. Les autres sections n’utilisent pas ce stockage.

Le bouton « Télécharger mon rapport PDF » enregistre directement le fichier, sans fenêtre d’impression. La génération utilise une copie locale de pdfmake 0.3.16 et de ses polices Roboto, chargées seulement lors de l’export; aucun service externe n’est utilisé. Les fichiers sont conservés dans `src/practice/vendor/`, puis copiés dans `docs/assets/vendor/` lors de la reconstruction. Le PDF est le seul fichier à remettre. Son texte est sélectionnable et ses tableaux comprennent les 62 codes de question, des repères courts, les notions, la réussite sans aide ou après aide, les essais, les indices et les corrigés affichés. Les erreurs de marge et les réponses modifiées sont distinguées. Les consignes d’analyse de groupe figurent dans le PDF. L’identifiant de dossier permet de ne garder que l’export le plus récent d’une même progression; ce n’est pas une preuve d’identité. Aucun fichier JSON complémentaire n’est demandé. Validation ciblée : `node tests/progress.cjs`, inclus dans `npm test`. Le test génère deux PDF fictifs dans `/tmp/`, sans données réelles. Ensuite, `python tests/report-pdf.py`, avec les dépendances Python du projet, vérifie le PDF seul : les 62 lignes de données récupérables, les totaux, les aides et les états particuliers, sans JSON ni accès à la progression du navigateur.

Le site contient un accueil et une section de correction d’épreuves : méthode, lettres, mots, espaces, mise en forme et révision. L’atelier permet de placer les signes dans le texte et les deux marges.

## Outil enseignant local

[Ouvrir le guide du bilan de classe](outils/bilan-classe/README.md). Le lanceur `outils/bilan-classe/Lancer.command` ouvre une interface locale pour sélectionner les PDF. Il produit un bilan Markdown par question et par notion, sans noms ni identifiants individuels. Les PDF ne sont ni téléversés vers un service externe ni enregistrés par l’outil. Les rapports incompatibles bloquent l’analyse; les doublons d’un même dossier sont départagés par date. Ce code est distinct du site publié dans `docs/`.

Validation après génération des PDF fictifs par `node tests/progress.cjs` : `python tests/class-report.py`, puis `node tests/local-class.cjs` (Python du projet avec pdfplumber). L’essai d’interface crée cinq rapports fictifs, vérifie le bilan, les doublons, les fichiers invalides, l’absence d’informations nominatives dans l’export et la préservation des originaux.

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

L’atelier ne transmet pas les réponses et n’utilise pas de stockage persistant. Les réponses restent disponibles entre les onglets de l’activité pendant la visite. Le service d’hébergement peut conserver ses propres journaux techniques.

## Publication

GitHub Pages est configuré sur `main`, dossier `/docs`. Une mise à jour de ce dossier sur `main` déclenche la publication. Aucun accès de modification n’est nécessaire pour les élèves ou les collègues qui consultent le site.

Le projet peut être repris dans Codex ou Claude Code. Lire `AGENTS.md` avant de modifier les activités.
