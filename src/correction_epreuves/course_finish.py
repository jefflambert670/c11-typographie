import json
import re
from course_assets import assets
from course_content import make_content

STYLE=r'''
.course-lesson h2{font-size:clamp(1.6rem,4vw,2.2rem);line-height:1.2;letter-spacing:-.025em;margin:0 0 12px}
.course-intro{max-width:760px;color:#536171;line-height:1.6;margin:0 0 22px}
.course-cases,.letter-modes{display:flex;gap:10px;flex-wrap:wrap;margin:20px 0 24px}
.course-case,.letter-mode{font:inherit;padding:11px 16px;min-height:44px;background:white;border:1px solid #aab6c4;border-radius:9px;color:#182331;cursor:pointer;font-weight:650}
.course-case[aria-pressed="true"],.letter-mode[aria-pressed="true"]{background:#eaf2fa;color:#164d80;border-color:#164d80;box-shadow:inset 0 -3px #164d80}
.course-case:focus-visible,.letter-mode:focus-visible,.course-lesson button:focus-visible,.memo-button:focus-visible{outline:3px solid #a24f00;outline-offset:3px}
.letter-mode .c11-lesson-badge{margin-left:7px}.letter-group-intro{color:#536171;margin-top:0;line-height:1.6}
.course-lesson,.course-lesson *{box-sizing:border-box}
.study-scene{border:1px solid #cbd4dd;border-top:4px solid #182331;border-radius:3px;background:white;padding:23px 26px;min-height:210px}
.study-status{font:700 .75rem system-ui,-apple-system,sans-serif;text-transform:uppercase;letter-spacing:.05em;color:#536171;margin-bottom:22px}
.study-grid{display:grid;grid-template-columns:minmax(0,1fr) 132px;gap:24px;align-items:stretch;min-height:110px}
.study-text{font:1.8rem/1.8 Georgia,'Times New Roman',serif;margin:0;padding-top:7px;letter-spacing:0}
.study-margin{border-left:1px solid #cbd4dd;padding-left:20px;min-width:0}
.study-margin-label{display:block;font:.75rem system-ui,-apple-system,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#536171;margin:0 0 9px}
.study-annotation{display:flex;gap:10px;align-items:center;min-height:50px;font:1.55rem Georgia,'Times New Roman',serif;color:#ae2536;flex-wrap:wrap}
.study-annotation .c11-delete-sign{font-size:1.15rem}.study-annotation .c11-delete-word-sign{font-size:1.05rem}.study-annotation .c11-word-sign{font-size:1rem}
.source-square,.source-hash{display:block;width:1.05em;height:1.05em;flex-shrink:0}
.source-join{display:block;width:1.1em;height:1.467em;flex-shrink:0}
.source-lower{display:block;width:.43em;height:1.55em}
.source-label{display:block;width:87px;max-width:100%;height:auto;flex-shrink:0}
.study-gap{display:inline-block;position:relative;white-space:pre;line-height:1.8}
.study-gap::before{content:'\200b'}
.study-insert-mark{position:absolute;left:calc(50% + .11em);top:.23em;transform:translateX(-50%)}
.study-join-mark{position:absolute;left:50%;top:.2em;transform:translateX(-50%)}
.study-styled-word{display:inline-block;position:relative;white-space:nowrap;line-height:1.8}
.source-underline{display:block;position:absolute;top:1.3em;left:0;width:100%;overflow:visible}
.source-caps{height:.45em}.source-single{height:.12em}.source-bold{height:.17em}
.study-first{display:inline-block;position:relative}.study-lower-mark{position:absolute;left:calc(50% + .03em);top:.12em;transform:translateX(-50%)}
.study-result{background:#e2f3e9;border-radius:3px}
.study-cards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;margin:20px 0}
.study-card{background:white;border:1px solid #cbd4dd;border-radius:10px;padding:18px}
.study-card h3{font-size:1.1rem;margin:0 0 10px}.study-card p{margin:0 0 14px;line-height:1.6}
.study-card .study-scene{padding:14px;min-height:170px;border-top-width:1px}.study-card .study-grid{grid-template-columns:minmax(0,1fr) 90px;gap:12px;min-height:90px}.study-card .study-text{font-size:1.4rem}.study-card .study-margin{padding-left:12px}.study-card .study-annotation{font-size:1.3rem}.study-card .source-label{width:72px}
.study-card .study-card-result{margin:14px 0 0;color:#164d80;font-weight:650}.course-extra h3{font-size:1.15rem;margin:26px 0 12px}
.course-explanation{min-height:105px;margin:18px 0}.course-explanation h3{font-size:1.05rem;margin:0 0 8px}.course-explanation p{max-width:780px;color:#465567;margin:0;line-height:1.6}
.course-quiz{max-width:760px;margin:auto}.course-quiz h2{font-size:1.25rem;line-height:1.4;letter-spacing:0}
.course-quiz .study-scene{margin:20px 0;border-top-width:1px;padding:18px;min-height:150px}.course-quiz .study-grid{grid-template-columns:minmax(0,1fr) 110px;gap:18px;min-height:90px}.course-quiz .study-text{font-size:1.55rem}.course-quiz .source-label{width:75px}.course-quiz .study-annotation{font-size:1.3rem}
.course-option{display:block;width:100%;text-align:left;font:inherit;background:white;border:1px solid #aab6c4;border-radius:10px;padding:14px;margin:10px 0;color:#182331;cursor:pointer}
.course-option:hover:not(:disabled),.course-option:focus-visible{background:#eef5fc;border-color:#285c91}
.course-option.correct{background:#e2f3e9;border-color:#278352}.course-option.wrong{background:#fce9e9;border-color:#b64a4a}
.course-option:disabled{cursor:default;opacity:1;-webkit-text-fill-color:currentColor}
.course-option-visual{display:flex;align-items:center;gap:12px;margin-top:12px;font:1.5rem Georgia,'Times New Roman',serif;color:#ae2536;min-height:40px}
.course-example{display:block;margin-top:10px;font:1.6rem Georgia,'Times New Roman',serif}
.course-feedback{font-weight:600;line-height:1.6;min-height:3em}
.course-note{padding:15px 18px;background:#edf3f9;border-left:3px solid #164d80;color:#33475c;line-height:1.6;margin-top:22px}
.course-result-topics{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-top:20px}
.course-result-topic{padding:12px;border:1px solid #cbd4dd;border-radius:8px}.course-result-topic p{margin:0 0 8px}.course-result-topic button{font:inherit;background:white;border:1px solid #aab6c4;border-radius:7px;padding:8px 10px;color:#164d80;cursor:pointer}
.memo-button{font:inherit;font-weight:650;border:1px solid #aab6c4;border-radius:9px;padding:10px 14px;background:white;color:#164d80;cursor:pointer;min-height:44px;margin-top:16px}
.memo-dialog{border:1px solid #aab6c4;border-radius:12px;max-width:1100px;width:calc(100% - 32px);max-height:90vh;padding:24px;color:#182331;background:#f4f6f8;box-sizing:border-box}.memo-dialog::backdrop{background:#18233199}
.memo-toolbar{display:flex;align-items:center;justify-content:space-between;gap:14px;position:sticky;top:-24px;z-index:3;background:#f4f6f8;padding:12px 0;border-bottom:1px solid #cbd4dd}.memo-toolbar h2{font-size:1.35rem;margin:0}.memo-toolbar button{font:inherit;padding:10px 14px;background:white;border:1px solid #aab6c4;border-radius:8px;cursor:pointer}
.memo-symbols{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin:20px 0}.memo-symbol{background:white;border:1px solid #cbd4dd;padding:16px;border-radius:8px;display:flex;align-items:center;gap:16px}.memo-symbol svg{font-size:2rem}.memo-symbol p{margin:0;line-height:1.5}.memo-sheet{overflow:auto;background:white;border:1px solid #cbd4dd;margin:18px 0}.memo-sheet img{display:block;width:100%;height:auto}.memo-dialog.is-large .memo-sheet img{width:1700px;max-width:none}.memo-description{line-height:1.6}
.course-lesson [data-role="demo"],.course-quiz,.course-quiz h2{scroll-margin-top:110px}
.course-lesson[data-stage="1"] .study-insert-mark path,.course-lesson[data-stage="1"] .study-join-mark path,.course-lesson[data-stage="1"] .source-underline path{animation:course-draw .7s ease both}
@keyframes course-draw{from{stroke-dasharray:1;stroke-dashoffset:1;opacity:.2}to{stroke-dasharray:1;stroke-dashoffset:0;opacity:1}}
@media(max-width:650px){.study-scene{padding:18px 14px;min-height:210px}.study-grid{grid-template-columns:minmax(0,1fr) 96px;gap:12px}.study-text{font-size:1.3rem}.study-margin{padding-left:12px}.study-annotation{font-size:1.15rem;gap:8px}.source-label{width:76px}.study-cards{grid-template-columns:1fr}.study-card{padding:14px}.study-card .study-scene{padding:12px}.study-card .study-text{font-size:1.2rem}.study-card .study-grid{grid-template-columns:minmax(0,1fr) 82px}.course-explanation{min-height:155px}.course-quiz .study-scene{padding:14px}.course-quiz .study-grid{grid-template-columns:minmax(0,1fr) 90px;gap:12px}.course-quiz .study-margin{padding-left:12px}.course-quiz .study-text{font-size:1.25rem}.course-quiz .study-annotation{font-size:1.1rem}.course-result-topics{grid-template-columns:1fr}.memo-dialog{padding:16px}.memo-toolbar{top:-16px}.memo-symbols{grid-template-columns:1fr}.letter-modes{gap:8px}.letter-mode{padding:10px 12px;font-size:.9rem}}
@media(prefers-reduced-motion:reduce){.course-lesson *{animation:none!important;transition:none!important}}
'''


def finish_course(html,letter_sign,delete_sign):
    a=assets()
    spaces,forms,review_questions=make_content(a,letter_sign,delete_sign)

    def extract(id):
        result=re.search(r'<section id="'+id+r'".*?</section>',html,re.S)
        assert result,id
        return result.group()
    letters,insert=extract('c11-lesson-letters'),extract('c11-lesson-insert')
    def inner(section,id,label):
        section=section.replace('role="tabpanel"','role="region"',1).replace('aria-labelledby="c11-tab-'+id+'"','aria-labelledby="'+label+'"',1)
        section=section.replace(' data-stage="0" hidden>',' data-stage="0">',1)
        return re.sub(r'<div class="c11-lesson-footer">.*?</div>','',section,count=1,flags=re.S)
    replace_inner=inner(letters,'letters','c11-letter-replace-choice').replace('Leçon 2 · Reconnaître les signes','Lettres · Remplacer ou enlever')
    insert_inner=inner(insert,'insert','c11-letter-insert-choice').replace('Leçon 3 · Reconnaître les signes','Lettres · Ajouter une lettre')
    merged='''<section id="c11-lesson-letters-group" class="c11-lesson-panel" role="tabpanel" aria-labelledby="c11-tab-letters" tabindex="0" hidden><p class="letter-group-intro">Les corrections sur une lettre sont réunies ici. Chaque partie conserve ses réponses quand tu passes de l’une à l’autre.</p><div class="letter-modes" id="c11-letter-choices" role="group" aria-label="Intervention sur les lettres"><button id="c11-letter-replace-choice" class="letter-mode" data-letter-mode="replace" aria-pressed="true">Remplacer ou enlever<span id="c11-letters-replace-done" class="c11-lesson-badge" hidden>Terminé</span></button><button id="c11-letter-insert-choice" class="letter-mode" data-letter-mode="insert" aria-pressed="false">Ajouter une lettre<span id="c11-letters-insert-done" class="c11-lesson-badge" hidden>Terminé</span></button></div><div id="c11-letter-part-replace">'''+replace_inner+'''</div><div id="c11-letter-part-insert" hidden>'''+insert_inner+'''</div><div class="c11-lesson-footer"><button class="c11-control" data-letter-choices>Choisir une autre intervention sur les lettres</button><button class="c11-control c11-forward" data-lesson-link="words">Passer aux mots</button></div></section>'''
    html=html.replace(insert,'',1).replace(letters,merged,1)
    html=html.replace("getElementById('c11-letters-done')","getElementById('c11-letters-replace-done')")
    html=html.replace("getElementById('c11-insert-done')","getElementById('c11-letters-insert-done')")
    html=html.replace('Leçon 4 · Reconnaître les signes','Leçon 3 · Reconnaître les signes')
    # The course navigation replaces the earlier incremental four-tab navigation.
    start="(()=>{\n const tabs=[...document.querySelectorAll('[data-lesson]')];"
    pos=html.find(start)
    assert pos>=0
    end=html.find('\n})();\n</script>',pos)
    assert end>=0
    html=html[:pos]+html[end+len('\n})();'):]
    names=[('method','Méthode','c11-lesson-method'),('letters','Lettres','c11-lesson-letters-group'),('words','Mots','c11-lesson-words'),('spaces','Espaces','c11-lesson-spaces'),('format','Mise en forme','c11-lesson-format'),('review','Révision','c11-lesson-review')]
    nav='<nav class="c11-lesson-tabs" role="tablist" aria-label="Leçons de correction d’épreuves">'+''.join(f'<button id="c11-tab-{id}" class="c11-lesson-tab" role="tab" aria-selected="{str(id=="method").lower()}" aria-controls="{panel}" tabindex="{0 if id=="method" else -1}" data-lesson="{id}"><span class="c11-lesson-number">{i}</span><span>{name}</span><span id="c11-{id}-done" class="c11-lesson-badge" hidden>Terminé</span></button>' for i,(id,name,panel) in enumerate(names,1))+'</nav>'
    html=re.sub(r'<nav class="c11-lesson-tabs".*?</nav>',lambda _:nav,html,count=1,flags=re.S)
    html=html.replace('</header>','<button class="memo-button" data-open-memo aria-haspopup="dialog">Fiche mémo des signes</button></header>',1)
    html=html.replace('data-lesson-link="insert"','data-lesson-link="letters"')
    html=html.replace('Revoir ajouter une lettre','Revoir les lettres')
    html=html.replace('<span class="muted small">Les onglets conservent ta place pendant cette visite.</span></div>\n</section>','<button class="c11-control c11-forward" data-lesson-link="spaces">Passer aux espaces</button></div>\n</section>',1)

    def panel(data):
        id=data['id'];n=data['number'];first=data['cases'][0]
        choices='<div class="course-cases" role="group" aria-label="Exemple à observer">'+''.join(f'<button class="course-case" data-study-case="{case["id"]}" aria-pressed="{str(i==0).lower()}">{case["name"]}</button>' for i,case in enumerate(data['cases']))+'</div>'
        steps='<ol class="c11-steps" aria-label="Étapes de la démonstration">'+''.join(f'<li><button class="c11-step" data-study-step="{i}"'+(' aria-current="step"' if i==0 else '')+f'><span>{i+1}</span>{title}</button></li>' for i,title in enumerate(['Lire la demande','Marquer le texte','Lire la marge','Lire le résultat']))+'</ol>'
        extra=f'<div class="course-extra"><h3>{data["cardsTitle"]}</h3>{data["cards"]}</div>'
        note='<p class="course-note">Les indications de style sont entourées d’un cercle. Elles disent comment présenter les lettres. Ne les ajoute pas au texte final.</p>' if id=='format' else '<p class="course-note">Pour le cours : carré avec un X = espace fine; carré avec un dièse = espace insécable.</p>'
        return f'''<section id="c11-lesson-{id}" class="c11-lesson-panel course-lesson" role="tabpanel" aria-labelledby="c11-tab-{id}" tabindex="0" data-stage="0" hidden><div id="study-{id}-demo" data-role="demo"><p class="c11-kicker">Leçon {n} · Reconnaître les signes</p><h2 tabindex="-1">{data['title']}</h2><p class="course-intro">{data['intro']}</p>{choices}{steps}<div id="study-{id}-scene">{first['scenes'][0]}</div><div class="course-explanation" aria-live="polite" aria-atomic="true"><h3 id="study-{id}-step-title">1. {first['steps'][0][0]}</h3><p id="study-{id}-step-description">{first['steps'][0][1]}</p></div><div class="c11-controls" role="group" aria-label="Commandes de la démonstration"><button id="study-{id}-previous" class="c11-control" disabled>Précédent</button><button id="study-{id}-next" class="c11-control c11-forward">Suivant</button><button id="study-{id}-replay" class="c11-control">Rejouer</button><button id="study-{id}-pause" class="c11-control" hidden>Pause</button></div><p id="study-{id}-timing" class="c11-timing">Étape 1 sur 4 · À ton rythme.</p>{note}{extra}<div class="c11-bottom"><p>Les exercices reprennent les signes présentés dans cette leçon.</p><button id="study-{id}-start" class="c11-start">Passer aux exercices</button></div><details class="c11-source"><summary>Référence des signes</summary><p>{data['source']} Source : <cite>C10-correction-et-signes-DIV-2025.pdf</cite>, Département d’infographie de Verdun, 2025.</p></details></div>{quiz_markup(id,data['quizIntro'])}<div class="c11-lesson-footer"><button class="c11-control" data-lesson-link="{data['previous']}">Leçon précédente</button><button class="c11-control c11-forward" data-lesson-link="{data['next']}">Leçon suivante</button></div></section>'''
    def quiz_markup(id,intro):
        return f'''<div id="study-{id}-quiz" class="course-quiz" hidden><button id="study-{id}-review" class="c11-review">Revoir la leçon</button><p class="c11-quiz-intro">{intro}</p><div class="panel"><div class="progress"><div id="study-{id}-bar" style="width:0%"></div></div><p id="study-{id}-count" class="small"></p><div id="study-{id}-question"></div><div id="study-{id}-options"></div><p id="study-{id}-feedback" class="course-feedback" aria-live="polite"></p><button id="study-{id}-question-next" class="primary" disabled>Question suivante</button></div></div>'''
    review={'id':'review','questions':review_questions}
    review_html='''<section id="c11-lesson-review" class="c11-lesson-panel course-lesson" role="tabpanel" aria-labelledby="c11-tab-review" tabindex="0" hidden><div id="study-review-demo" data-role="demo"><p class="c11-kicker">Leçon 6 · Révision</p><h2 tabindex="-1">Mélanger les signes appris</h2><p class="course-intro">Huit questions mêlent lettres, mots, espaces et mise en forme. Les corrections sont déjà repérées : lis le texte et la marge pour choisir l’intervention. Tu peux revenir aux leçons et consulter la fiche mémo sans perdre tes réponses.</p><button class="memo-button" data-open-memo aria-haspopup="dialog">Consulter la fiche mémo</button><div class="c11-bottom"><p>À la fin, tu verras quels types de corrections revoir.</p><button id="study-review-start" class="c11-start">Commencer la révision</button></div></div>'''+quiz_markup('review','Lis les signes dans le texte et les indications dans la marge. Chaque famille comporte deux questions.')+'''<div class="c11-lesson-footer"><button class="c11-control" data-lesson-link="format">Revoir la mise en forme</button><button class="c11-control" data-open-memo>Fiche mémo</button></div></section>'''
    new_content=panel(spaces)+panel(forms)+review_html
    html=re.sub(r'<footer class="c11-roadmap">.*?</footer>',lambda _ :new_content+'<footer class="c11-roadmap"><p>Ce premier parcours porte sur la lecture des signes. Les exercices de repérage des erreurs typographiques viendront ensuite.</p></footer>',html,count=1,flags=re.S)

    memo=f'''<dialog id="c11-memo" class="memo-dialog" aria-labelledby="c11-memo-title"><div class="memo-toolbar"><h2 id="c11-memo-title">Fiche mémo des signes</h2><button id="c11-memo-close" autofocus>Fermer</button></div><p class="memo-description">Les versions retenues pour le cours sont présentées ci-dessous. Les planches d’origine restent disponibles pour les signes moins courants, sans exercice obligatoire pour chacun.</p><div class="memo-symbols"><div class="memo-symbol">{a['fine']}<p><strong>Espace fine</strong><br>Carré avec un X.</p></div><div class="memo-symbol">{a['nbsp']}<p><strong>Espace insécable</strong><br>Carré avec un dièse.</p></div></div><details><summary>Consulter les planches complètes du PDF</summary><p class="memo-description">Les planches montrent aussi les variantes du document d’origine. Pour les espaces fines et insécables, retiens les versions ci-dessus.</p><button id="c11-memo-zoom" class="memo-button" aria-pressed="false">Agrandir les planches</button><div class="memo-sheet"><img src="{a['memo'][0]}" alt="Page 1 de la référence : espaces, lettres, mots, ponctuation et déplacements." loading="lazy"></div><div class="memo-sheet"><img src="{a['memo'][1]}" alt="Page 2 de la référence : alignements, retraits, casse et styles de caractères." loading="lazy"></div></details><p class="memo-description small">Source : C10-correction-et-signes-DIV-2025.pdf, Département d’infographie de Verdun, 2025, pages 1 et 2.</p></dialog>'''
    html=html.replace('</main>',memo+'</main>',1).replace('</style>',STYLE+'</style>',1)
    data=[spaces,forms,review]
    script=r'''
<script>
(()=>{
 const lessons=COURSE_DATA;
 lessons.forEach(data=>{
  const root=document.getElementById('c11-lesson-'+data.id),el=name=>document.getElementById('study-'+data.id+'-'+name);
  let caseIndex=0,stage=0,timer=null,playing=false,index=0,score=0,tries=0,answered=false,firstTries=[];
  function stop(){clearTimeout(timer);timer=null;playing=false;if(el('pause'))el('pause').hidden=true;}
  function render(){if(!data.cases)return;const c=data.cases[caseIndex];root.dataset.stage=String(stage);el('scene').innerHTML=c.scenes[stage];el('step-title').textContent=`${stage+1}. ${c.steps[stage][0]}`;el('step-description').textContent=c.steps[stage][1];el('previous').disabled=stage===0;el('next').disabled=stage===3;el('timing').textContent=`Étape ${stage+1} sur 4 · ${playing?'Lecture en cours, 6 secondes par étape.':'À ton rythme.'}`;root.querySelectorAll('[data-study-step]').forEach(b=>{if(Number(b.dataset.studyStep)===stage)b.setAttribute('aria-current','step');else b.removeAttribute('aria-current')});root.querySelectorAll('[data-study-case]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.studyCase===c.id)));}
  function step(next){stop();stage=Math.max(0,Math.min(3,next));render();}
  function advance(){if(!playing)return;if(stage===3){stop();render();return;}stage++;render();timer=setTimeout(advance,6000);}
  if(data.cases){root.querySelectorAll('[data-study-case]').forEach(b=>b.onclick=()=>{stop();caseIndex=data.cases.findIndex(c=>c.id===b.dataset.studyCase);stage=0;render();});root.querySelectorAll('[data-study-step]').forEach(b=>b.onclick=()=>step(Number(b.dataset.studyStep)));el('previous').onclick=()=>step(stage-1);el('next').onclick=()=>step(stage+1);el('replay').onclick=()=>{stop();stage=0;playing=true;render();el('pause').hidden=false;el('pause').focus();timer=setTimeout(advance,6000);};el('pause').onclick=()=>{stop();render();el('replay').focus();};render();}
  el('start').onclick=()=>{stop();el('demo').hidden=true;el('quiz').hidden=false;const h=el('question').querySelector('h2');h.tabIndex=-1;h.focus({preventScroll:true});el('quiz').scrollIntoView({block:'start'});};
  el('review').onclick=()=>{stop();el('quiz').hidden=true;el('demo').hidden=false;const h=el('demo').querySelector('h2');h.focus({preventScroll:true});el('demo').scrollIntoView({block:'start'});};
  function show(){
   if(index===data.questions.length){
    el('count').textContent='Parcours terminé';el('bar').style.width='100%';let summary='';
    if(data.id==='review'){const topics=[...new Set(data.questions.map(q=>q.topic))];summary='<div class="course-result-topics">'+topics.map(topic=>{const ids=data.questions.map((q,i)=>q.topic===topic?i:-1).filter(i=>i>=0);const points=ids.filter(i=>firstTries[i]).length;const lesson=data.questions[ids[0]].lesson;return `<div class="course-result-topic"><p><strong>${topic} : ${points} / ${ids.length}</strong></p><button data-lesson-link="${lesson}">Revoir cette leçon</button></div>`;}).join('')+'</div>';}
    el('question').innerHTML=`<h2>Résultat : ${score} / ${data.questions.length}</h2><p>${score===data.questions.length?'Toutes les réponses ont été trouvées au premier essai.':'Revois les indications qui ont demandé plusieurs essais, puis recommence au besoin.'}</p>${summary}`;el('options').replaceChildren();el('feedback').textContent='';el('question-next').textContent='Recommencer';el('question-next').disabled=false;document.getElementById('c11-'+data.id+'-done').hidden=false;return;
   }
   const q=data.questions[index];tries=0;answered=false;el('count').textContent=`Question ${index+1} sur ${data.questions.length}`;el('bar').style.width=`${index/data.questions.length*100}%`;el('question').innerHTML=`<h2>${q.q}</h2>${q.visual}`;el('options').replaceChildren();el('feedback').textContent='';el('question-next').disabled=true;el('question-next').textContent=index===data.questions.length-1?'Voir le résultat':'Question suivante';
   q.a.forEach((answer,i)=>{const b=document.createElement('button');b.className='course-option';const text=document.createElement('span');text.textContent=answer;b.append(text);if(q.annotations){const v=document.createElement('span');v.className='course-option-visual';v.setAttribute('aria-hidden','true');v.innerHTML=q.annotations[i];b.append(v);}if(q.examples){const v=document.createElement('span');v.className='course-example';v.setAttribute('aria-hidden','true');v.innerHTML=q.examples[i];b.append(v);}b.onclick=()=>{if(answered)return;tries++;if(i===q.ok){answered=true;firstTries[index]=tries===1;if(tries===1)score++;b.classList.add('correct');el('feedback').textContent='Bonne réponse. '+q.why;el('question-next').disabled=false;el('options').querySelectorAll('button').forEach(x=>x.disabled=true);}else{b.disabled=true;b.classList.add('wrong');el('feedback').textContent='Pas tout à fait. '+q.hints[i];}};el('options').append(b);});
  }
  el('question-next').onclick=()=>{if(index===data.questions.length){index=0;score=0;firstTries=[];}else index++;show();};
  document.addEventListener('c11-lesson-change',event=>{if(event.detail.id!==data.id&&playing){stop();render();}});document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing){stop();render();}});show();
 });
})();
(()=>{
 const tabs=[...document.querySelectorAll('[data-lesson]')],hashes={method:'methode',letters:'lettres',words:'mots',spaces:'espaces',format:'mise-en-forme',review:'revision'},positions={method:0,letters:0,words:0,spaces:0,format:0,review:0};
 let current='method',letterMode='replace';
 function emit(){document.dispatchEvent(new CustomEvent('c11-lesson-change',{detail:{id:current==='letters'&&letterMode==='insert'?'insert':current,group:current}}));}
 function letters(mode,update=false){letterMode=mode;document.getElementById('c11-letter-part-replace').hidden=mode!=='replace';document.getElementById('c11-letter-part-insert').hidden=mode!=='insert';document.querySelectorAll('[data-letter-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.letterMode===mode)));if(update)history.pushState(null,'','#lettres-'+(mode==='insert'?'ajouter':'remplacer'));emit();}
 function select(id,update=false){if(!Object.hasOwn(hashes,id))id='method';if(current!==id)positions[current]=scrollY;const changed=current!==id;current=id;tabs.forEach(t=>{const active=t.dataset.lesson===id;t.setAttribute('aria-selected',String(active));t.tabIndex=active?0:-1;document.getElementById(t.getAttribute('aria-controls')).hidden=!active;});if(changed)window.scrollTo({top:positions[id]});emit();const nav=document.querySelector('.c11-lesson-tabs'),tab=document.querySelector(`[data-lesson="${id}"]`),n=nav.getBoundingClientRect(),b=tab.getBoundingClientRect();nav.scrollLeft+=b.left-n.left-(nav.clientWidth-b.width)/2;if(update)history.pushState(null,'','#'+hashes[id]);}
 function fromHash(){const hash=location.hash.slice(1);if(['ajouter-une-lettre','lettres-ajouter'].includes(hash)){letters('insert');select('letters');return;}if(['remplacer-enlever','lettres-remplacer'].includes(hash)){letters('replace');select('letters');return;}if(hash==='corriger-des-mots'){select('words');return;}select(Object.keys(hashes).find(id=>hashes[id]===hash)||'method');}
 tabs.forEach((t,i)=>{t.onclick=()=>select(t.dataset.lesson,true);t.onkeydown=e=>{let n=null;if(e.key==='ArrowRight')n=(i+1)%tabs.length;if(e.key==='ArrowLeft')n=(i+tabs.length-1)%tabs.length;if(e.key==='Home')n=0;if(e.key==='End')n=tabs.length-1;if(n!==null){e.preventDefault();tabs[n].focus();select(tabs[n].dataset.lesson,true);}};});
 document.addEventListener('click',e=>{const link=e.target.closest('[data-lesson-link]');if(link){select(link.dataset.lessonLink,true);document.querySelector(`[data-lesson="${link.dataset.lessonLink}"]`).focus();window.scrollTo({top:0});}const mode=e.target.closest('[data-letter-mode]');if(mode)letters(mode.dataset.letterMode,true);if(e.target.closest('[data-letter-choices]'))document.getElementById('c11-letter-choices').scrollIntoView({block:'center'});});
 const count=document.getElementById('count');new MutationObserver(()=>{if(count.textContent==='Parcours terminé')document.getElementById('c11-method-done').hidden=false;}).observe(count,{childList:true,subtree:true});
 const groupDone=()=>{document.getElementById('c11-letters-done').hidden=document.getElementById('c11-letters-replace-done').hidden||document.getElementById('c11-letters-insert-done').hidden;};['c11-letters-replace-done','c11-letters-insert-done'].forEach(id=>new MutationObserver(groupDone).observe(document.getElementById(id),{attributes:true,attributeFilter:['hidden']}));
 ['question','l2-question','l3-question','l4-question','study-spaces-question','study-format-question','study-review-question'].forEach(id=>{const box=document.getElementById(id);new MutationObserver(()=>{if(!box.checkVisibility())return;const h=box.querySelector('h2');if(h){h.tabIndex=-1;h.focus({preventScroll:true});h.scrollIntoView({block:'start'});}}).observe(box,{childList:true});});
 const memo=document.getElementById('c11-memo');let opener=null;document.querySelectorAll('[data-open-memo]').forEach(b=>b.onclick=()=>{opener=b;memo.showModal();});document.getElementById('c11-memo-close').onclick=()=>memo.close();memo.addEventListener('close',()=>opener?.focus({preventScroll:true}));document.getElementById('c11-memo-zoom').onclick=e=>{const large=memo.classList.toggle('is-large');e.currentTarget.setAttribute('aria-pressed',String(large));e.currentTarget.textContent=large?'Réduire les planches':'Agrandir les planches';};
 addEventListener('popstate',fromHash);addEventListener('hashchange',fromHash);letters(letterMode);fromHash();
})();
</script>
'''.replace('COURSE_DATA',json.dumps(data,ensure_ascii=False))
    return html.replace('</body>',script+'</body>',1)
