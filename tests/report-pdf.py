"""Read the actual downloaded PDFs, without a JSON sidecar or application state.

Run after tests/progress.cjs, using the project's Python with pdfplumber.
"""
from collections import Counter
import re
import pdfplumber

EXPECTED = {f'{prefix}{n}' for prefix, count in [('E', 7), ('A', 3), ('EP', 6), ('P', 6)]
            for n in range(1, count + 1)}
EXPECTED |= {f'S{s}Q{q}' for s in range(1, 5) for q in range(1, 11)}
PATTERN = re.compile(r'(E\d+|EP\d+|A\d+|P\d+|S\d+Q\d+)\s+(.+?)\s+([A-Z/]+)'
                     r'\s+(J|JA|AR|ARM|NE|MOD)\s+(\d+)\s+([01])\s+([01])')


def read_report(path):
    with pdfplumber.open(path) as pdf:
        assert len(pdf.pages) == 2, path
        text = '\n'.join(page.extract_text() or '' for page in pdf.pages)
        assert '\x00' not in text and '\ufffd' not in text
        assert 'JSON' not in text
        assert 'Lecture pour analyse de groupe' in text
        assert 'n^(os)' in text
        dossier = re.search(r'Dossier : ([\da-f-]{36})', text).group(1)
        for page in pdf.pages:
            assert all(0 <= word['x0'] <= word['x1'] <= page.width
                       and 0 <= word['top'] <= word['bottom'] <= page.height
                       for word in page.extract_words())
        page = pdf.pages[1]
        records = {}
        for left, right in [(0, page.width / 2), (page.width / 2, page.width)]:
            for line in page.crop((left, 0, right, page.height)).extract_text().splitlines():
                match = PATTERN.fullmatch(line)
                if not match:
                    continue
                code, cue, notion, state, attempts, hint, correction = match.groups()
                assert code not in records
                records[code] = dict(cue=cue, notion=notion, state=state,
                                     attempts=int(attempts), hint=int(hint), correction=int(correction))
        assert set(records) == EXPECTED, set(records) ^ EXPECTED
        return records, text, dossier


mixed, text, dossier = read_report('/tmp/c11-rapport-abreviations.pdf')
assert Counter(row['state'] for row in mixed.values()) == {'J': 6, 'JA': 4, 'AR': 1, 'NE': 51}
assert sum(row['attempts'] for row in mixed.values()) == 12
assert sum(row['hint'] for row in mixed.values()) == 13
assert sum(row['correction'] for row in mixed.values()) == 18
assert 'TOTAL 10 1 51 13 12' in text
assert mixed['E1']['state'] == 'JA' and mixed['E1']['attempts'] == 2
assert mixed['EP3']['state'] == 'J'
assert mixed['S1Q1']['state'] == 'NE' and mixed['S1Q1']['correction'] == 1
complete, _, same_dossier = read_report('/tmp/c11-rapport-complet.pdf')
assert dossier == same_dossier
assert complete['EP3']['state'] == 'ARM'
assert complete['S4Q1']['state'] == 'MOD'
print('PDF seul : 62 lignes récupérées, totaux exacts, aides, marge, réponses modifiées et deux pages vérifiés.')
