"""Public question labels for the local class report. No learner data."""
import json
import re
import unicodedata
from practice.lessons import LESSONS
from practice.abbreviation_series import SERIES

TOPICS = {'F': 'Former une abréviation', 'PN': 'Pages et numéros', 'S': 'Sigles et capitales',
          'U': 'Symboles et unités', 'P': 'Ponctuation des abréviations',
          'R': 'Reconnaître les différentes formes'}


def write_catalog(root):
    lesson = LESSONS['abreviations']
    questions = {}
    labels = [
        ('E', ['Page : p. 7', 'Symbole : kg', 'Titre : maître', 'Sigle : PME', 'Figure', 'Numéro', 'inc. et ?'],
         ['F', 'U', 'F', 'S', 'F', 'PN', 'P']),
        ('A', ['p.', 'min', 'PME'], ['R'] * 3),
        ('EP', ['p.7', '6kg', '24 v', 'pME', '30 min.', '45°'], ['PN', 'U', 'U', 'S', 'U', 'U']),
        ('P', ['Pages : p./pp.', 'Durée : min', 'Numéros', 'Angle / °C', 'Volt : V/v', 'Liste : etc.'],
         ['PN', 'U', 'PN', 'U', 'U', 'P']),
    ]
    assert [len(lesson[k]) for k in ('base', 'advanced', 'proof')] == [7, 6, 6]
    for prefix, cues, tags in labels:
        for n, (cue, tag) in enumerate(zip(cues, tags), 1):
            questions[f'{prefix}{n}'] = {'repere': cue, 'notions': [tag]}
    rule_topics = dict.fromkeys(['cut', 'end', 'single', 'example'], 'F')
    rule_topics.update(dict.fromkeys(['pages', 'number', 'numbers'], 'PN'))
    rule_topics.update(dict.fromkeys(['unit', 'volt', 'temp', 'angle'], 'U'))
    rule_topics.update(dict.fromkeys(['final', 'other', 'etc'], 'P'))
    rule_topics['sigle'] = 'S'
    for lot, (_, rows) in enumerate(SERIES, 1):
        for n, row in enumerate(rows, 1):
            cue = '/'.join(p['choices'][p['start']] for p in row['parts'])
            cue = re.sub('[ᵒᵐᵉˢʳ]+', lambda m: '^(' + unicodedata.normalize('NFKC', m[0]) + ')', cue)
            cue = re.sub(r'\s', ' ', cue)[:26]
            tags = list(dict.fromkeys(rule_topics[p['rule']] for p in row['parts']))
            questions[f'S{lot}Q{n}'] = {'repere': cue, 'notions': tags}
    assert len(questions) == 62
    destination = root / 'outils/bilan-classe/catalogue.json'
    destination.write_text(json.dumps({'section': 'Abréviations', 'notions': TOPICS, 'questions': questions},
                                      ensure_ascii=False, indent=2) + '\n')
