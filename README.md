# C11, typographie

[Ouvrir le site C11](https://jefflambert670.github.io/c11-typographie/) · [Correction d’épreuves](https://jefflambert670.github.io/c11-typographie/correction-epreuves/)

Site pédagogique de Jeff Lambert pour la compétence 11. Les ressources de couleur et de Photoshop C04 sont dans un projet distinct.

Le site contient un accueil et une section de correction d’épreuves : méthode, lettres, mots, espaces, mise en forme et révision. L’atelier permet de placer les signes dans le texte et les deux marges.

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
