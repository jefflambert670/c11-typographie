"""Public question labels for the local class report. No learner data."""
import json
import re
import unicodedata
import hashlib
from html import unescape
from pathlib import Path
from practice.lessons import LESSONS
from practice.abbreviation_series import SERIES

TOPICS = {'F': 'Former une abréviation', 'PN': 'Pages et numéros', 'S': 'Sigles et capitales',
          'U': 'Symboles et unités', 'P': 'Ponctuation des abréviations',
          'R': 'Reconnaître les différentes formes'}


def abbreviation_catalog():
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
    return {'section':'Abréviations','notions':TOPICS,'questions':questions}

TITLES={'abreviations':'Abréviations','capitales':'Capitales','nombres':'Nombres','espacements':'Espacements',
        'coupures':'Coupures','italiques':'Italiques','adressage':'Adressage','correction-epreuves':'Correction d’épreuves'}
def plain(text):
    return re.sub(r'\s+',' ',unescape(re.sub('<[^>]*>','',text))).strip()
def cue(text):
    text=re.sub('[ᵒᵐᵉˢʳ]+',lambda m:'^('+unicodedata.normalize('NFKC',m[0])+')',plain(text))
    return text.replace('⏎','/').replace('\u00ad','-')[:14]
def revision(value):
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True).encode()).hexdigest()[:12]
# Ces retouches de texte conservent les réponses, les signes et le barème.
# Garder la révision publiée pour que les progrès et les PDF restent valides.
EQUIVALENT_QUESTION_REVISIONS = {
    ('espacements', 'rp-advanced-3', '1a709360ef27'): '52b6ce1804c9',
    ('espacements', 'proof-5', '79527c8e766d'): 'e4c025ef4d21',
    ('nombres', 'rp-advanced-1', 'd8eb3fddc508'): '5be73dc116e2',
    ('italiques', 'series-3-1', 'a6474ba3b2a0'): '2b19b7e919f1',
    ('italiques', 'series-3-3', '9dd465af1292'): '2fa30e80cacb',
    ('italiques', 'series-4-8', 'dbb3c3171ab6'): 'f0b8cedf352a',
    ('italiques', 'series-4-10', 'f41c4d7a5f15'): 'f93b70b19e7d',
    ('capitales', 'rp-advanced-2', '3e54cb8937db'): '5274fed484da',
    ('adressage', 'rp-base-2', '0c1420f17bbf'): '1b582b3bcdac',
    ('correction-epreuves', 'course-spaces-1', '8fbc1892854a'): '7dfb0a0bf894',
    ('correction-epreuves', 'course-format-4', '61eede5d5eec'): '70471c547aad',
    ('correction-epreuves', 'course-format-5', '7562db35b32d'): 'b818ae73eed6',
}

def question_revision(slug, id, definition):
    current = revision(definition)
    return EQUIVALENT_QUESTION_REVISIONS.get((slug, id, current), current)

def js_array(source,name):
    raw=re.search(r'const '+name+r'\s*=\s*(\[.*?\n\]);',source,re.S)[1]
    return json.loads(re.sub(r'([{,])\s*(\w+)\s*:',r'\1"\2":',raw))
def italic_data():
    source=(Path(__file__).parent/'practice/c11-italiques.js').read_text()
    result={k:js_array(source,k) for k in ['simple','duo','steps']}
    for name,host in [('mini','pilot-mini'),('advanced','pilot-advanced')]:
        raw=re.search(r'exercise\(document.querySelector\("#'+host+r'"\),\s*(\[.*?\n\])\);',source,re.S)[1]
        result[name]=json.loads(re.sub(r'([{,])\s*(\w+)\s*:',r'\1"\2":',raw))
    return result

def section_catalog(slug):
    from reference_practice import SERIES_BY_SECTION
    if slug=='abreviations':
        result=abbreviation_catalog()
        for code,q in result['questions'].items():
            if code.startswith('S'):
                lot,n=re.fullmatch(r'S(\d+)Q(\d+)',code).groups();q['id']=f'series-{lot}-{n}';q['group']=f'Série {lot}'
            else:
                prefix,n=re.fullmatch(r'([A-Z]+)(\d+)',code).groups()
                q['id']={'E':'rp-base','P':'rp-advanced','A':'middle','EP':'proof'}[prefix]+'-'+n
                q['group']={'E':'L’essentiel, choix de réponses','A':'L’essentiel, associations','EP':'Épreuve sans indices','P':'Pour aller plus loin'}[prefix]
        result.update(slug=slug);result['revision']=revision(result);return result
    source=(Path(__file__).parent/'references'/f'{slug}.html').read_text()
    titles={int(n):plain(title) for n,title in re.findall(r'id="regle-(\d+)"[^>]*>\s*<h3[^>]*>(.*?)</h3>',source,re.S)}
    topics={'G':'Décisions en contexte','A':'Associations et ordre','EP':'Signes dans le texte et en marge'}
    questions={}
    def add(code,id,group,text,tags,definition):
        questions[code]={'id':id,'group':group,'repere':cue(text),'notions':list(dict.fromkeys(tags)), 'revision':question_revision(slug,id,definition)}
    rules,series=SERIES_BY_SECTION[slug]
    for key,(number,_,why) in rules.items():
        tag='R'+str(number) if str(number).isdigit() else 'EP'
        topics[tag]=titles.get(number,plain(why)[:48])
    if slug in LESSONS:
        l=LESSONS[slug]
        for prefix,key,group in [('E','base','L’essentiel, choix de réponses'),('P','advanced','Pour aller plus loin')]:
            for n,q in enumerate(l[key],1):add(f'{prefix}{n}',f'rp-{key}-{n}',group,q[0],['G'],q)
        if 'middle' in l:
            for n,row in enumerate(l['middle']['rows'],1):add(f'A{n}',f'middle-{n}','L’essentiel, associations',row[0],['A'],row)
        else:add('A1','order-1','L’ordre du bloc','Ordre de l’adresse',['A'],l['order'])
        for n,row in enumerate(l['proof'],1):add(f'EP{n}',f'proof-{n}','Épreuve sans indices',row[0],['EP'],row)
    else:
        for key,group,prefix in [('simple','Choisir italique ou romain','E'),('duo','Le mot et son contexte','D'),('mini','Choisir les mots','M'),('advanced','Pour aller plus loin','P'),('steps','Épreuve sans indices','EP')]:
            for n,q in enumerate(italic_data()[key],1):add(f'{prefix}{n}',f'ital-{key}-{n}',group,q.get('text',q.get('a','')+q.get('w','')+q.get('z','')),['EP' if key=='steps' else 'G'],q)
    if slug=='espacements':
        from practice.paragraph_spacing import SAMPLES
        topics['DS']='Repérer les doubles espaces'
        for n,sample in enumerate(SAMPLES,1):add(f'DS{n}',f'paragraph-{n}','Paragraphes justifiés',sample[0],['DS'],sample)
    for lot,(_,rows) in enumerate(series,1):
        for n,row in enumerate(rows,1):
            tags=['R'+str(rules[p['rule']][0]) if str(rules[p['rule']][0]).isdigit() else 'EP' for p in row['parts']]
            add(f'S{lot}Q{n}',f'series-{lot}-{n}',f'Série {lot}','/'.join(p['choices'][p['start']] for p in row['parts']),tags,row)
    topics={key:value for key,value in topics.items() if any(key in q['notions'] for q in questions.values())}
    result={'slug':slug,'section':TITLES[slug],'notions':topics,'questions':questions}
    result['revision']=revision(result);return result

def write_catalog(root):
    catalogs={slug:section_catalog(slug) for slug in TITLES if slug!='correction-epreuves'}
    (root/'outils/bilan-classe/catalogue.json').write_text(json.dumps(abbreviation_catalog(),ensure_ascii=False,indent=2)+'\n')
    (root/'outils/bilan-classe/catalogues.json').write_text(json.dumps({'sections':catalogs},ensure_ascii=False,indent=2)+'\n')
    return catalogs
