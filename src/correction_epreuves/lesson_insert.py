import json

# Exact line segments from page 1, « insérer une lettre ou un caractère ».
INSERT_SIGN = '''<svg class="c11-insert-sign" viewBox="267 248 8 18" aria-hidden="true" focusable="false"><path d="M271.161 249.4589 L269.009 264.7689" fill="none" stroke="rgb(89.8%,13.3%,21.6%)" stroke-width="0.85" pathLength="1"/><path d="M269.7146 259.7505 L272.9066 264.7685" fill="none" stroke="rgb(89.8%,13.3%,21.6%)" stroke-width="0.85" pathLength="1"/></svg>'''

STYLE = r'''
.c11-lesson-tabs{overflow-x:auto;scrollbar-width:thin}
.c11-lesson-tab{flex:0 0 auto}
.c11-insert-sign{display:block;width:.689em;height:1.55em;overflow:visible;flex-shrink:0}
.l3-slot{position:relative;display:inline-block;line-height:1.8}
.l3-slot::before{content:'\200b'}
.l3-word{white-space:nowrap}
.l3-in-text{position:absolute;left:calc(50% + .11em);top:.23em;transform:translateX(-50%);opacity:0;transition:opacity .1s}
#c11-lesson-insert[data-stage="1"] .l3-in-text,#c11-lesson-insert[data-stage="2"] .l3-in-text{opacity:1}
#c11-lesson-insert .l3-in-text path{stroke-dasharray:1;stroke-dashoffset:1;transition:stroke-dashoffset .75s ease}
#c11-lesson-insert[data-stage="1"] .l3-in-text path,#c11-lesson-insert[data-stage="2"] .l3-in-text path{stroke-dashoffset:0}
#c11-lesson-insert[data-stage="3"] #l3-added{background:#e2f3e9;border-radius:3px}
#l3-demo,#l3-quiz,#l3-question h2{scroll-margin-top:100px}
#l3-question h2{font-size:1.25rem;line-height:1.4;letter-spacing:0}
.l3-sign-only{font-size:2rem}
.l3-static-insertion{position:absolute;left:calc(50% + .11em);top:.23em;transform:translateX(-50%)}
.l3-option-annotation{display:flex;align-items:center;gap:12px;margin-top:10px;min-height:48px;font:1.65rem Georgia,'Times New Roman',serif;color:#ae2536}
.l3-option-annotation .c11-delete-sign{font-size:1.05rem}
#l3-paper .c11-sentence{font-size:clamp(1.4rem,3.4vw,2.2rem)}
@media(max-width:650px){.c11-lesson-tab,.c11-lesson-tab:first-child{flex:0 0 auto;flex-wrap:nowrap;white-space:nowrap;align-items:center}.c11-lesson-tab{padding:12px 11px}.c11-lesson-tabs{gap:7px}#l3-demo,#l3-quiz,#l3-question h2{scroll-margin-top:110px}}
'''


def add_insert_lesson(html, replace_sign, delete_sign):
    static_replace = replace_sign.replace('class="c11-trace"', 'class="c11-quiz-sign"')
    in_text = INSERT_SIGN.replace('class="c11-insert-sign"', 'class="c11-insert-sign l3-static-insertion"')

    def scene(prefix='Le ', left='c', right='at', suffix=' dort.', margin='h'):
        label = f'{prefix}{left}{right}{suffix} Le signe d’insertion est placé entre {left[-1]} et {right[0]}.'
        if margin:
            label += f' Dans la marge, le même signe est suivi de {margin}.'
        else:
            label += ' La marge est encore vide.'
        annotation = INSERT_SIGN+f'<span>{margin}</span>' if margin else ''
        return f'''<div class="c11-exercise" role="img" aria-label="{label}"><div class="c11-exercise-grid" aria-hidden="true"><p class="c11-exercise-line">{prefix}<span class="l3-word">{left}<span class="l3-slot">{in_text}</span>{right}</span>{suffix}</p><div class="c11-exercise-margin"><span class="c11-exercise-label">Marge</span><div class="c11-exercise-replacement">{annotation}</div></div></div></div>'''

    questions = [
        dict(q='Que demande ce signe?',
             visual=f'<div class="c11-exercise c11-sign-only"><span class="l3-sign-only" role="img" aria-label="Le signe d’insertion montré dans la démonstration.">{INSERT_SIGN}</span><p>Le signe utilisé pour la nouvelle leçon.</p></div>',
             a=['Remplacer une lettre', 'Enlever une lettre', 'Insérer une lettre ou un caractère'], ok=2,
             why='Ce signe indique une insertion. On ajoute une lettre à l’endroit marqué, en gardant les lettres déjà présentes.',
             hints=['Le signe d’insertion se place entre les lettres. Il ne barre pas une lettre à remplacer.', 'Il faut garder les lettres déjà présentes. Le signe demande un ajout.', '']),
        dict(q='À quel endroit faut-il ajouter la lettre?', visual=scene(margin=''),
             a=['Entre le c et le a', 'À la place du c', 'Après le t'], ok=0,
             why='Le signe d’insertion est placé entre le c et le a. Il indique l’endroit précis où ajouter la lettre.',
             hints=['', 'Le c doit rester. La nouvelle lettre s’ajoute après lui, avant le a.', 'Le signe est placé avant le a, et non après le t.']),
        dict(q='Quelle annotation faut-il écrire dans la marge pour ajouter h à cet endroit?', visual=scene(margin=''),
             a=['Un trait de repérage suivi de h', 'Le même signe d’insertion suivi de h', 'Le signe d’enlèvement'],
             annotations=[static_replace+'<span>h</span>', INSERT_SIGN+'<span>h</span>', delete_sign], ok=1,
             why='On reprend le signe d’insertion dans la marge, suivi de h, la lettre à ajouter.',
             hints=['Le trait seul repère une lettre à remplacer ou à enlever. Ici, il faut reprendre le signe d’insertion.', '', 'Le signe d’enlèvement demande de supprimer. Ici, il faut ajouter h.']),
        dict(q='Quel texte obtient-on après cette insertion?', visual=scene(),
             a=['Le cat dort.', 'Le hcat dort.', 'Le chat dort.'], ok=2,
             why='On ajoute h entre c et a. Aucune lettre n’est enlevée : « Le chat dort. ».',
             hints=['Le h demandé dans la marge n’a pas encore été ajouté.', 'Le h doit être placé entre c et a, et non avant le c.', '']),
        dict(q='Applique la méthode à ce nouveau mot. Quel texte est demandé?', visual=scene(prefix='La ', left='po', right='te', suffix=' est ouverte.', margin='r'),
             a=['La pote est ouverte.', 'La porte est ouverte.', 'La prte est ouverte.'], ok=1,
             why='On ajoute r entre o et t, en gardant les autres lettres. Le texte devient « La porte est ouverte. ».',
             hints=['La lettre r indiquée dans la marge n’a pas encore été ajoutée.', '', 'L’insertion n’enlève pas le o. Il faut ajouter r après le o.'])
    ]

    lesson = f'''
<section id="c11-lesson-insert" class="c11-lesson-panel l2" role="tabpanel" aria-labelledby="c11-tab-insert" tabindex="0" data-stage="0" hidden>
 <div id="l3-demo">
  <p class="c11-kicker">Leçon 3 · Reconnaître les signes</p><h2 id="l3-title" tabindex="-1">Ajouter une lettre</h2>
  <p class="l2-intro">Cette fois, aucune lettre n’est à enlever ni à remplacer. Il manque une lettre : le signe d’insertion indique où l’ajouter, et la marge indique laquelle.</p>
  <ol class="c11-steps" aria-label="Étapes de la démonstration">
   <li><button class="c11-step" data-l3-step="0" aria-current="step"><span>1</span>Repérer l’oubli</button></li>
   <li><button class="c11-step" data-l3-step="1"><span>2</span>Marquer l’endroit</button></li>
   <li><button class="c11-step" data-l3-step="2"><span>3</span>Compléter la marge</button></li>
   <li><button class="c11-step" data-l3-step="3"><span>4</span>Lire le résultat</button></li>
  </ol>
  <div class="c11-paper" id="l3-paper" role="img" aria-label="Texte erroné : Le cat dort. Il manque h entre c et a.">
   <div class="c11-paper-head"><span>Épreuve · Insertion</span><span id="l3-paper-status" class="c11-paper-status">Texte erroné</span></div>
   <div class="c11-proof" aria-hidden="true"><div class="c11-copy"><p class="c11-sentence">Le <span class="l3-word">c<span class="l3-slot"><span id="l3-added"></span><span class="l3-in-text">{INSERT_SIGN}</span></span>at</span> dort.</p></div><aside class="c11-margin"><p class="c11-margin-label">Marge</p><div class="c11-margin-entry" id="l3-margin">{INSERT_SIGN}<span>h</span></div></aside></div>
  </div>
  <div class="c11-explanation" aria-live="polite" aria-atomic="true"><h3 id="l3-step-title">1. Repérer la lettre manquante</h3><p id="l3-step-description">Dans « cat », il manque h entre c et a pour écrire « chat ».</p></div>
  <div class="c11-controls" role="group" aria-label="Commandes de la démonstration"><button id="l3-previous" class="c11-control" disabled>Précédent</button><button id="l3-next" class="c11-control c11-forward">Suivant</button><button id="l3-replay" class="c11-control">Rejouer</button><button id="l3-pause" class="c11-control" hidden>Pause</button></div>
  <p id="l3-timing" class="c11-timing">Étape 1 sur 4 · À ton rythme.</p>
  <p class="l2-note">Le signe se place entre les lettres, à l’endroit de l’ajout. Dans la marge, le même signe est suivi de la lettre à insérer.</p>
  <div class="c11-bottom"><p>Lis le signe dans le texte et l’indication dans la marge.</p><button id="l3-start" class="c11-start">Passer aux exercices</button></div>
  <details class="c11-source"><summary>Référence du signe</summary><p>Les deux traits du signe proviennent de la page 1 de <cite>C10-correction-et-signes-DIV-2025.pdf</cite>, Département d’infographie de Verdun, 2025, rubrique « insérer une lettre ou un caractère ». Le tracé a été inspecté visuellement avant son intégration.</p></details>
 </div>
 <div id="l3-quiz" class="c11-quiz" hidden><button id="l3-review" class="c11-review">Revoir la démonstration</button><p class="c11-quiz-intro">Les premières questions reprennent l’ajout du h dans « chat ». À la fin, applique la même méthode à un nouveau mot.</p><div class="panel"><div class="progress"><div id="l3-bar" style="width:0%"></div></div><p id="l3-count" class="small"></p><div id="l3-question"></div><div id="l3-options"></div><p id="l3-feedback" class="l2-feedback" aria-live="polite"></p><button id="l3-question-next" class="primary" disabled>Question suivante</button></div></div>
 <div class="c11-lesson-footer"><button class="c11-control" data-lesson-link="letters">Revoir remplacer ou enlever</button><span class="muted small">Les onglets conservent ta place pendant cette visite.</span></div>
</section>
'''

    tab = '<button id="c11-tab-insert" class="c11-lesson-tab" role="tab" aria-selected="false" aria-controls="c11-lesson-insert" tabindex="-1" data-lesson="insert"><span class="c11-lesson-number">3</span><span>Ajouter une lettre</span><span id="c11-insert-done" class="c11-lesson-badge" hidden>Terminé</span></button>'
    html = html.replace('</nav>', tab+'</nav>', 1)
    html = html.replace('<footer class="c11-roadmap">', lesson+'<footer class="c11-roadmap">', 1)
    html = html.replace('ajouter une lettre, corriger des mots,', 'corriger des mots,', 1)
    html = html.replace('<span class="muted small">Les onglets conservent ta place pendant cette visite.</span></div>\n</section>', '<button class="c11-control c11-forward" data-lesson-link="insert">Leçon suivante : ajouter une lettre</button></div>\n</section>', 1)
    html = html.replace("const hashes={method:'methode',letters:'remplacer-enlever'};", "const hashes={method:'methode',letters:'remplacer-enlever',insert:'ajouter-une-lettre'};", 1)
    html = html.replace('const positions={method:0,letters:0};', 'const positions={method:0,letters:0,insert:0};', 1)
    html = html.replace("['question','l2-question']", "['question','l2-question','l3-question']", 1)
    html = html.replace('activeLesson=id;if(changed)window.scrollTo({top:positions[id]});', '''activeLesson=id;if(changed)window.scrollTo({top:positions[id]});
  const nav=document.querySelector('.c11-lesson-tabs'),selected=document.querySelector(`[data-lesson="${id}"]`);
  const navBox=nav.getBoundingClientRect(),tabBox=selected.getBoundingClientRect();
  nav.scrollLeft+=tabBox.left-navBox.left-(nav.clientWidth-tabBox.width)/2;''', 1)
    html = html.replace('</style>', STYLE+'</style>', 1)

    script = r'''
<script>
(()=>{
 const questions=INSERT_QUESTIONS;
 const root=document.getElementById('c11-lesson-insert'),el=id=>document.getElementById('l3-'+id);
 const steps=[['Repérer la lettre manquante','Dans « cat », il manque h entre c et a pour écrire « chat ».'],['Marquer l’endroit de l’ajout','On place le signe d’insertion entre c et a. Il indique où ajouter la lettre sans enlever les lettres voisines.'],['Compléter la marge','Dans la marge, on reprend le même signe d’insertion, puis on écrit h, la lettre à ajouter.'],['Lire le résultat','On ajoute h entre c et a : « Le chat dort. » Les lettres déjà présentes sont conservées.']];
 let stage=0,timer=null,playing=false,index=0,score=0,tries=0,answered=false;
 function stop(){clearTimeout(timer);timer=null;playing=false;el('pause').hidden=true;}
 function render(){
  root.dataset.stage=String(stage);el('added').textContent=stage===3?'h':'';
  el('paper-status').textContent=stage===3?'Texte corrigé':stage===2?'Épreuve annotée':'Texte erroné';
  el('paper').setAttribute('aria-label',stage===3?'Texte corrigé : Le chat dort.':`Texte erroné : Le cat dort. ${stage>=1?'Le signe d’insertion est placé entre c et a. ':''}${stage===2?'Dans la marge, le même signe est suivi de h.':''}`);
  root.querySelectorAll('[data-l3-step]').forEach(b=>{if(Number(b.dataset.l3Step)===stage)b.setAttribute('aria-current','step');else b.removeAttribute('aria-current')});
  el('step-title').textContent=`${stage+1}. ${steps[stage][0]}`;el('step-description').textContent=steps[stage][1];
  el('previous').disabled=stage===0;el('next').disabled=stage===3;
  el('timing').textContent=`Étape ${stage+1} sur 4 · ${playing?'Lecture en cours, 6 secondes par étape.':'À ton rythme.'}`;
 }
 function step(next){stop();stage=Math.max(0,Math.min(3,next));render();}
 function advance(){if(!playing)return;if(stage===3){stop();render();return;}stage++;render();timer=setTimeout(advance,6000);}
 el('previous').onclick=()=>step(stage-1);el('next').onclick=()=>step(stage+1);
 root.querySelectorAll('[data-l3-step]').forEach(b=>b.onclick=()=>step(Number(b.dataset.l3Step)));
 el('replay').onclick=()=>{stop();stage=0;playing=true;render();el('pause').hidden=false;el('pause').focus();timer=setTimeout(advance,6000);};
 el('pause').onclick=()=>{stop();render();el('replay').focus();};
 el('start').onclick=()=>{stop();el('demo').hidden=true;el('quiz').hidden=false;const h=el('question').querySelector('h2');h.tabIndex=-1;h.focus({preventScroll:true});el('quiz').scrollIntoView({block:'start'});};
 el('review').onclick=()=>{stop();el('quiz').hidden=true;el('demo').hidden=false;render();el('title').focus({preventScroll:true});el('demo').scrollIntoView({block:'start'});};
 function show(){
  if(index===questions.length){
   el('count').textContent='Parcours terminé';el('bar').style.width='100%';el('question').innerHTML=`<h2>Résultat : ${score} / ${questions.length}</h2><p>${score===questions.length?'Tu as reconnu et appliqué l’insertion au premier essai.':'Revois la démonstration, puis recommence pour consolider la méthode.'}</p>`;
   el('options').replaceChildren();el('feedback').textContent='';el('question-next').textContent='Recommencer';el('question-next').disabled=false;document.getElementById('c11-insert-done').hidden=false;return;
  }
  const q=questions[index];tries=0;answered=false;
  el('count').textContent=`Question ${index+1} sur ${questions.length}`;el('bar').style.width=`${index/questions.length*100}%`;
  el('question').innerHTML=`<h2>${q.q}</h2>${q.visual}`;el('options').replaceChildren();el('feedback').textContent='';
  el('question-next').disabled=true;el('question-next').textContent=index===questions.length-1?'Voir le résultat':'Question suivante';
  q.a.forEach((answer,i)=>{
   const b=document.createElement('button');b.className='l2-option l3-option';
   const label=document.createElement('span');label.textContent=answer;b.append(label);
   if(q.annotations){const annotation=document.createElement('span');annotation.className='l3-option-annotation';annotation.setAttribute('aria-hidden','true');annotation.innerHTML=q.annotations[i];b.append(annotation);}
   b.onclick=()=>{if(answered)return;tries++;if(i===q.ok){answered=true;if(tries===1)score++;b.classList.add('correct');el('feedback').textContent='Bonne réponse. '+q.why;el('question-next').disabled=false;el('options').querySelectorAll('button').forEach(x=>x.disabled=true);}else{b.classList.add('wrong');b.disabled=true;el('feedback').textContent='Pas tout à fait. '+q.hints[i];}};
   el('options').append(b);
  });
 }
 el('question-next').onclick=()=>{if(index===questions.length){index=0;score=0;}else index++;show();};
 document.addEventListener('c11-lesson-change',event=>{if(event.detail.id!=='insert'&&playing){stop();render();}});
 document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing){stop();render();}});
 show();render();
})();
</script>
'''.replace('INSERT_QUESTIONS', json.dumps(questions, ensure_ascii=False))
    return html.replace('</body>', script+'</body>', 1)
