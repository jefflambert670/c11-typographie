from pathlib import Path
import json
import re
from site_lessons import build_site, DELETE_SIGN
from course_finish import finish_course
from margin_order import add_margin_order
from practical_workshop import add_practical_workshop

root = Path(__file__).resolve().parents[2]
original = (Path(__file__).resolve().parent / 'c11-original.html').read_text()

# Original vector, page 1, row 2, column 1: « changer une lettre ou un caractère ».
# Coordinates, line width and RGB stroke are preserved from the PDF.
sign = '''<svg class="c11-trace" viewBox="107 248 5 18" aria-hidden="true" focusable="false"><path d="M110.2126 249.4589 L108.0606 264.7689" fill="none" stroke="rgb(89.8%,13.3%,21.6%)" stroke-width="0.85" pathLength="1"/></svg>'''

style = '''
/* Demonstration styles are isolated from the original quiz. */
main{max-width:1000px}.c11-quiz{max-width:760px;margin:auto}
[hidden]{display:none!important}
.c11-demo{--ink:#182331;--blue:#164d80;--red:#ae2536;color:var(--ink);margin:30px 0}
.c11-demo *{box-sizing:border-box}
.c11-kicker{font-size:.78rem;letter-spacing:.12em;text-transform:uppercase;font-weight:750;color:var(--blue);margin:0 0 10px}
.c11-demo h2{font-size:clamp(1.6rem,4vw,2.2rem);line-height:1.2;letter-spacing:-.025em;margin:0 0 12px}
.c11-intro{max-width:650px;color:#536171;margin:0 0 24px}
.c11-steps{list-style:none;display:grid;grid-template-columns:repeat(4,1fr);gap:8px;padding:0;margin:0 0 24px}
.c11-step{width:100%;height:100%;display:flex;align-items:center;gap:9px;padding:11px 12px;border:1px solid #ccd6df;border-radius:9px;background:#fff;color:#465567;text-align:left;font-size:.85rem;line-height:1.35}
.c11-step span{display:grid;place-items:center;flex:0 0 25px;height:25px;border-radius:50%;background:#edf1f5;font-size:.8rem;font-weight:750}
.c11-step[aria-current="step"]{color:#fff;background:var(--blue);border-color:var(--blue)}
.c11-step[aria-current="step"] span{background:#fff;color:var(--blue)}
.c11-demo button:focus-visible,.c11-review:focus-visible,.c11-start:focus-visible{outline:3px solid #a24f00;outline-offset:4px}
.c11-paper{border:1px solid #cbd4dd;border-top:4px solid #182331;border-radius:3px;background:#fff;box-shadow:0 10px 30px #18233109;padding:25px 30px 32px;min-height:235px}
.c11-paper-head{display:flex;justify-content:space-between;gap:10px;font-size:.72rem;letter-spacing:.1em;text-transform:uppercase;color:#536171;margin-bottom:27px}
.c11-paper-status{font-weight:750;color:#182331;letter-spacing:.03em}
.c11-proof{display:grid;grid-template-columns:minmax(0,1fr) 150px;gap:28px;align-items:stretch;min-height:107px}
.c11-copy{padding-top:7px}
.c11-sentence{font-family:Georgia,'Times New Roman',serif;font-size:clamp(1.4rem,3.4vw,2.2rem);line-height:1.8;letter-spacing:0;margin:0}
.c11-word{white-space:nowrap}.c11-letter{position:relative;display:inline-block;background:#fff0c9;border-radius:3px;transition:background .3s}
.c11-trace{display:block;width:.43em;height:1.55em;overflow:visible}
.c11-text-sign{position:absolute;left:calc(50% + .03em);top:.23em;transform:translateX(-50%);opacity:0;transition:opacity .1s}
.c11-trace path{stroke-dasharray:1;stroke-dashoffset:1;transition:stroke-dashoffset .75s ease}
.c11-drawn path{stroke-dashoffset:0}
.c11-margin{border-left:1px solid #cbd4dd;padding-left:24px;min-height:107px}
.c11-margin-label{color:#536171;font-size:.7rem;text-transform:uppercase;letter-spacing:.12em;margin:0 0 10px}
.c11-margin-entry{font-family:Georgia,'Times New Roman',serif;font-size:2.2rem;display:flex;gap:13px;align-items:center;color:var(--red);opacity:0;transform:translateY(5px);transition:opacity .35s,transform .35s}
.c11-margin-entry .c11-trace{font-size:2rem}
.c11-demo[data-stage="1"] .c11-text-sign,.c11-demo[data-stage="2"] .c11-text-sign{opacity:1}
.c11-demo[data-stage="2"] .c11-margin-entry{opacity:1;transform:translateY(0)}
.c11-demo[data-stage="3"] .c11-letter{background:#e2f3e9}
.c11-demo[data-stage="3"] .c11-sentence{animation:c11-reveal .4s ease}
@keyframes c11-reveal{from{opacity:.25}to{opacity:1}}
.c11-explanation{margin:17px 0 0;min-height:100px;padding:0 2px;max-width:730px}
.c11-explanation h3{font-size:1.05rem;margin:0 0 6px}.c11-explanation p{margin:0;color:#465567}
.c11-controls{display:flex;align-items:center;flex-wrap:wrap;gap:10px;margin-top:12px}
.c11-control,.c11-review{border:1px solid #aab6c4;border-radius:9px;background:white;color:#182331;padding:11px 16px;min-height:44px;font-weight:600}
.c11-control:hover:not(:disabled),.c11-review:hover{background:#edf3f9}
.c11-control:disabled{opacity:.45;cursor:default}
.c11-control.c11-forward{background:var(--blue);color:#fff;border-color:var(--blue)}
.c11-control.c11-forward:hover:not(:disabled){background:#123e66}
.c11-timing{font-size:.83rem;color:#536171;margin:12px 0 0}
.c11-bottom{display:flex;align-items:center;justify-content:space-between;gap:16px;border-top:1px solid #d9e0e7;padding-top:20px;margin-top:24px}
.c11-start{background:var(--blue);color:#fff;border:0;border-radius:9px;padding:13px 18px;min-height:44px;flex-shrink:0;font-weight:650}
.c11-bottom p{font-size:.85rem;color:#536171;margin:0}
.c11-source{font-size:.8rem;color:#536171;margin-top:22px;line-height:1.5}
.c11-source summary{cursor:pointer;display:list-item}.c11-source p{max-width:750px;margin:8px 0}
.c11-review{margin-top:12px}.c11-noscript{padding:18px;border:1px solid #aab6c4;border-radius:10px;background:white}
.c11-quiz-intro{margin:22px 0 0;color:#536171;line-height:1.55}
.c11-exercise{box-sizing:border-box;margin:20px 0;padding:20px;border:1px solid #cbd4dd;border-radius:8px;background:#fafbfd}
.c11-exercise-label{display:block;color:#536171;font:600 .7rem system-ui,-apple-system,sans-serif;text-transform:uppercase;letter-spacing:.08em;margin-bottom:12px}
.c11-exercise-grid{display:grid;grid-template-columns:minmax(0,1fr) 90px;gap:20px;align-items:center;min-height:86px}
.c11-exercise-line{font:1.8rem/1.8 Georgia,'Times New Roman',serif;margin:0}
.c11-exercise-word{white-space:nowrap}.c11-exercise-letter{position:relative;display:inline-block}
.c11-quiz-sign{display:block;width:.43em;height:1.55em;overflow:visible}
.c11-overletter{position:absolute;left:calc(50% + .03em);top:.23em;transform:translateX(-50%)}
.c11-exercise-margin{border-left:1px solid #cbd4dd;padding-left:20px;min-height:86px}
.c11-exercise-replacement{display:flex;align-items:center;gap:10px;font:1.8rem Georgia,'Times New Roman',serif;color:#ae2536}
.c11-sign-only{display:flex;align-items:center;gap:20px}.c11-sign-only>.c11-quiz-sign{font-size:2rem;flex-shrink:0}
.c11-sign-only p{margin:0;color:#536171;font-size:.9rem}
@media(max-width:650px){.c11-exercise{padding:14px}.c11-exercise-grid{grid-template-columns:minmax(0,1fr) 60px;gap:12px}.c11-exercise-line{font-size:1.3rem}.c11-exercise-margin{padding-left:12px}.c11-exercise-replacement{font-size:1.5rem;gap:7px}}
@media(max-width:650px){body{padding:16px}.c11-steps{grid-template-columns:repeat(2,1fr)}.c11-proof{grid-template-columns:minmax(0,1fr) 75px;gap:14px}.c11-paper{padding:20px 16px 24px;min-height:220px}.c11-margin{padding-left:13px}.c11-margin-entry{gap:9px;font-size:1.7rem}.c11-margin-entry .c11-trace{font-size:1.6rem}.c11-paper-head{font-size:.65rem;letter-spacing:.05em;margin-bottom:22px}.c11-bottom{align-items:flex-start;flex-direction:column}.c11-explanation{min-height:155px}.c11-controls{gap:8px}.c11-control{padding:11px 13px}.c11-step{font-size:.78rem}.panel{padding:20px}}
@media(prefers-reduced-motion:reduce){.c11-demo *{animation:none!important;transition:none!important}.progress>div{transition:none}}
'''

demo = '''
<section id="c11-demo" class="c11-demo" data-stage="0" aria-labelledby="c11-demo-title">
  <p class="c11-kicker">Leçon 1 · La méthode</p>
  <h2 id="c11-demo-title" tabindex="-1">Comment annoter une épreuve</h2>
  <p class="c11-intro">Une épreuve est une version du document qu’on relit avant de le terminer. La marge est le blanc sur le côté du texte. Observe où placer le signe et quoi écrire dans cette marge. Avance à ton rythme ou rejoue la démonstration.</p>
  <ol class="c11-steps" aria-label="Étapes de la démonstration">
    <li><button class="c11-step" type="button" data-to="0" aria-current="step"><span>1</span>Repérer l’erreur</button></li>
    <li><button class="c11-step" type="button" data-to="1"><span>2</span>Marquer le texte</button></li>
    <li><button class="c11-step" type="button" data-to="2"><span>3</span>Corriger en marge</button></li>
    <li><button class="c11-step" type="button" data-to="3"><span>4</span>Lire le résultat</button></li>
  </ol>
  <div class="c11-paper" role="img" aria-label="Texte erroné : La foret est calme. Il manque un accent circonflexe au e de forêt.">
    <div class="c11-paper-head"><span>Épreuve · Exemple de remplacement</span><span id="c11-paper-status" class="c11-paper-status">Texte erroné</span></div>
    <div class="c11-proof" aria-hidden="true">
      <div class="c11-copy"><p class="c11-sentence">La <span class="c11-word">for<span class="c11-letter"><span id="c11-character">e</span><span class="c11-text-sign">SIGN</span></span>t</span> est calme.</p></div>
      <aside class="c11-margin"><p class="c11-margin-label">Marge</p><div class="c11-margin-entry">SIGN<span>ê</span></div></aside>
    </div>
  </div>
  <div class="c11-explanation" aria-live="polite" aria-atomic="true">
    <h3 id="c11-step-title">1. Repérer l’erreur</h3>
    <p id="c11-step-description">Dans « foret », il manque un accent circonflexe. On doit remplacer le e par un ê. Le surlignage sert seulement à te montrer la lettre à corriger.</p>
  </div>
  <div class="c11-controls" role="group" aria-label="Commandes de la démonstration">
    <button id="c11-previous" class="c11-control" type="button" disabled>Précédent</button>
    <button id="c11-next" class="c11-control c11-forward" type="button">Suivant</button>
    <button id="c11-replay" class="c11-control" type="button">Rejouer</button>
    <button id="c11-pause" class="c11-control" type="button" hidden>Pause</button>
  </div>
  <p id="c11-timing" class="c11-timing">Étape 1 sur 4 · Aucune avance automatique au départ.</p>
  <div class="c11-bottom"><p>Le signe montre où corriger. La rectification, c’est ce qu’il faut changer ou écrire à cet endroit.</p><button id="c11-start" class="c11-start" type="button">Passer au quiz</button></div>
  <details class="c11-source"><summary>Référence du signe</summary><p>Le tracé « changer une lettre ou un caractère » est extrait de la page 1 de <cite>C10-correction-et-signes-DIV-2025.pdf</cite>, Département d’infographie de Verdun, 2025. Les quatre pages du PDF ont été examinées. Le même tracé est utilisé dans le texte et dans la marge. La lettre ê est la rectification à reproduire dans le texte, elle n’est donc pas encerclée.</p></details>
</section>
'''.replace('SIGN', sign)

script = '''
<script>
/* Independent of the original quiz: no quiz state is read, reset or saved. */
(()=>{
  const demo=document.getElementById('c11-demo');
  const quiz=document.getElementById('c11-quiz');
  const el=id=>document.getElementById('c11-'+id);
  const steps=[
    {title:'Repérer l’erreur',description:'Dans « foret », il manque un accent circonflexe. On doit remplacer le e par un ê. Le surlignage sert seulement à te montrer la lettre à corriger.',label:'Texte erroné : La foret est calme. Il manque un accent circonflexe au e de forêt.'},
    {title:'Marquer la lettre dans le texte',description:'On trace le signe sur le e à corriger. Ce signe montre l’endroit : c’est le repérage. Pour savoir s’il faut remplacer ou enlever la lettre, lis aussi la marge.',label:'Texte erroné : La foret est calme. Le signe de repérage barre le e de foret.'},
    {title:'Reprendre le signe dans la marge',description:'Dans la marge, on reprend le même signe, puis on écrit ê, la lettre de remplacement. La personne qui corrige sait maintenant où intervenir et quoi écrire.',label:'Texte erroné : La foret est calme. Le signe de remplacement barre le e. Dans la marge, le même signe est suivi de ê.'},
    {title:'Lire le texte corrigé',description:'La correction est faite : « La forêt est calme. » Les signes et les indications ont servi à expliquer le changement. Ils ne font pas partie du texte final.',label:'Texte corrigé : La forêt est calme. Les signes de correction ne sont plus affichés.'}
  ];
  let stage=0,timer=null,playing=false,visitedQuiz=false;
  const paper=demo.querySelector('.c11-paper');
  const textTrace=demo.querySelector('.c11-text-sign .c11-trace');
  const marginTrace=demo.querySelector('.c11-margin-entry .c11-trace');
  function stop(){clearTimeout(timer);timer=null;playing=false;el('pause').hidden=true;}
  function render(next){
    stage=Math.max(0,Math.min(3,next));
    const step=steps[stage];
    demo.dataset.stage=String(stage);
    el('character').textContent=stage===3?'ê':'e';
    el('paper-status').textContent=stage===3?'Texte corrigé':stage===2?'Épreuve annotée':'Texte erroné';
    paper.setAttribute('aria-label',step.label);
    el('step-title').textContent=`${stage+1}. ${step.title}`;
    el('step-description').textContent=step.description;
    el('previous').disabled=stage===0;
    el('next').disabled=stage===3;
    el('start').textContent=visitedQuiz?'Retour au quiz':stage===3?'Commencer le quiz':'Passer au quiz';
    demo.querySelectorAll('[data-to]').forEach(button=>{
      if(Number(button.dataset.to)===stage)button.setAttribute('aria-current','step');
      else button.removeAttribute('aria-current');
    });
    textTrace.classList.toggle('c11-drawn',stage===1||stage===2);
    marginTrace.classList.toggle('c11-drawn',stage===2);
    el('timing').textContent=`Étape ${stage+1} sur 4 · ${playing?'Lecture en cours, 6 secondes par étape.':'À ton rythme : utilise Précédent ou Suivant.'}`;
  }
  function advance(){
    if(!playing)return;
    if(stage===3){stop();render(stage);return;}
    render(stage+1);
    timer=setTimeout(advance,6000);
  }
  function manual(next){stop();render(next);}
  el('previous').addEventListener('click',()=>manual(stage-1));
  el('next').addEventListener('click',()=>manual(stage+1));
  demo.querySelectorAll('[data-to]').forEach(button=>button.addEventListener('click',()=>manual(Number(button.dataset.to))));
  el('replay').addEventListener('click',()=>{
    stop();playing=true;render(0);el('pause').hidden=false;el('pause').focus();
    timer=setTimeout(advance,6000);
  });
  el('pause').addEventListener('click',()=>{stop();render(stage);el('replay').focus();});
  function openQuiz(){
    stop();visitedQuiz=true;demo.hidden=true;quiz.hidden=false;
    const heading=quiz.querySelector('#question h2');
    if(heading){heading.tabIndex=-1;heading.focus();}
    else el('review').focus();
    quiz.scrollIntoView({block:'start'});
  }
  el('start').addEventListener('click',openQuiz);
  el('review').addEventListener('click',()=>{
    stop();quiz.hidden=true;demo.hidden=false;render(0);
    el('demo-title').focus();demo.scrollIntoView({block:'start'});
  });
  document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing){stop();render(stage);}});
})();
</script>
'''

quiz_start = '<div class="panel"><div class="progress">'
quiz_note = 'Note pédagogique : cette première version travaille sur les abréviations et indications marginales attestées dans le document de référence. Elle ne reproduit pas encore les tracés graphiques des signes.'

quiz_sign = sign.replace('class="c11-trace"', 'class="c11-quiz-sign"')

def example(with_margin=False):
    label = 'La foret est calme. Le signe de remplacement est tracé sur le e de foret.'
    if with_margin:
        label += ' Dans la marge, le même signe est suivi de la lettre ê.'
    else:
        label += ' La marge est encore vide.'
    overlay = quiz_sign.replace('class="c11-quiz-sign"', 'class="c11-quiz-sign c11-overletter"')
    margin = f'<div class="c11-exercise-replacement">{quiz_sign}<span>ê</span></div>' if with_margin else ''
    return f'''<div class="c11-exercise" role="img" aria-label="{label}"><div class="c11-exercise-grid" aria-hidden="true"><p class="c11-exercise-line">La <span class="c11-exercise-word">for<span class="c11-exercise-letter">e{overlay}</span>t</span> est calme.</p><div class="c11-exercise-margin"><span class="c11-exercise-label">Marge</span>{margin}</div></div></div>'''

items = [
    dict(q='À quoi sert ce signe de repérage dans le texte?',
         visual=f'<div class="c11-exercise c11-sign-only" role="img" aria-label="Signe de repérage montré dans la démonstration : un trait oblique.">{quiz_sign}<p>Le signe utilisé dans la démonstration.</p></div>',
         a=['Ajouter une lettre', 'Repérer une lettre à remplacer ou à enlever', 'Enlever un mot'], ok=1,
         why='Ce signe repère une lettre à remplacer ou à enlever. L’indication dans la marge précise la correction. Ici, ê indique de remplacer e par ê.',
         hints=['Le signe montré ne demande pas d’ajouter une lettre : le e existe déjà dans le mot.', '', 'Le mot reste dans la phrase. La correction porte sur une lettre.']),
    dict(q='Quelle lettre le signe repère-t-il dans ce texte?', visual=example(),
         a=['Le t de « foret »', 'Le f de « foret »', 'Le e de « foret »'], ok=2,
         why='Le signe traverse le e. Il indique précisément la lettre à remplacer.',
         hints=['Observe la lettre traversée par le trait rouge : ce n’est pas le t.', 'Le trait rouge n’est pas placé sur le f. Regarde où il traverse le mot.', '']),
    dict(q='Le signe est tracé dans le texte. Que faut-il faire ensuite?', visual=example(),
         a=['Reprendre le même signe dans la marge, puis écrire ê', 'Écrire la correction au début du document', 'Tracer un deuxième signe sur le mot, sans rien ajouter dans la marge'], ok=0,
         why='Recopie le signe dans la marge, puis écris ê. Le signe dans le texte montre la lettre à corriger. La marge donne la nouvelle lettre.',
         hints=['', 'Écris la correction dans la marge, à la hauteur du signe placé dans le texte.', 'Le signe montre déjà quelle lettre corriger. Il faut encore écrire la correction dans la marge.']),
    dict(q='Dans la marge, que représente le ê écrit après le signe?', visual=example(True),
         a=['Un commentaire à ne pas reproduire dans le texte', 'La lettre qui doit remplacer le e dans le texte', 'Un deuxième signe de repérage'], ok=1,
         why='Le ê est la lettre de remplacement. Le signe repère la correction; la lettre qui le suit précise ce qu’il faut écrire.',
         hints=['Il faut remplacer le e du texte par ê : c’est la correction demandée.', '', 'Le trait oblique est le signe. Le ê qui le suit est la lettre à écrire.']),
    dict(q='Quel texte obtient-on une fois cette correction appliquée?', visual=example(True),
         a=['La foret est calme.', 'La forèt est calme.', 'La forêt est calme.'], ok=2,
         why='On a remplacé le e par le ê indiqué dans la marge. Le texte final est « La forêt est calme. », sans les signes de correction.',
         hints=['Cette phrase contient encore le e sans accent. La correction n’a pas été appliquée.', 'La marge demande ê, avec un accent circonflexe, et non è, avec un accent grave.', ''])
]

updated = original.replace('</style>', style + '</style>', 1)
updated = updated.replace('C11 | Reconnaissance des indications de correction', 'C11 | Comprendre la méthode de correction')
updated = updated.replace('C11 | Reconnaître les indications de correction', 'C11 | Comprendre la méthode de correction')
updated = updated.replace('Prototype 1 : cinq questions courtes, rétroaction immédiate et possibilité de recommencer. Tu peux consulter ton manuel pendant l’exercice.', 'Observe la démonstration, puis réponds à cinq questions sur le même exemple de correction. Tu peux revoir la démonstration en tout temps.')
updated = updated.replace(quiz_start, demo + '<section id="c11-quiz" class="c11-quiz" aria-label="Quiz sur la méthode de correction" hidden><button id="c11-review" class="c11-review" type="button">Revoir la démonstration</button><p class="c11-quiz-intro">Les cinq questions reprennent le signe et la correction de « foret » en « forêt ». Observe le texte et la marge avant de choisir ta réponse.</p>' + quiz_start, 1)
updated = updated.replace(quiz_note, 'Rappel : le signe dans le texte montre où corriger. Dans la marge, recopie ce signe et indique quoi changer.', 1)
updated = updated.replace('</main><script>', '</section><noscript><p class="c11-noscript">Active JavaScript dans ton navigateur pour utiliser la démonstration et le quiz. Tout fonctionne dans ce fichier, sans connexion Internet.</p></noscript></main><script>', 1)
updated = updated.replace('</body>', script + '</body>', 1)

updated, count = re.subn(r'const items=\[.*?\];let index', lambda _: 'const items=' + json.dumps(items, ensure_ascii=False) + ';let index', updated, count=1, flags=re.S)
assert count == 1
question_render = "$('question').innerHTML=`<h2>${it.q}</h2>`;"
assert question_render in updated
updated = updated.replace(question_render, "$('question').innerHTML=`<h2>${it.q}</h2>${it.visual||''}`;", 1)
updated = updated.replace("$('feedback').textContent='Pas tout à fait. Consulte la référence et essaie une autre réponse.'", "$('feedback').textContent='Pas tout à fait. '+(it.hints?.[i]||'Revois la démonstration, puis essaie une autre réponse.')", 1)
updated = updated.replace('Recommence pour consolider les indications qui ont demandé plusieurs essais.', 'Recommence pour revoir les étapes qui ont demandé plusieurs essais.')
assert all(token not in updated for token in ('« cap. »', '« bdc »', '« ital. »', '« gr. »'))
updated = build_site(updated, sign)
updated = finish_course(updated, sign, DELETE_SIGN)
updated = add_margin_order(updated, sign, DELETE_SIGN)
updated = add_practical_workshop(updated, sign, DELETE_SIGN)
updated = updated.replace('C10-correction-et-signes-DIV-2024.pdf','C10-correction-et-signes-DIV-2025.pdf').replace('Département d’infographie de Verdun (2024)','Département d’infographie de Verdun (2025)')
assert 'C10-correction-et-signes-DIV-2024.pdf' not in updated
assert chr(0x2014) not in updated
(root/'docs/correction-epreuves/index.html').write_text(updated)
print('Created standalone C11 site with six grouped lessons, revision and source memo.')
