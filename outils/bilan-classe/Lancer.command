#!/bin/zsh
set -eu
cd -- "${0:A:h}/../.."
for candidate in .venv-build/bin/python .venv/bin/python; do
  if [[ -x "$candidate" ]] && "$candidate" -c 'import pdfplumber' 2>/dev/null; then
    exec "$candidate" outils/bilan-classe/app.py
  fi
done
print 'L’environnement Python du projet avec pdfplumber est nécessaire. Consulte outils/bilan-classe/README.md.'
read -r '?Appuie sur Entrée pour fermer.'
