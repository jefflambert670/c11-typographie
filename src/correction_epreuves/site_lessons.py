import json
from lesson_insert import add_insert_lesson
from lesson_words import add_word_lesson

# Page 1, first variant of « enlever une lettre »: original PDF vectors.
DELETE_SIGN = '''<svg class="c11-delete-sign" viewBox="410 239 22 24" aria-hidden="true" focusable="false"><path d="M414.8087 245.4589 L412.6567 260.7689" fill="none" stroke="rgb(89.8%,13.3%,21.6%)" stroke-width="0.85" pathLength="1"/><path d="M417.9356 259.7689 C420.4366 256.7369 424.9096 251.2409 425.4376 247.5369 C425.8756 244.4609 421.6866 243.1129 421.1116 245.8729 C420.5106 248.7569 423.6176 248.6259 425.4376 247.5369 C428.0586 245.9699 429.6376 241.0679 429.6376 241.0679" fill="none" stroke="rgb(89.8%,13.3%,21.6%)" stroke-width="0.85" pathLength="1"/></svg>'''

STYLE = '''
.c11-site-header{margin-bottom:20px}.c11-site-header h1{margin-bottom:10px}
.c11-site-header p{max-width:760px;margin:0;color:#536171}
.c11-lesson-tabs{position:sticky;top:0;z-index:5;display:flex;gap:6px;padding:12px 0;background:#f4f6f8;border-bottom:1px solid #ccd6df;margin:0 0 28px}
.c11-lesson-tab{display:flex;align-items:center;gap:10px;padding:14px 18px;text-align:left;border:1px solid #c5cfda;border-radius:9px;background:white;color:#33475c;font-weight:650;min-height:52px}
.c11-lesson-tab[aria-selected="true"]{color:white;background:#164d80;border-color:#164d80}
.c11-lesson-number{font-size:.85rem;opacity:.85}.c11-lesson-tab:focus-visible{outline:3px solid #a24f00;outline-offset:3px}
.c11-lesson-badge{font-size:.875rem;border:1px solid currentColor;border-radius:4px;padding:2px 6px;white-space:nowrap}
.c11-lesson-panel{--blue:#164d80;scroll-margin-top:100px;outline-offset:5px}
.c11-demo,.c11-quiz,#l2-demo,#l2-quiz,#question h2,#l2-question h2{scroll-margin-top:100px}
.c11-roadmap{padding:20px 0;margin-top:28px;border-top:1px solid #d9e0e7;font-size:.9rem;color:#536171;line-height:1.6}
.c11-roadmap p{margin:0}.c11-lesson-footer{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;border-top:1px solid #d9e0e7;padding-top:22px;margin-top:28px}
.c11-lesson-footer button{margin:0}.l2{--red:#ae2536;--blue:#164d80;max-width:1000px}
.l2 h2{font-size:clamp(1.6rem,4vw,2.2rem);margin:0 0 12px;line-height:1.2;letter-spacing:-.025em}
.l2 #l2-question h2{font-size:1.25rem;line-height:1.4;letter-spacing:0}
.l2-intro{max-width:740px;color:#536171;margin-bottom:22px}.l2 *{box-sizing:border-box}
.l2-cases{display:flex;gap:10px;margin:0 0 22px;flex-wrap:wrap}
.l2-case{padding:11px 18px;min-height:44px;border:1px solid #aab6c4;border-radius:9px;background:white;color:#182331;font-weight:650}
.l2-case[aria-pressed="true"]{border-color:#164d80;color:#164d80;background:#eaf2fa;box-shadow:inset 0 -3px #164d80}
.l2 button:focus-visible{outline:3px solid #a24f00;outline-offset:3px}
.l2 .c11-text-sign{opacity:0}.l2[data-stage="1"] .c11-text-sign,.l2[data-stage="2"] .c11-text-sign{opacity:1}
.l2[data-stage="2"] .c11-margin-entry{opacity:1;transform:translateY(0)}
.l2[data-stage="3"] .c11-letter{background:#e2f3e9}
.c11-delete-sign{display:block;width:1.895em;height:2.067em;overflow:visible;flex-shrink:0}
.l2 .c11-margin-entry{font-size:1.8rem;min-height:65px}
.l2 .c11-margin-entry .c11-delete-sign{font-size:1.7rem}
.l2 .c11-margin-entry path{stroke-dasharray:1;stroke-dashoffset:1;transition:stroke-dashoffset .75s ease}
.l2[data-stage="2"] .c11-margin-entry path{stroke-dashoffset:0}
.l2-note{padding:15px 18px;border-left:3px solid #164d80;background:#edf3f9;margin:20px 0;color:#33475c;line-height:1.6;font-size:.95rem}
.l2 .c11-exercise-replacement .c11-delete-sign{font-size:1.1rem}
.l2 .c11-exercise-margin{min-width:0}.l2 .c11-exercise-line{font-size:1.7rem}
.l2 .c11-exercise-letter.is-t .c11-overletter{top:.15em}
.l2 .c11-letter.is-t .c11-text-sign{top:.15em}
.l2 .c11-explanation{min-height:110px}
.l2-feedback{font-weight:600;min-height:3em;line-height:1.55}
.l2-option{display:block;text-align:left;width:100%;background:white;border:1px solid #aab6c4;border-radius:10px;padding:14px;margin:10px 0;color:#182331}
.l2-option:hover:not(:disabled),.l2-option:focus-visible{background:#eef5fc;border-color:#285c91}
.l2-option.correct{background:#e2f3e9;border-color:#278352}.l2-option.wrong{background:#fce9e9;border-color:#b64a4a}
.l2-option:disabled{cursor:default;opacity:1;-webkit-text-fill-color:currentColor}
@media(max-width:650px){.c11-lesson-tabs{gap:8px;padding:10px 0;margin-bottom:22px}.c11-lesson-tab{padding:12px 10px;flex:1;font-size:.875rem;gap:7px;align-items:flex-start;flex-wrap:wrap}.c11-lesson-tab:first-child{flex:.7}.c11-lesson-badge{font-size:.875rem}.l2 .c11-margin-entry{font-size:1.5rem;gap:8px}.l2 .c11-margin-entry .c11-delete-sign{font-size:1.35rem}.l2 .c11-explanation{min-height:165px}.l2 .c11-exercise-line{font-size:1.3rem}.l2 .c11-exercise-replacement .c11-delete-sign{font-size:.95rem}.c11-lesson-panel,.c11-demo,.c11-quiz,#l2-demo,#l2-quiz,#question h2,#l2-question h2{scroll-margin-top:110px}}
@media(prefers-reduced-motion:reduce){.l2 *{animation:none!important;transition:none!important}}
'''


def build_site(html, sign):
    static_sign = sign.replace('class="c11-trace"', 'class="c11-quiz-sign"')
    over_sign = static_sign.replace('class="c11-quiz-sign"', 'class="c11-quiz-sign c11-overletter"')

    def scene(before, letter, after, margin, label, is_t=False):
        kind = ' is-t' if is_t else ''
        return f'''<div class="c11-exercise" role="img" aria-label="{label}"><div class="c11-exercise-grid" aria-hidden="true"><p class="c11-exercise-line">{before}<span class="c11-exercise-letter{kind}">{letter}{over_sign}</span>{after}</p><div class="c11-exercise-margin"><span class="c11-exercise-label">Marge</span><div class="c11-exercise-replacement">{margin}</div></div></div></div>'''

    replace = scene('La for', 'e', 't est calme.', static_sign+'<span>ê</span>', 'La foret est calme. Le e est marqué. Dans la marge, le même trait est suivi de ê.')
    remove = scene('La vitr', 'r', 'ine attire les passants.', DELETE_SIGN, 'La vitrrine attire les passants. Le deuxième r est marqué. Dans la marge, le même trait est suivi du signe d’enlèvement.')
    alone = scene('La ram', 'm', 'pe est glissante.', '', 'La rammpe est glissante. Le deuxième m est marqué. La marge est vide.')
    transfer = scene('Le f', 'u', 'cteur dépose une lettre.', static_sign+'<span>a</span>', 'Le fucteur dépose une lettre. Le u est marqué. Dans la marge, le même trait est suivi de a.')
    apply_remove = scene('Le vill', 'l', 'age organise une fête.', DELETE_SIGN, 'Le villlage organise une fête. Un l est marqué et la marge demande de l’enlever.')
    questions = [
        dict(q='Que demande cette annotation dans la marge?', visual=replace,
             a=['Remplacer le e marqué par ê', 'Enlever le e marqué', 'Ajouter ê après le e'], ok=0,
             why='Le trait repère le e et la marge donne ê comme lettre de remplacement.',
             hints=['', 'La marge contient une lettre de remplacement, ê, et non le signe d’enlèvement.', 'La lettre ê remplace le e marqué. Elle ne s’ajoute pas après.']),
        dict(q='Quelle intervention cette annotation demande-t-elle?', visual=remove,
             a=['Remplacer le r marqué par un e', 'Enlever le r marqué', 'Ajouter un autre r'], ok=1,
             why='La boucle dans la marge est le signe d’enlèvement. Il faut enlever le r marqué.',
             hints=['Aucune lettre de remplacement n’est indiquée. La boucle demande un enlèvement.', '', 'La boucle dans la marge demande d’enlever la lettre marquée.']),
        dict(q='Quel texte obtient-on après cet enlèvement?', visual=apply_remove,
             a=['Le villlage organise une fête.', 'Le vilage organise une fête.', 'Le village organise une fête.'], ok=2,
             why='On enlève seulement le l marqué. Il reste deux l dans « village ».',
             hints=['La lettre marquée est encore présente.', 'Cette proposition enlève un l de trop.', '']),
        dict(q='Le trait dans le texte suffit-il à distinguer remplacement et enlèvement?', visual=alone,
             a=['Oui, ce trait veut toujours dire enlever', 'Non, il faut aussi lire l’indication dans la marge', 'Oui, ce trait veut toujours dire remplacer'], ok=1,
             why='Le trait indique la lettre concernée. La marge précise s’il faut la remplacer ou l’enlever.',
             hints=['Le même trait sert aussi à repérer une lettre à remplacer.', '', 'Le même trait sert aussi à repérer une lettre à enlever.']),
        dict(q='Applique la même méthode à ce nouvel exemple. Quel texte est demandé?', visual=transfer,
             a=['Le faucteur dépose une lettre.', 'Le fcteur dépose une lettre.', 'Le facteur dépose une lettre.'], ok=2,
             why='La marge demande de remplacer le u marqué par a. Le texte devient « Le facteur dépose une lettre. ».',
             hints=['Le a remplace le u; il ne s’ajoute pas à côté du u.', 'La marge contient a : il faut remplacer le u, et non seulement l’enlever.', ''])
    ]

    lesson = f'''
<section id="c11-lesson-letters" class="c11-lesson-panel l2" role="tabpanel" aria-labelledby="c11-tab-letters" tabindex="0" data-stage="0" hidden>
  <div id="l2-demo">
    <p class="c11-kicker">Leçon 2 · Reconnaître les signes</p>
    <h2 id="l2-title" tabindex="-1">Remplacer ou enlever une lettre</h2>
    <p class="l2-intro">Le même trait repère la lettre dans le texte. Pour savoir quoi faire, il faut aussi lire l’indication dans la marge. Compare les deux cas.</p>
    <div class="l2-cases" role="group" aria-label="Exemple à observer"><button class="l2-case" data-case="replace" aria-pressed="true">Remplacer une lettre</button><button class="l2-case" data-case="remove" aria-pressed="false">Enlever une lettre</button></div>
    <ol class="c11-steps" aria-label="Étapes de la démonstration">
      <li><button class="c11-step" data-l2-step="0" aria-current="step"><span>1</span>Repérer l’erreur</button></li>
      <li><button class="c11-step" data-l2-step="1"><span>2</span>Marquer le texte</button></li>
      <li><button class="c11-step" data-l2-step="2"><span>3</span>Lire la marge</button></li>
      <li><button class="c11-step" data-l2-step="3"><span>4</span>Lire le résultat</button></li>
    </ol>
    <div class="c11-paper" id="l2-paper" role="img" aria-label="Texte erroné : La foret est calme. Le e doit être remplacé par ê.">
      <div class="c11-paper-head"><span id="l2-paper-case">Épreuve · Remplacement</span><span id="l2-paper-status" class="c11-paper-status">Texte erroné</span></div>
      <div class="c11-proof" aria-hidden="true"><div class="c11-copy"><p class="c11-sentence"><span id="l2-before">La for</span><span class="c11-letter" id="l2-letter"><span id="l2-character">e</span><span class="c11-text-sign">{sign}</span></span><span id="l2-after">t est calme.</span></p></div><aside class="c11-margin"><p class="c11-margin-label">Marge</p><div class="c11-margin-entry" id="l2-margin">{sign}<span>ê</span></div></aside></div>
    </div>
    <div class="c11-explanation" aria-live="polite" aria-atomic="true"><h3 id="l2-step-title">1. Repérer l’erreur</h3><p id="l2-step-description">Dans « foret », il faut remplacer e par ê.</p></div>
    <div class="c11-controls" role="group" aria-label="Commandes de la démonstration"><button id="l2-previous" class="c11-control" disabled>Précédent</button><button id="l2-next" class="c11-control c11-forward">Suivant</button><button id="l2-replay" class="c11-control">Rejouer</button><button id="l2-pause" class="c11-control" hidden>Pause</button></div>
    <p id="l2-timing" class="c11-timing">Étape 1 sur 4 · À ton rythme.</p>
    <p class="l2-note">Une lettre écrite après le trait dans la marge indique un remplacement. Le signe avec une boucle indique un enlèvement.</p>
    <div class="c11-bottom"><p>Observe les deux exemples, puis vérifie si tu sais les distinguer.</p><button id="l2-start" class="c11-start">Passer aux exercices</button></div>
    <details class="c11-source"><summary>Référence des signes</summary><p>Tracés extraits de la page 1 de <cite>C10-correction-et-signes-DIV-2025.pdf</cite>, Département d’infographie de Verdun, 2025, rubriques « changer une lettre ou un caractère » et « enlever une lettre ». L’exemple utilise la première variante du signe d’enlèvement présentée dans le PDF.</p></details>
  </div>
  <div id="l2-quiz" class="c11-quiz" hidden><button id="l2-review" class="c11-review">Revoir les exemples</button><p class="c11-quiz-intro">Lis le signe dans le texte et l’indication dans la marge. Commence par reconnaître les signes déjà vus, puis applique-les à de nouvelles phrases.</p><div class="panel"><div class="progress"><div id="l2-bar" style="width:0%"></div></div><p id="l2-count" class="small"></p><div id="l2-question"></div><div id="l2-options"></div><p id="l2-feedback" class="l2-feedback" aria-live="polite"></p><button id="l2-question-next" class="primary" disabled>Question suivante</button></div></div>
  <div class="c11-lesson-footer"><button class="c11-control" data-lesson-link="method">Revoir la méthode</button><span class="muted small">Les onglets conservent ta place pendant cette visite.</span></div>
</section>
'''

    nav = '''<nav class="c11-lesson-tabs" role="tablist" aria-label="Leçons de correction d’épreuves"><button id="c11-tab-method" class="c11-lesson-tab" role="tab" aria-selected="true" aria-controls="c11-lesson-method" tabindex="0" data-lesson="method"><span class="c11-lesson-number">1</span><span>La méthode</span><span id="c11-method-done" class="c11-lesson-badge" hidden>Terminé</span></button><button id="c11-tab-letters" class="c11-lesson-tab" role="tab" aria-selected="false" aria-controls="c11-lesson-letters" tabindex="-1" data-lesson="letters"><span class="c11-lesson-number">2</span><span>Remplacer ou enlever</span><span id="c11-letters-done" class="c11-lesson-badge" hidden>Terminé</span></button></nav>'''
    header = '''<header class="c11-site-header"><h1>C11 | Correction d’épreuves</h1><p>Une leçon à la fois, avec des démonstrations et des exercices. Reviens aux leçons précédentes quand tu en as besoin.</p></header>'''
    old_header = '<h1>C11 | Comprendre la méthode de correction</h1><p class="muted">Observe la démonstration, puis réponds à cinq questions sur le même exemple de correction. Tu peux revoir la démonstration en tout temps.</p>'
    assert old_header in html
    html = html.replace(old_header, header + nav + '<section id="c11-lesson-method" class="c11-lesson-panel" role="tabpanel" aria-labelledby="c11-tab-method" tabindex="0">', 1)
    html = html.replace('<noscript>', '<div class="c11-lesson-footer"><span></span><button class="c11-control c11-forward" data-lesson-link="letters">Leçon suivante : remplacer ou enlever</button></div></section>' + lesson + '<footer class="c11-roadmap"><p><strong>Suite du parcours à construire :</strong> ajouter une lettre, corriger des mots, régler les espaces et les mises en forme, puis repérer et annoter des erreurs dans des textes.</p></footer><noscript>', 1)
    html = html.replace('</style>', STYLE+'</style>', 1)
    html = html.replace('<title>C11 | Comprendre la méthode de correction</title>', '<title>C11 | Correction d’épreuves</title>', 1)
    html = html.replace("  document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing){stop();render(stage);}});", "  document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing){stop();render(stage);}});\n  document.addEventListener('c11-lesson-change',event=>{if(event.detail.id!=='method'&&playing){stop();render(stage);}});", 1)

    data = {'questions': questions, 'sign': sign, 'deleteSign': DELETE_SIGN}
    script = r'''
<script>
(()=>{
 const data=LESSON_DATA;
 const root=document.getElementById('c11-lesson-letters');
 const el=id=>document.getElementById('l2-'+id);
 const states={replace:{before:'La for',letter:'e',after:'t est calme.',corrected:'ê',label:'remplacement',sentence:'La foret est calme.',final:'La forêt est calme.',steps:[['Repérer l’erreur','Dans « foret », il faut remplacer e par ê.'],['Marquer la lettre','Le trait repère le e à corriger. À lui seul, il ne dit pas encore quelle correction appliquer.'],['Lire l’indication dans la marge','Le même trait est suivi de ê dans la marge. Cette lettre indique le remplacement demandé.'],['Lire le résultat','On remplace e par ê : « La forêt est calme. » Les annotations ne font pas partie du texte final.']]},remove:{before:'La vitr',letter:'r',after:'ine attire les passants.',corrected:'',label:'enlèvement',sentence:'La vitrrine attire les passants.',final:'La vitrine attire les passants.',steps:[['Repérer l’erreur','Le mot « vitrrine » contient un r en trop. Il faut enlever le deuxième r.'],['Marquer la lettre','Le trait repère le deuxième r, celui qu’il faut enlever. Le premier r doit rester.'],['Lire l’indication dans la marge','On reprend le trait dans la marge, suivi du signe d’enlèvement avec une boucle. Il indique de supprimer la lettre marquée.'],['Lire le résultat','On enlève seulement le r marqué : « La vitrine attire les passants. » Le mot garde un seul r.']]}};
 let which='replace',stage=0,timer=null,playing=false,quizIndex=0,score=0,tries=0,answered=false;
 function stop(){clearTimeout(timer);timer=null;playing=false;el('pause').hidden=true;}
 function render(){
  const state=states[which];root.dataset.stage=String(stage);
  el('before').textContent=state.before;el('after').textContent=state.after;
  el('character').textContent=stage===3?state.corrected:state.letter;
  el('paper-case').textContent=which==='replace'?'Épreuve · Remplacement':'Épreuve · Enlèvement';
  el('paper-status').textContent=stage===3?'Texte corrigé':stage===2?'Épreuve annotée':'Texte erroné';
  const marginLabel=which==='replace'?'le même trait suivi de ê':'le même trait suivi du signe d’enlèvement';
  el('paper').setAttribute('aria-label',stage===3?`Texte corrigé : ${state.final}`:`Texte erroné : ${state.sentence} ${stage>=1?'Le trait repère la lettre '+state.letter+'. ':''}${stage===2?'Dans la marge, '+marginLabel+'.':''}`);
  root.querySelector('#l2-letter .c11-trace').classList.toggle('c11-drawn',stage===1||stage===2);
  root.querySelectorAll('[data-l2-step]').forEach(b=>{if(Number(b.dataset.l2Step)===stage)b.setAttribute('aria-current','step');else b.removeAttribute('aria-current')});
  root.querySelectorAll('[data-case]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.case===which)));
  el('step-title').textContent=`${stage+1}. ${state.steps[stage][0]}`;el('step-description').textContent=state.steps[stage][1];
  el('previous').disabled=stage===0;el('next').disabled=stage===3;
  el('timing').textContent=`Étape ${stage+1} sur 4 · ${playing?'Lecture en cours, 6 secondes par étape.':'À ton rythme.'}`;
 }
 function choose(next){stop();which=next;stage=0;el('margin').innerHTML=which==='replace'?data.sign+'<span>ê</span>':data.deleteSign;render();}
 function step(next){stop();stage=Math.max(0,Math.min(3,next));render();}
 function advance(){if(!playing)return;if(stage===3){stop();render();return;}stage++;render();timer=setTimeout(advance,6000);}
 el('previous').onclick=()=>step(stage-1);el('next').onclick=()=>step(stage+1);
 root.querySelectorAll('[data-l2-step]').forEach(b=>b.onclick=()=>step(Number(b.dataset.l2Step)));
 root.querySelectorAll('[data-case]').forEach(b=>b.onclick=()=>choose(b.dataset.case));
 el('replay').onclick=()=>{stop();stage=0;playing=true;render();el('pause').hidden=false;el('pause').focus();timer=setTimeout(advance,6000);};
 el('pause').onclick=()=>{stop();render();el('replay').focus();};
 el('start').onclick=()=>{stop();el('demo').hidden=true;el('quiz').hidden=false;const h=el('question').querySelector('h2');h.tabIndex=-1;h.focus();};
 el('review').onclick=()=>{stop();el('quiz').hidden=true;el('demo').hidden=false;render();el('title').focus();};
 function showQuiz(){
  if(quizIndex===data.questions.length){
   el('count').textContent='Parcours terminé';el('bar').style.width='100%';
   el('question').innerHTML=`<h2>Résultat : ${score} / ${data.questions.length}</h2><p>${score===data.questions.length?'Tu as distingué les deux interventions au premier essai.':'Revois les exemples, puis recommence pour distinguer les deux interventions.'}</p>`;
   el('options').replaceChildren();el('feedback').textContent='';el('question-next').textContent='Recommencer';el('question-next').disabled=false;
   document.getElementById('c11-letters-done').hidden=false;return;
  }
  const question=data.questions[quizIndex];tries=0;answered=false;
  el('count').textContent=`Question ${quizIndex+1} sur ${data.questions.length}`;el('bar').style.width=`${quizIndex/data.questions.length*100}%`;
  el('question').innerHTML=`<h2>${question.q}</h2>${question.visual}`;el('options').replaceChildren();el('feedback').textContent='';
  el('question-next').disabled=true;el('question-next').textContent=quizIndex===data.questions.length-1?'Voir le résultat':'Question suivante';
  question.a.forEach((answer,i)=>{const button=document.createElement('button');button.className='l2-option';button.textContent=answer;
   button.onclick=()=>{if(answered)return;tries++;if(i===question.ok){answered=true;if(tries===1)score++;button.classList.add('correct');el('feedback').textContent='Bonne réponse. '+question.why;el('question-next').disabled=false;el('options').querySelectorAll('button').forEach(b=>b.disabled=true);}else{button.classList.add('wrong');button.disabled=true;el('feedback').textContent='Pas tout à fait. '+question.hints[i];}};
   el('options').append(button);
  });
 }
 el('question-next').onclick=()=>{if(quizIndex===data.questions.length){quizIndex=0;score=0;}else quizIndex++;showQuiz();};
 document.addEventListener('c11-lesson-change',event=>{if(event.detail.id!=='letters'&&playing){stop();render();}});
 document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing){stop();render();}});
 showQuiz();render();
})();
(()=>{
 const tabs=[...document.querySelectorAll('[data-lesson]')];
 const hashes={method:'methode',letters:'remplacer-enlever'};
 const positions={method:0,letters:0};let activeLesson='method';
 function select(id,updateHash=false){
  if(!Object.hasOwn(hashes,id))id='method';
  const changed=id!==activeLesson;if(changed)positions[activeLesson]=scrollY;
  tabs.forEach(tab=>{const active=tab.dataset.lesson===id;tab.setAttribute('aria-selected',String(active));tab.tabIndex=active?0:-1;document.getElementById(tab.getAttribute('aria-controls')).hidden=!active;});
  activeLesson=id;if(changed)window.scrollTo({top:positions[id]});
  document.dispatchEvent(new CustomEvent('c11-lesson-change',{detail:{id}}));
  if(updateHash&&location.hash!=='#'+hashes[id])history.pushState(null,'','#'+hashes[id]);
 }
 function fromHash(){select(Object.keys(hashes).find(id=>hashes[id]===location.hash.slice(1))||'method');}
 tabs.forEach((tab,i)=>{tab.onclick=()=>select(tab.dataset.lesson,true);tab.onkeydown=event=>{
  let next=null;if(event.key==='ArrowRight')next=(i+1)%tabs.length;if(event.key==='ArrowLeft')next=(i+tabs.length-1)%tabs.length;if(event.key==='Home')next=0;if(event.key==='End')next=tabs.length-1;
  if(next!==null){event.preventDefault();tabs[next].focus();select(tabs[next].dataset.lesson,true);}
 };});
 document.querySelectorAll('[data-lesson-link]').forEach(button=>button.onclick=()=>{select(button.dataset.lessonLink,true);document.querySelector(`[data-lesson="${button.dataset.lessonLink}"]`).focus();window.scrollTo({top:0});});
 const count=document.getElementById('count');new MutationObserver(()=>{if(count.textContent==='Parcours terminé')document.getElementById('c11-method-done').hidden=false;}).observe(count,{childList:true,subtree:true});
 // Keep each new question below the sticky lesson tabs, including on small screens.
 ['question','l2-question'].forEach(id=>{
  const container=document.getElementById(id);
  new MutationObserver(()=>{
   if(!container.checkVisibility())return;
   const heading=container.querySelector('h2');if(!heading)return;
   heading.tabIndex=-1;heading.focus({preventScroll:true});heading.scrollIntoView({block:'start'});
  }).observe(container,{childList:true});
 });
 addEventListener('popstate',fromHash);addEventListener('hashchange',fromHash);fromHash();
})();
</script>
'''.replace('LESSON_DATA', json.dumps(data, ensure_ascii=False))
    html = html.replace('</body>', script+'</body>', 1)
    return add_word_lesson(add_insert_lesson(html, sign, DELETE_SIGN), sign)
