"""Local PDF validation and aggregation. Only whitelisted counts leave this module."""
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from io import BytesIO
import json
from pathlib import Path
import re
import uuid

import pdfplumber

CATALOG = json.loads(Path(__file__).with_name('catalogue.json').read_text())
QUESTIONS = CATALOG['questions']
STATES = ('J', 'JA', 'AR', 'ARM', 'NE', 'MOD')
ROW = re.compile(r'(E\d+|EP\d+|A\d+|P\d+|S\d+Q\d+)\s+(.+?)\s+([A-Z/]+)'
                 r'\s+(J|JA|AR|ARM|NE|MOD)\s+(\d+)\s+([01])\s+([01])')


class ReportError(ValueError):
    """A safe message, never containing extracted PDF text or learner names."""


@dataclass(frozen=True)
class Entry:
    state: str
    attempts: int
    hint: int
    correction: int


@dataclass
class Report:
    dossier: str  # Used locally for deduplication only, never exported.
    date: datetime
    rows: dict[str, Entry]


def normalize(value):
    return re.sub(r'\s+', ' ', value).strip()


def parse_report(content):
    if len(content) > 15 * 1024 * 1024 or not content.startswith(b'%PDF-'):
        raise ReportError('Le fichier doit être un rapport PDF C11 de moins de 15 Mo.')
    try:
        with pdfplumber.open(BytesIO(content)) as pdf:
            if len(pdf.pages) != 2:
                raise ReportError('Le rapport doit contenir les deux pages du bilan C11 actuel.')
            first = normalize(pdf.pages[0].extract_text() or '')
            if not first.startswith('Abréviations, bilan sommatif') or 'Rapport v3' not in first:
                raise ReportError('Format non pris en charge. Télécharge de nouveau le rapport depuis Abréviations.')
            dossier = re.search(r'Dossier : ([0-9a-f-]{36})\b', first)
            stamp = re.search(r'Date : (\d{4}-\d{2}-\d{2}) (\d{1,2}) h (\d{1,2}) min (\d{1,2}) s', first)
            total = re.search(r'\bTOTAL (\d+) (\d+) (\d+) (\d+) (\d+)\b', first)
            unaided = re.search(r'bonnes réponses : (\d+) sans aide', first)
            correction = re.search(r'Corrigé affiché pour (\d+) questions', first)
            if not all([dossier, stamp, total, unaided, correction]):
                raise ReportError('Les informations du sommaire sont incomplètes ou illisibles.')
            dossier_id = str(uuid.UUID(dossier[1]))
            date = datetime.strptime(stamp[1], '%Y-%m-%d').replace(
                hour=int(stamp[2]), minute=int(stamp[3]), second=int(stamp[4]))
            rows = {}
            page = pdf.pages[1]
            for left, right in [(0, page.width / 2), (page.width / 2, page.width)]:
                for line in (page.crop((left, 0, right, page.height)).extract_text() or '').splitlines():
                    match = ROW.fullmatch(line)
                    if not match:
                        continue
                    code, cue, tags, state, attempts, hint, shown = match.groups()
                    if code not in QUESTIONS or code in rows:
                        raise ReportError('Une question est inconnue ou répétée dans le rapport.')
                    expected = QUESTIONS[code]
                    if normalize(cue) != normalize(expected['repere']) or tags.split('/') != expected['notions']:
                        raise ReportError('Les questions diffèrent du catalogue actuel. Ne mélange pas les versions des exercices.')
                    entry = Entry(state, int(attempts), int(hint), int(shown))
                    if entry.attempts > 100000 or (state in ('J', 'JA', 'AR', 'ARM') and entry.attempts == 0):
                        raise ReportError('Un compteur d’essais est incohérent.')
                    rows[code] = entry
            if set(rows) != set(QUESTIONS):
                raise ReportError('Les 62 questions n’ont pas pu être lues. Utilise le PDF original téléchargé, sans le réimprimer.')
            counts = Counter(row.state for row in rows.values())
            totals = (counts['J'] + counts['JA'], counts['AR'] + counts['ARM'], counts['NE'] + counts['MOD'],
                      sum(row.hint for row in rows.values()), sum(row.attempts for row in rows.values()))
            if totals != tuple(map(int, total.groups())) or counts['J'] != int(unaided[1]) or sum(
                    row.correction for row in rows.values()) != int(correction[1]):
                raise ReportError('Les résultats par question ne correspondent pas au sommaire.')
            return Report(dossier_id, date, rows)
    except ReportError:
        raise
    except Exception:
        # Do not expose parser exceptions, embedded metadata or free text.
        raise ReportError('Le PDF est illisible ou protégé. Utilise le rapport original téléchargé depuis le site.') from None


def deduplicate(reports):
    retained = {}
    for report in reports:
        previous = retained.get(report.dossier)
        if previous and previous.date == report.date and previous.rows != report.rows:
            raise ReportError('Deux versions différentes d’un même dossier ont le même horodatage. Garde seulement la bonne version.')
        if not previous or report.date > previous.date:
            retained[report.dossier] = report
    return list(retained.values()), len(reports) - len(retained)


def aggregate(reports):
    reports, duplicates = deduplicate(reports)
    if not reports:
        raise ReportError('Ajoute au moins un rapport PDF.')
    rows = []
    for code, definition in QUESTIONS.items():
        entries = [report.rows[code] for report in reports]
        counts = Counter(entry.state for entry in entries)
        evaluated = sum(counts[state] for state in ('J', 'JA', 'AR', 'ARM'))
        rows.append({'question': code, **definition, **{state: counts[state] for state in STATES},
                     'evaluees': evaluated, 'indices': sum(e.hint for e in entries),
                     'corriges': sum(e.correction for e in entries), 'essais': sum(e.attempts for e in entries)})
    # No Report objects, identifiers, dates, names, filenames or PDF text are returned.
    return {'rapports': len(reports), 'doublons': duplicates, 'questions': rows}


def markdown(result):
    rows = result['questions']
    total = {key: sum(row[key] for row in rows) for key in (*STATES, 'indices', 'corriges', 'essais', 'evaluees')}
    lines = ['# Bilan de classe, Abréviations', '',
             f"Rapports distincts retenus : {result['rapports']}. Exports en double écartés : {result['doublons']}.",
             'Un rapport par élève doit avoir été sélectionné. Un dossier de navigateur ne prouve pas une identité.', '',
             'Ce document contient uniquement des statistiques de groupe et les repères publics des exercices.',
             'Aucun nom, nom de fichier, identifiant de dossier, horodatage de remise ou détail individuel n’est inclus.', '',
             '## Résumé', '', '| Justes sans aide | Justes après aide | À revoir | Marge seule | Non évaluées | Modifiées | Indices | Corrigés | Essais |',
             '|---:|---:|---:|---:|---:|---:|---:|---:|---:|',
             '| ' + ' | '.join(str(total[key]) for key in (*STATES, 'indices', 'corriges', 'essais')) + ' |', '',
             'Les totaux portent sur les réponses aux questions, pas sur des nombres d’élèves différents.', '',
             '## Analyse par notion', '',
             '| Notion | Évaluées | Sans aide | Après aide | Erreurs hors marge | Marge seule | Non évaluées ou modifiées |',
             '|---|---:|---:|---:|---:|---:|---:|']
    for tag, label in CATALOG['notions'].items():
        related = [row for row in rows if tag in row['notions']]
        values = [sum(row[key] for row in related) for key in ('evaluees', 'J', 'JA', 'AR', 'ARM')]
        lines.append('| ' + label + ' | ' + ' | '.join(map(str, values)) + ' | ' +
                     str(sum(row['NE'] + row['MOD'] for row in related)) + ' |')
    lines += ['', 'Une question à plusieurs notions est présente dans chacune des notions concernées. Ne pas additionner ces lignes pour obtenir le total de classe.', '',
              '## Résultats par question', '',
              '| Question | Repère | Notions | J | JA | AR | ARM | NE | MOD | Évaluées | Réussite % | Sans aide % | Indices | Corrigés | Essais |',
              '|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    for row in rows:
        n = row['evaluees']
        rates = [f"{100 * (row['J'] + row['JA']) / n:.1f}" if n else 's.o.',
                 f"{100 * row['J'] / n:.1f}" if n else 's.o.']
        values = [row['question'], row['repere'], '/'.join(row['notions'])] + [row[k] for k in STATES] + [n] + rates + [row[k] for k in ('indices', 'corriges', 'essais')]
        lines.append('| ' + ' | '.join(map(str, values)) + ' |')
    lines += ['', '## Consignes pour le LLM', '',
              'Analyse uniquement les statistiques ci-dessus. Repère les questions les plus difficiles et les notions à reprendre. Propose des activités de révision et cite les codes des questions.',
              'J = juste sans aide; JA = juste après aide; AR = à revoir hors problème de marge seule; ARM = marge seule à revoir; NE = non évaluée; MOD = modifiée et non vérifiée.',
              'Pour les taux, le dénominateur est J + JA + AR + ARM. Exclure NE et MOD et signaler les questions trop peu essayées. Ne pas interpréter les questions non faites comme des échecs.',
              'Distinguer la réussite après aide de la réussite sans aide, et les erreurs de marge des difficultés sur les règles. Indices et corrigés comptent les questions aidées; les essais comptent les réponses différentes vérifiées.',
              'Une erreur sur une question à plusieurs notions ne permet pas à elle seule de localiser la règle difficile. Les résultats sont formatifs, pas une preuve de maîtrise ou d’identité.',
              'Ne pas tenter de reconnaître un élève. Les statistiques sans noms ne garantissent pas à elles seules l’anonymat, surtout avec un petit groupe. Relire le bilan avant de le partager.', '']
    return '\n'.join(lines)
