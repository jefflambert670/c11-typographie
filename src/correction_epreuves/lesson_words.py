import json

# Page 1, « changer un mot ». The original mark is a filled polygon, not a stroked outline.
WORD_SIGN = '''<svg class="c11-word-sign" viewBox="174.5002 254 18.18 10" preserveAspectRatio="none" aria-hidden="true" focusable="false"><path d="M191.8242 255.2022 L191.8242 258.6532 L175.3612 258.6532 L175.3612 255.2022 L174.5002 255.2022 L174.5002 263.1942 L175.3612 263.1942 L175.3612 259.4322 L191.8242 259.4322 L191.8242 263.1942 L192.6802 263.1942 L192.6802 255.2022 Z" fill="rgb(89.8%,13.3%,21.6%)" stroke="none"/></svg>'''

# Page 1, « enlever un mot », preserving both original components.
DELETE_WORD_SIGN = '''<svg class="c11-delete-word-sign" viewBox="498 244 38 21" aria-hidden="true" focusable="false"><path d="M517.0878 254.2023 L517.0878 257.6533 L500.6248 257.6533 L500.6248 254.2023 L499.7638 254.2023 L499.7638 262.1943 L500.6248 262.1943 L500.6248 258.4323 L517.0878 258.4323 L517.0878 262.1943 L517.9438 262.1943 L517.9438 254.2023 Z" fill="rgb(89.8%,13.3%,21.6%)" stroke="none"/><path d="M522.9223 263.7689 C525.4233 260.7369 529.8963 255.2409 530.4243 251.5369 C530.8623 248.4609 526.6733 247.1129 526.0983 249.8729 C525.4973 252.7569 528.6043 252.6259 530.4243 251.5369 C533.0453 249.9699 534.6243 245.0679 534.6243 245.0679" fill="none" stroke="rgb(89.8%,13.3%,21.6%)" stroke-width="0.85" pathLength="1"/></svg>'''

# Page 1, « insérer un mot », original line coordinates.
INSERT_WORD_SIGN = '''<svg class="c11-insert-sign" viewBox="343 248 8 18" aria-hidden="true" focusable="false"><path d="M346.8065 249.4589 L344.6545 264.7689" fill="none" stroke="rgb(89.8%,13.3%,21.6%)" stroke-width="0.85" pathLength="1"/><path d="M345.3601 259.7505 L348.5521 264.7685" fill="none" stroke="rgb(89.8%,13.3%,21.6%)" stroke-width="0.85" pathLength="1"/></svg>'''

STYLE = '''
.c11-word-sign{display:block;width:1.9em;height:1.045em;overflow:visible;flex-shrink:0}
.c11-delete-word-sign{display:block;width:3.2em;height:1.768em;overflow:visible;flex-shrink:0}
.l4-target{position:relative;display:inline-block;white-space:nowrap;line-height:1.8;border-radius:3px}
#l4-paper .l4-target{background:#fff0c9}
#c11-lesson-words[data-stage="3"] #l4-paper .l4-target{background:#e2f3e9}
.l4-target-mark{position:absolute;left:-.03em;top:.72em;width:calc(100% + .06em);opacity:0;clip-path:inset(0 100% 0 0);transition:opacity .1s,clip-path .65s ease}
.l4-target-mark .c11-word-sign{width:100%;height:.58em}
#c11-lesson-words[data-stage="1"] .l4-target-mark,#c11-lesson-words[data-stage="2"] .l4-target-mark{opacity:1;clip-path:inset(0)}
.l4-static-word{position:absolute;left:-.03em;top:.72em;width:calc(100% + .06em)!important;height:.58em}
.l4-gap{position:relative;display:inline-block;white-space:pre;line-height:1.8}
.l4-in-text{position:absolute;left:calc(50% + .141em);top:.23em;transform:translateX(-50%);opacity:0}
#c11-lesson-words[data-stage="1"] .l4-in-text,#c11-lesson-words[data-stage="2"] .l4-in-text{opacity:1}
.l4-in-text path{stroke-dasharray:1;stroke-dashoffset:1;transition:stroke-dashoffset .75s ease}
#c11-lesson-words[data-stage="1"] .l4-in-text path,#c11-lesson-words[data-stage="2"] .l4-in-text path{stroke-dashoffset:0}
.l4-static-insert{position:absolute;left:calc(50% + .141em);top:.23em;transform:translateX(-50%)}
#c11-lesson-words[data-stage="3"] #l4-added{background:#e2f3e9;border-radius:3px}
#l4-paper .c11-proof{grid-template-columns:minmax(0,1fr) 175px}
#l4-paper .c11-margin-entry{font-size:1.65rem;gap:10px}
#l4-paper .c11-margin-entry .c11-delete-word-sign{font-size:1.45rem}
.l4-exercise-grid{grid-template-columns:minmax(0,1fr) 145px}
#l4-question h2{font-size:1.25rem;line-height:1.4;letter-spacing:0}
#l4-demo,#l4-quiz,#l4-question h2{scroll-margin-top:100px}
.l4-exercise-grid .c11-exercise-replacement{font-size:1.35rem;gap:8px}
.l4-exercise-grid .c11-delete-word-sign{font-size:1.1rem}
.l4-option-annotation{display:flex;align-items:center;gap:12px;min-height:48px;margin-top:10px;font:1.5rem Georgia,'Times New Roman',serif;color:#ae2536}
.l4-sign-alone{font-size:1.8rem}
@media(max-width:650px){#l4-paper .c11-proof{grid-template-columns:minmax(0,1fr) 90px}#l4-paper .c11-margin{padding-left:12px}#l4-paper .c11-margin-entry{font-size:1.1rem;gap:7px}#l4-paper .c11-margin-entry .c11-delete-word-sign{font-size:1.05rem}.l4-exercise-grid{grid-template-columns:minmax(0,1fr) 105px}.l4-exercise-grid .c11-exercise-replacement{font-size:1.05rem;gap:7px}.l4-exercise-grid .c11-delete-word-sign{font-size:.95rem}#l4-demo,#l4-quiz,#l4-question h2{scroll-margin-top:110px}}
'''


def add_word_lesson(html, letter_sign):
    mark = WORD_SIGN.replace('class="c11-word-sign"', 'class="c11-word-sign l4-static-word"')
    insertion = INSERT_WORD_SIGN.replace('class="c11-insert-sign"', 'class="c11-insert-sign l4-static-insert"')

    def scene(kind='replace', prefix='Le ', target='chien', suffix=' dort.', replacement='chat', blank=False):
        if kind == 'insert':
            text = f'{prefix}{target}<span class="l4-gap"> {insertion}</span>{suffix}'
            margin = INSERT_WORD_SIGN+f'<span>{replacement}</span>'
            label = f'{prefix}{target} {suffix} Le signe d’insertion se trouve après {target}, avant {suffix.split()[0].rstrip(".")}. Dans la marge, le même signe est suivi de {replacement}.'
        else:
            text = f'{prefix}<span class="l4-target">{target}{mark}</span>{suffix}'
            margin = DELETE_WORD_SIGN if kind == 'remove' else WORD_SIGN+f'<span>{replacement}</span>'
            label = f'{prefix}{target}{suffix} Le mot {target} est marqué par un trait borné aux deux extrémités. Dans la marge, '+('le même trait est suivi du signe d’enlèvement.' if kind == 'remove' else f'le même trait est suivi du mot {replacement}.')
        if blank:
            margin = ''
            label = label.split(' Dans la marge,')[0]+' La marge est encore vide.'
        return f'''<div class="c11-exercise" role="img" aria-label="{label}"><div class="c11-exercise-grid l4-exercise-grid" aria-hidden="true"><p class="c11-exercise-line">{text}</p><div class="c11-exercise-margin"><span class="c11-exercise-label">Marge</span><div class="c11-exercise-replacement">{margin}</div></div></div></div>'''

    questions = [
        dict(q='Que repère ce trait borné aux deux extrémités?',
             visual=f'<div class="c11-exercise c11-sign-only"><span class="l4-sign-alone" role="img" aria-label="Trait de repérage d’un mot entier, borné aux deux extrémités.">{WORD_SIGN}</span><p>Le signe utilisé sur un mot entier.</p></div>',
             a=['Une seule lettre', 'Un mot entier à remplacer ou à enlever', 'Un espace à ajouter'], ok=1,
             why='Ce trait repère un mot entier. L’indication dans la marge précise s’il faut remplacer ce mot ou l’enlever.',
             hints=['Pour une seule lettre, les leçons précédentes utilisaient le trait oblique. Ici, le repérage couvre un mot entier.', '', 'Ce signe repère un mot déjà présent, et non un espace à ajouter.']),
        dict(q='Quel texte obtient-on en appliquant cette annotation?', visual=scene(),
             a=['Le chienchat dort.', 'Le chat dort.', 'Le dort.'], ok=1,
             why='Le mot « chat » dans la marge remplace le mot « chien » marqué dans le texte.',
             hints=['Le mot dans la marge remplace « chien ». Il ne s’ajoute pas après lui.', '', 'La marge donne un mot de remplacement. Il faut écrire « chat ».']),
        dict(q='Dans cette épreuve, que faut-il enlever?', visual=scene('remove',prefix='Le chat ',target='chat'),
             a=['Le premier « chat »', 'Les deux occurrences de « chat »', 'Seulement le deuxième « chat », celui qui est marqué'], ok=2,
             why='Le trait repère seulement le deuxième « chat ». Le signe d’enlèvement dans la marge demande de supprimer ce mot-là.',
             hints=['Le premier « chat » n’est pas marqué. Observe celui que traverse le trait.', 'Un seul mot est marqué. Le premier « chat » doit rester.', '']),
        dict(q='Quelle insertion est demandée par cette annotation?', visual=scene('insert',prefix='Le ',target='chat',suffix='dort.',replacement='noir'),
             a=['Ajouter « noir » entre « chat » et « dort »', 'Remplacer « chat » par « noir »', 'Ajouter « noir » après « dort »'], ok=0,
             why='Le signe d’insertion indique l’endroit entre « chat » et « dort ». La marge donne le mot à ajouter : « noir ».',
             hints=['', 'Le signe d’insertion se place entre les mots. Il ne barre pas « chat » pour le remplacer.', 'Le signe est placé avant « dort ». Le mot doit être ajouté à cet endroit.']),
        dict(q='Tu veux remplacer tout le mot « chat » par « chien ». Quelle annotation faut-il mettre dans la marge?', visual=scene(target='chat',replacement='chien',blank=True),
             a=['Un trait de repérage d’une lettre suivi de « chien »', 'Le signe d’insertion suivi de « chien »', 'Le trait de repérage d’un mot suivi de « chien »'],
             annotations=[letter_sign.replace('class="c11-trace"','class="c11-quiz-sign"')+'<span>chien</span>', INSERT_WORD_SIGN+'<span>chien</span>', WORD_SIGN+'<span>chien</span>'], ok=2,
             why='Pour remplacer un mot entier, on reprend son trait de repérage dans la marge, puis on écrit le mot de remplacement « chien ».',
             hints=['Le trait oblique correspond au repérage d’une lettre. Ici, la correction porte sur le mot entier.', 'L’insertion ajoute un mot. Ici, « chien » doit remplacer « chat ».', '']),
        dict(q='Applique la méthode à cette nouvelle phrase. Quel texte est demandé?', visual=scene(prefix='Le ',target='lapin',suffix=' court.',replacement='chien'),
             a=['Le lapin chien court.', 'Le chien court.', 'Le court.'], ok=1,
             why='On remplace le mot « lapin » marqué par « chien », comme l’indique la marge. Le texte devient « Le chien court. ».',
             hints=['« Chien » remplace « lapin ». Les deux mots ne restent pas ensemble dans le texte.', '', 'La marge contient « chien » : ce mot doit prendre la place de « lapin ».'])
    ]

    lesson = f'''
<section id="c11-lesson-words" class="c11-lesson-panel l2" role="tabpanel" aria-labelledby="c11-tab-words" tabindex="0" data-stage="0" hidden>
 <div id="l4-demo"><p class="c11-kicker">Leçon 4 · Reconnaître les signes</p><h2 id="l4-title" tabindex="-1">Corriger des mots</h2>
  <p class="l2-intro">Tu corriges maintenant un mot entier. Observe comment le remplacer, l’enlever ou en ajouter un. Lis chaque fois ce que la marge demande.</p>
  <div class="l2-cases" role="group" aria-label="Intervention à observer"><button class="l2-case" data-word-case="replace" aria-pressed="true">Remplacer un mot</button><button class="l2-case" data-word-case="remove" aria-pressed="false">Enlever un mot</button><button class="l2-case" data-word-case="insert" aria-pressed="false">Ajouter un mot</button></div>
  <ol class="c11-steps" aria-label="Étapes de la démonstration"><li><button class="c11-step" data-l4-step="0" aria-current="step"><span>1</span>Lire la demande</button></li><li><button class="c11-step" data-l4-step="1"><span>2</span>Marquer le texte</button></li><li><button class="c11-step" data-l4-step="2"><span>3</span>Compléter la marge</button></li><li><button class="c11-step" data-l4-step="3"><span>4</span>Lire le résultat</button></li></ol>
  <div class="c11-paper" id="l4-paper" role="img" aria-label="Le chien dort. Le mot chien doit être remplacé par chat."><div class="c11-paper-head"><span id="l4-paper-case">Épreuve · Remplacement d’un mot</span><span id="l4-paper-status" class="c11-paper-status">Texte à corriger</span></div><div class="c11-proof" aria-hidden="true"><div class="c11-copy"><p class="c11-sentence" id="l4-sentence"></p></div><aside class="c11-margin"><p class="c11-margin-label">Marge</p><div id="l4-margin" class="c11-margin-entry"></div></aside></div></div>
  <div class="c11-explanation" aria-live="polite" aria-atomic="true"><h3 id="l4-step-title">1. Lire la correction demandée</h3><p id="l4-step-description">On veut remplacer le mot « chien » par « chat » dans la phrase « Le chien dort. ».</p></div>
  <div class="c11-controls" role="group" aria-label="Commandes de la démonstration"><button id="l4-previous" class="c11-control" disabled>Précédent</button><button id="l4-next" class="c11-control c11-forward">Suivant</button><button id="l4-replay" class="c11-control">Rejouer</button><button id="l4-pause" class="c11-control" hidden>Pause</button></div><p id="l4-timing" class="c11-timing">Étape 1 sur 4 · À ton rythme.</p>
  <p class="l2-note" id="l4-note">Le trait, avec un petit trait vertical à chaque bout, montre le mot entier à corriger. Le mot écrit dans la marge doit le remplacer.</p>
  <div class="c11-bottom"><p>Compare les trois exemples, puis passe aux exercices.</p><button id="l4-start" class="c11-start">Passer aux exercices</button></div>
  <details class="c11-source"><summary>Référence des signes</summary><p>Tracés extraits de la page 1 de <cite>C10-correction-et-signes-DIV-2025.pdf</cite>, Département d’infographie de Verdun, 2025, rubriques « changer un mot », « enlever un mot » et « insérer un mot ». Chaque tracé a été examiné visuellement. Dans le texte, la longueur du repérage est adaptée au mot concerné.</p></details>
 </div>
 <div id="l4-quiz" class="c11-quiz" hidden><button id="l4-review" class="c11-review">Revoir les exemples</button><p class="c11-quiz-intro">Six questions pour reconnaître les interventions sur un mot entier. La dernière reprend la méthode avec une nouvelle phrase.</p><div class="panel"><div class="progress"><div id="l4-bar" style="width:0%"></div></div><p id="l4-count" class="small"></p><div id="l4-question"></div><div id="l4-options"></div><p id="l4-feedback" class="l2-feedback" aria-live="polite"></p><button id="l4-question-next" class="primary" disabled>Question suivante</button></div></div>
 <div class="c11-lesson-footer"><button class="c11-control" data-lesson-link="insert">Revoir ajouter une lettre</button><span class="muted small">Les onglets conservent ta place pendant cette visite.</span></div>
</section>
'''

    tab = '<button id="c11-tab-words" class="c11-lesson-tab" role="tab" aria-selected="false" aria-controls="c11-lesson-words" tabindex="-1" data-lesson="words"><span class="c11-lesson-number">4</span><span>Corriger des mots</span><span id="c11-words-done" class="c11-lesson-badge" hidden>Terminé</span></button>'
    html = html.replace('</nav>',tab+'</nav>',1)
    html = html.replace('<span class="muted small">Les onglets conservent ta place pendant cette visite.</span></div>\n</section>', '<button class="c11-control c11-forward" data-lesson-link="words">Leçon suivante : corriger des mots</button></div>\n</section>',1)
    html = html.replace('<footer class="c11-roadmap">', lesson+'<footer class="c11-roadmap">',1)
    html = html.replace('corriger des mots, régler les espaces', 'régler les espaces',1)
    html = html.replace("insert:'ajouter-une-lettre'}", "insert:'ajouter-une-lettre',words:'corriger-des-mots'}",1)
    html = html.replace('const positions={method:0,letters:0,insert:0};', 'const positions={method:0,letters:0,insert:0,words:0};',1)
    html = html.replace("['question','l2-question','l3-question']", "['question','l2-question','l3-question','l4-question']",1)
    html = html.replace('</style>',STYLE+'</style>',1)

    data = {'questions':questions,'wordSign':WORD_SIGN,'deleteWordSign':DELETE_WORD_SIGN,'insertWordSign':INSERT_WORD_SIGN}
    script = r'''
<script>
(()=>{
 const data=WORD_DATA,root=document.getElementById('c11-lesson-words'),el=id=>document.getElementById('l4-'+id);
 const cases={replace:{prefix:'Le ',word:'chien',suffix:' dort.',corrected:'chat',final:'Le chat dort.',type:'Remplacement d’un mot',note:'Le trait, avec un petit trait vertical à chaque bout, montre le mot entier à corriger. Le mot écrit dans la marge doit le remplacer.',steps:[['Lire la correction demandée','On veut remplacer le mot « chien » par « chat » dans la phrase « Le chien dort. ».'],['Marquer le mot entier','On place le signe sur tout le mot « chien ». Les petits traits aux deux bouts montrent où le mot commence et finit.'],['Compléter la marge','On reprend le même repérage dans la marge, puis on écrit « chat », le mot de remplacement.'],['Lire le résultat','Le mot « chat » remplace « chien ». Le texte devient « Le chat dort. ».']]},remove:{prefix:'Le chat ',word:'chat',suffix:' dort.',corrected:'',final:'Le chat dort.',type:'Enlèvement d’un mot',note:'Dans la marge, le signe est suivi du signe d’enlèvement. Il faut enlever seulement le mot marqué dans le texte.',steps:[['Repérer le mot en trop','Le mot « chat » est répété dans « Le chat chat dort. ». On veut enlever le deuxième « chat ».'],['Marquer seulement le mot à enlever','On trace le repérage sur le deuxième « chat ». Le premier « chat » doit rester.'],['Compléter la marge','Dans la marge, recopie le signe du mot, puis ajoute le signe d’enlèvement. Il n’y a rien à écrire à la place du mot.'],['Lire le résultat','On enlève seulement le mot marqué. Le texte devient « Le chat dort. », avec une seule espace entre les mots.']]},insert:{prefix:'Le chat',word:'',suffix:'dort.',corrected:'noir ',final:'Le chat noir dort.',type:'Insertion d’un mot',note:'Le signe d’insertion est le même que pour une lettre. Dans la marge, on écrit cette fois un mot entier.',steps:[['Lire la correction demandée','On veut ajouter le mot « noir » entre « chat » et « dort » dans « Le chat dort. ».'],['Marquer l’endroit de l’ajout','On place le signe d’insertion entre les deux mots, à l’endroit où « noir » doit être ajouté.'],['Compléter la marge','On reprend le signe d’insertion dans la marge, suivi du mot « noir ». Les mots déjà présents restent dans le texte.'],['Lire le résultat','On ajoute le mot demandé : « Le chat noir dort. ». Les mots sont séparés par une seule espace.']]}};
 let which='replace',stage=0,timer=null,playing=false,index=0,score=0,tries=0,answered=false;
 function stop(){clearTimeout(timer);timer=null;playing=false;el('pause').hidden=true;}
 function setExample(){
  const c=cases[which];
  if(which==='insert'){
   el('sentence').innerHTML=c.prefix+'<span class="l4-gap"> <span class="l4-in-text">'+data.insertWordSign+'</span></span><span id="l4-added"></span>'+c.suffix;
   el('margin').innerHTML=data.insertWordSign+'<span>noir</span>';
  }else{
   el('sentence').innerHTML='<span id="l4-prefix"></span><span class="l4-target"><span id="l4-word"></span><span class="l4-target-mark">'+data.wordSign+'</span></span>'+c.suffix;
   el('margin').innerHTML=which==='replace'?data.wordSign+'<span>chat</span>':data.deleteWordSign;
  }
 }
 function render(){
  const c=cases[which];root.dataset.stage=String(stage);
  if(which==='insert')el('added').textContent=stage===3?c.corrected:'';
  else{el('prefix').textContent=which==='remove'&&stage===3?'Le chat':c.prefix;el('word').textContent=stage===3?c.corrected:c.word;}
  el('paper-case').textContent='Épreuve · '+c.type;el('paper-status').textContent=stage===3?'Texte corrigé':stage===2?'Épreuve annotée':'Texte à corriger';
  const original=which==='insert'?c.prefix+' '+c.suffix:c.prefix+c.word+c.suffix;
  const location=which==='insert'?'Le signe d’insertion est placé entre chat et dort.':`Le mot ${c.word}, ${which==='remove'?'la deuxième occurrence, ':''}est repéré par un trait borné aux deux extrémités.`;
  const margin=which==='replace'?'Le même trait est suivi de chat dans la marge.':which==='remove'?'Le même trait est suivi du signe d’enlèvement dans la marge.':'Le même signe d’insertion est suivi de noir dans la marge.';
  el('paper').setAttribute('aria-label',stage===3?'Texte corrigé : '+c.final:`Texte à corriger : ${original} ${stage>=1?location:''} ${stage===2?margin:''}`);
  root.querySelectorAll('[data-word-case]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.wordCase===which)));
  root.querySelectorAll('[data-l4-step]').forEach(b=>{if(Number(b.dataset.l4Step)===stage)b.setAttribute('aria-current','step');else b.removeAttribute('aria-current')});
  el('step-title').textContent=`${stage+1}. ${c.steps[stage][0]}`;el('step-description').textContent=c.steps[stage][1];el('note').textContent=c.note;
  el('previous').disabled=stage===0;el('next').disabled=stage===3;el('timing').textContent=`Étape ${stage+1} sur 4 · ${playing?'Lecture en cours, 6 secondes par étape.':'À ton rythme.'}`;
 }
 function choose(value){stop();which=value;stage=0;setExample();render();}
 function step(next){stop();stage=Math.max(0,Math.min(3,next));render();}
 function advance(){if(!playing)return;if(stage===3){stop();render();return;}stage++;render();timer=setTimeout(advance,6000);}
 root.querySelectorAll('[data-word-case]').forEach(b=>b.onclick=()=>choose(b.dataset.wordCase));root.querySelectorAll('[data-l4-step]').forEach(b=>b.onclick=()=>step(Number(b.dataset.l4Step)));
 el('previous').onclick=()=>step(stage-1);el('next').onclick=()=>step(stage+1);
 el('replay').onclick=()=>{stop();stage=0;playing=true;render();el('pause').hidden=false;el('pause').focus();timer=setTimeout(advance,6000);};el('pause').onclick=()=>{stop();render();el('replay').focus();};
 el('start').onclick=()=>{stop();el('demo').hidden=true;el('quiz').hidden=false;const h=el('question').querySelector('h2');h.tabIndex=-1;h.focus({preventScroll:true});el('quiz').scrollIntoView({block:'start'});};
 el('review').onclick=()=>{stop();el('quiz').hidden=true;el('demo').hidden=false;render();el('title').focus({preventScroll:true});el('demo').scrollIntoView({block:'start'});};
 function show(){
  if(index===data.questions.length){el('count').textContent='Parcours terminé';el('bar').style.width='100%';el('question').innerHTML=`<h2>Résultat : ${score} / ${data.questions.length}</h2><p>${score===data.questions.length?'Tu as reconnu et appliqué les corrections sur les mots au premier essai.':'Revois les exemples, puis recommence pour distinguer les trois interventions.'}</p>`;el('options').replaceChildren();el('feedback').textContent='';el('question-next').textContent='Recommencer';el('question-next').disabled=false;document.getElementById('c11-words-done').hidden=false;return;}
  const q=data.questions[index];tries=0;answered=false;el('count').textContent=`Question ${index+1} sur ${data.questions.length}`;el('bar').style.width=`${index/data.questions.length*100}%`;el('question').innerHTML=`<h2>${q.q}</h2>${q.visual}`;el('options').replaceChildren();el('feedback').textContent='';el('question-next').disabled=true;el('question-next').textContent=index===data.questions.length-1?'Voir le résultat':'Question suivante';
  q.a.forEach((answer,i)=>{const b=document.createElement('button');b.className='l2-option l4-option';const label=document.createElement('span');label.textContent=answer;b.append(label);if(q.annotations){const annotation=document.createElement('span');annotation.className='l4-option-annotation';annotation.setAttribute('aria-hidden','true');annotation.innerHTML=q.annotations[i];b.append(annotation);}b.onclick=()=>{if(answered)return;tries++;if(i===q.ok){answered=true;if(tries===1)score++;b.classList.add('correct');el('feedback').textContent='Bonne réponse. '+q.why;el('question-next').disabled=false;el('options').querySelectorAll('button').forEach(x=>x.disabled=true);}else{b.classList.add('wrong');b.disabled=true;el('feedback').textContent='Pas tout à fait. '+q.hints[i];}};el('options').append(b);});
 }
 el('question-next').onclick=()=>{if(index===data.questions.length){index=0;score=0;}else index++;show();};
 document.addEventListener('c11-lesson-change',event=>{if(event.detail.id!=='words'&&playing){stop();render();}});document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing){stop();render();}});
 setExample();render();show();
})();
</script>
'''.replace('WORD_DATA',json.dumps(data,ensure_ascii=False))
    return html.replace('</body>',script+'</body>',1)
