"""Proof signs must describe the requested operation, including accent changes."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from practice.series_signs import actions


def changes(before, after):
    return actions({'choices': [after, before], 'start': 1, 'rule': 'accents'}, 'capitales')


assert changes('ENTREE', 'ENTRÉE') == [dict(kind='replace_char', a=4, b=5, payload='É')]
assert changes('ELEVE', 'ÉLÈVE') == [
    dict(kind='replace_char', a=0, b=1, payload='É'),
    dict(kind='replace_char', a=2, b=3, payload='È'),
]
assert changes('entree', 'Entrée') == [
    dict(kind='cap', a=0, b=1), dict(kind='replace_char', a=4, b=5, payload='é'),
]
assert changes('ACCES LIBRE', 'ACCÈS LIBRE') == [dict(kind='replace_char', a=3, b=4, payload='È')]
assert changes('Gps', 'GPS') == [dict(kind='cap', a=1, b=2), dict(kind='cap', a=2, b=3)]
assert changes('lappin', 'lapin') == [dict(kind='delete', a=3, b=4, alternate=[2, 3])]
print('Accents, casse et suppression de lettres répétées : OK')
