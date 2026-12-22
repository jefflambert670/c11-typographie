"""Add reporting to the finished course without replacing its teaching engines."""
import json
import re
from report_catalog import TITLES, question_revision, revision

def attach_course(html):
    questions={};quizzes=[]
    scripts=re.findall(r'<script>(.*?)</script>',html,re.S)
    decoder=json.JSONDecoder()
    def value(script,name):
        match=re.search(r'const '+name+r'\s*=\s*',script)
        return decoder.raw_decode(script[match.end():])[0]
    def add_quiz(name,prefix,rows,tag,label):
        ids=[]
        for n,q in enumerate(rows,1):
            code=f'{tag}{n}';id=f'course-{name}-{n}';ids.append(id)
            questions[code]={'id':id,'group':label,'repere':f'Question {n}', 'notions':[tag], 'revision':question_revision('correction-epreuves',id,q)}
        quizzes.append({'name':name,'prefix':prefix,'ids':ids})
    add_quiz('method','',value(scripts[0],'items'),'ME','Méthode')
    add_quiz('letters','l2-',value(scripts[2],'data')['questions'],'LE','Lettres, remplacer ou enlever')
    add_quiz('insert','l3-',value(scripts[3],'questions'),'IN','Lettres, ajouter')
    add_quiz('words','l4-',value(scripts[4],'data')['questions'],'MO','Mots')
    for lesson in value(scripts[5],'lessons'):
        tag={'spaces':'ES','format':'MF','review':'RE'}[lesson['id']]
        add_quiz(lesson['id'],'study-'+lesson['id']+'-',lesson['questions'],tag,{'spaces':'Espaces','format':'Mise en forme','review':'Révision'}[lesson['id']])
    data=value(scripts[-1],'DATA')
    questions['WP1']={'id':'workshop-1','group':'Atelier pratique','repere':'Sept corrections','notions':['AT'],'revision':revision(data)}
    config={'slug':'correction-epreuves','section':TITLES['correction-epreuves'],'mount':'main',
            'notions':{'ME':'Méthode et reports','LE':'Remplacer ou enlever une lettre','IN':'Ajouter une lettre',
                       'MO':'Corriger les mots','ES':'Signes des espaces','MF':'Indications de mise en forme',
                       'RE':'Révision des signes','AT':'Texte et marges de l’atelier'},'questions':questions,'quizzes':quizzes}
    config['revision']=revision(config)
    payload=json.dumps(config,ensure_ascii=False).replace('<','\\u003c')
    before='<script type="application/json" id="c11-progress-config">'+payload+'</script><script src="../assets/c11-annotation.js?v=3"></script><script src="../assets/c11-progress.js?v=7"></script>'
    html=html.replace('<script>',before+'<script>',1)
    html=html.replace('</head>','<link rel="stylesheet" href="../assets/c11-pratique.css?v=4"><link rel="stylesheet" href="../assets/c11-progress.css?v=2"></head>',1)
    html=html.replace('</body>','<script defer src="../assets/c11-course-progress.js?v=2"></script></body>',1)
    return html,config
