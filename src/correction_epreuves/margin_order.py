import base64
from pathlib import Path
from lesson_words import WORD_SIGN

ROOT=Path(__file__).resolve().parent

STYLE='''
.margin-order{margin:30px 0 24px;padding-top:26px;border-top:1px solid #ccd6df;scroll-margin-top:110px}
.margin-order h3{font-size:1.4rem;line-height:1.3;margin:0 0 12px;letter-spacing:-.015em}
.margin-order-intro{max-width:780px;line-height:1.6;margin:0 0 18px;color:#465567}
.margin-order-modes{display:flex;flex-wrap:wrap;gap:9px;margin:18px 0}
.margin-order-mode{font:inherit;font-weight:650;border:1px solid #aab6c4;border-radius:9px;background:white;color:#182331;padding:11px 14px;min-height:44px;cursor:pointer}
.margin-order-mode[aria-pressed="true"]{background:#eaf2fa;border-color:#164d80;color:#164d80;box-shadow:inset 0 -3px #164d80}
.margin-order-jump{border:0;background:transparent;color:#164d80;font:inherit;text-decoration:underline;text-underline-offset:3px;padding:7px 0;margin-bottom:10px;cursor:pointer}
.margin-order-help{font-size:.9rem;line-height:1.6;color:#536171;margin:12px 0}
.margin-order-scroll{overflow-x:auto;border:1px solid #c5cfda;border-radius:8px;background:#fff;max-width:100%;scroll-margin-top:110px}
.margin-order-canvas{display:grid;width:max-content;gap:24px;padding:22px 28px 28px;align-items:start;min-height:250px}
.margin-order-canvas[data-mode="right"]{grid-template-columns:440px 290px}.margin-order-canvas[data-mode="left"]{grid-template-columns:290px 440px}.margin-order-canvas[data-mode="both"]{grid-template-columns:160px 440px 180px}
.margin-order-canvas[data-mode="right"] .order-left,.margin-order-canvas[data-mode="left"] .order-right{display:none}
.order-paragraph{border-inline:1px solid #aab6c4;padding:0 20px;min-height:180px}
.order-paragraph-label{font:.875rem system-ui,-apple-system,sans-serif;text-transform:uppercase;letter-spacing:.05em;color:#536171;margin:0 0 34px}
.order-line{font:1.2rem/1.8 Georgia,'Times New Roman',serif;white-space:nowrap;margin:0;letter-spacing:0}
.order-target{position:relative;display:inline-block;white-space:nowrap;line-height:1.8;border-radius:3px}
.order-target.is-active{background:#fff0c9}.order-target:not(.is-marked) svg{visibility:hidden}
.order-target-number{position:absolute;left:50%;top:-1.55em;transform:translateX(-50%);font:700 .875rem/1.3 system-ui,-apple-system,sans-serif;color:#164d80;background:#eaf2fa;border-radius:4px;padding:1px 5px}
.order-side-label{display:flex;justify-content:space-between;gap:8px;align-items:center;font:.875rem/1.5 system-ui,-apple-system,sans-serif;color:#164d80;margin:0 0 5px;min-height:21px;white-space:nowrap}
.order-notes{display:flex;gap:13px;align-items:flex-start;min-height:95px;padding-top:0}
.order-left .order-notes{flex-direction:row-reverse}
.order-note{opacity:0;transform:translateY(5px);transition:opacity .25s ease,transform .25s ease;flex:0 0 auto;padding:3px 0}
.order-note.is-shown{opacity:1;transform:translateY(0)}
.order-note-number{display:block;font:700 .875rem/1.3 system-ui,-apple-system,sans-serif;color:#164d80;background:#eaf2fa;border-radius:4px;width:max-content;margin:0 auto -2px;padding:1px 6px}
.order-note.is-active .order-note-number{background:#164d80;color:#fff}
.order-note-annotation{display:flex;align-items:center;gap:6px;color:#ae2536;font:1.15rem Georgia,'Times New Roman',serif;min-height:43px}
.order-note-annotation .c11-delete-sign{font-size:1.1rem}.order-note-annotation .c11-word-sign{font-size:1.05rem}
.order-result{font-size:.9rem;line-height:1.55;color:#164d80;max-width:390px;margin:25px 0 0}
.order-caption{padding:14px 16px;margin:0;border-top:1px solid #d9e0e7;background:#f8fafc;font-size:.9rem;line-height:1.55;color:#465567}
.order-explanation{min-height:110px;margin:17px 0 10px;max-width:800px}
.order-explanation h4{font-size:1.05rem;margin:0 0 7px}.order-explanation p{line-height:1.6;color:#465567;margin:0}
.order-source-examples{margin-top:24px}.order-source-examples>summary{font-weight:650;color:#164d80;cursor:pointer;padding:5px 0}
.order-source-cards{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:18px}
.order-source-card{margin:0;padding:16px;border:1px solid #cbd4dd;border-radius:9px;background:white}
.order-source-card img{width:100%;height:auto;display:block;margin-bottom:13px}.order-source-card figcaption{font-size:.9rem;line-height:1.6;color:#465567}
.order-source-detail{margin-top:16px}
.order-quiz-review{margin-left:8px}
@media(max-width:650px){.order-source-cards{grid-template-columns:1fr}.margin-order{margin-top:24px}.margin-order-mode{font-size:.9rem;padding:10px 12px}.order-explanation{min-height:175px}.order-quiz-review{margin:10px 0 0}.margin-order-help{font-size:.875rem}}
@media(prefers-reduced-motion:reduce){.margin-order *{animation:none!important;transition:none!important}}
'''


def embed(name):
    return 'data:image/png;base64,'+base64.b64encode((ROOT/'reference'/name).read_bytes()).decode()


def add_margin_order(html,sign,delete_sign):
    mark=sign.replace('class="c11-trace"','class="c11-quiz-sign"')
    overlay=mark.replace('class="c11-quiz-sign"','class="c11-quiz-sign c11-overletter"')
    word_mark=WORD_SIGN.replace('class="c11-word-sign"','class="c11-word-sign l4-static-word"')
    corrections=[
        dict(number=1,annotation=mark+'<span>ê</span>',text='Remplacer le e de « foret » par ê.'),
        dict(number=2,annotation=delete_sign,text='Enlever le deuxième t de « chatt ».'),
        dict(number=3,annotation=mark+'<span>è</span>',text='Remplacer le e de « tres » par è.'),
        dict(number=4,annotation=WORD_SIGN+'<span>noir</span>',text='Remplacer le mot « blanc » par « noir ».')
    ]
    line=f'''La <span class="order-target" data-order-target="1">for<span class="c11-exercise-letter">e{overlay}</span>t<span class="order-target-number">1</span></span> abrite un <span class="order-target" data-order-target="2">chat<span class="c11-exercise-letter">t{overlay}</span><span class="order-target-number">2</span></span> <span class="order-target" data-order-target="3">tr<span class="c11-exercise-letter">e{overlay}</span>s<span class="order-target-number">3</span></span> <span class="order-target l4-target" data-order-target="4">blanc{word_mark}<span class="order-target-number">4</span></span>.'''
    block=f'''
<section id="c11-margin-order" class="margin-order" aria-labelledby="c11-margin-order-title">
 <h3 id="c11-margin-order-title" tabindex="-1">Dans quel ordre placer les signes dans la marge?</h3>
 <p class="margin-order-intro">Sur une même ligne, on suit l’ordre de lecture des erreurs. Dans la marge, la première indication se place près du paragraphe. Les suivantes se placent en s’en éloignant, vers l’extérieur.</p>
 <p class="margin-order-intro">Quand le texte est large ou qu’une marge manque de place, on peut répartir les corrections des deux côtés. <strong>Dans chaque marge, on va toujours de l’intérieur vers l’extérieur.</strong></p>
 <div class="margin-order-modes" role="group" aria-label="Marge utilisée"><button class="margin-order-mode" data-order-mode="right" aria-pressed="true">Marge de droite</button><button class="margin-order-mode" data-order-mode="left" aria-pressed="false">Marge de gauche</button><button class="margin-order-mode" data-order-mode="both" aria-pressed="false">Deux marges</button></div>
 <p class="margin-order-help">Les numéros bleus servent seulement à suivre cette démonstration. Ils ne font pas partie des signes de correction. Sur un petit écran, fais glisser l’épreuve horizontalement pour voir les marges.</p>
 <div id="c11-order-scroll" class="margin-order-scroll" role="region" aria-label="Épreuve avec placement des corrections dans les marges" tabindex="0">
  <div id="c11-order-canvas" class="margin-order-canvas" data-mode="right" role="img" aria-label="Quatre erreurs, lues de gauche à droite. Les indications marginales seront ajoutées de l’intérieur vers l’extérieur.">
   <aside class="order-left" aria-hidden="true"><p class="order-side-label"><span>Extérieur</span><span>← Texte</span></p><div id="c11-order-left" class="order-notes"></div></aside>
   <div class="order-paragraph" aria-hidden="true"><p class="order-paragraph-label">Paragraphe · Même ligne de texte</p><p class="order-line">{line}</p><p id="c11-order-result" class="order-result" hidden>Après correction : La forêt abrite un chat très noir.</p></div>
   <aside class="order-right" aria-hidden="true"><p class="order-side-label"><span>Texte →</span><span>Extérieur</span></p><div id="c11-order-right" class="order-notes"></div></aside>
  </div><p id="c11-order-caption" class="order-caption">À droite, les indications s’ajoutent de gauche à droite, en s’éloignant du texte.</p>
 </div>
 <div class="order-explanation" aria-live="polite" aria-atomic="true"><h4 id="c11-order-step-title">D’abord, lis les erreurs de gauche à droite.</h4><p id="c11-order-step-description">Quatre corrections sont prévues sur la même ligne. Avance pour voir où chaque indication se place dans la marge.</p></div>
 <div class="c11-controls" role="group" aria-label="Commandes de l’ordre des signes"><button id="c11-order-previous" class="c11-control" disabled>Précédent</button><button id="c11-order-next" class="c11-control c11-forward">Suivant</button><button id="c11-order-replay" class="c11-control">Rejouer</button><button id="c11-order-pause" class="c11-control" hidden>Pause</button></div><p id="c11-order-timing" class="c11-timing">0 correction sur 4 · À ton rythme.</p>
 <details class="order-source-examples"><summary>Voir les exemples du PDF, pages 3 et 4</summary><div class="order-source-cards"><figure class="order-source-card"><img src="{embed('marges-page3-detail.png')}" alt="Extrait de la page 3 : deux indications se suivent dans la marge droite, en regard de deux erreurs sur la même ligne."><figcaption><strong>Page 3, méthode Ramat.</strong> Les deux indications dans la marge droite suivent l’ordre des erreurs de la ligne, du texte vers l’extérieur.</figcaption></figure><figure class="order-source-card"><img src="{embed('marges-page4-detail.png')}" alt="Extrait de la page 4 : plusieurs indications marginales s’alignent à différentes distances du texte."><figcaption><strong>Page 4, méthode Modulo.</strong> Plusieurs indications d’une même ligne occupent la marge, en s’éloignant du paragraphe.</figcaption></figure></div><button class="memo-button order-source-detail" data-open-memo data-margin-reference aria-haspopup="dialog">Voir les pages 3 et 4 en entier</button><p class="margin-order-help">Source : C10-correction-et-signes-DIV-2025.pdf, Département d’infographie de Verdun, 2025. La démonstration ci-dessus simplifie la mise en page et reprend les tracés déjà étudiés.</p></details>
</section>
'''
    # Keep the commands close to the canvas so small screens can show both together.
    explanation_start=block.index(' <div class="order-explanation"')
    controls_start=block.index(' <div class="c11-controls"',explanation_start)
    references_start=block.index(' <details class="order-source-examples"',controls_start)
    block=block[:explanation_start]+block[controls_start:references_start]+block[explanation_start:controls_start]+block[references_start:]
    anchor='<div class="c11-bottom"><p>Le signe repère l’endroit; la rectification indique ce qu’il faut changer.</p>'
    assert anchor in html
    html=html.replace(anchor,block+anchor,1)
    intro='<ol class="c11-steps" aria-label="Étapes de la démonstration">'
    html=html.replace(intro,'<button class="margin-order-jump" data-order-jump>Voir comment organiser plusieurs corrections dans les marges</button>'+intro,1)
    review_button='<button id="c11-review" class="c11-review" type="button">Revoir la démonstration</button>'
    assert review_button in html
    html=html.replace(review_button,review_button+'<button id="c11-order-review" class="c11-review order-quiz-review" type="button">Revoir l’ordre dans les marges</button>',1)
    source=f'''<details id="c11-memo-margin-examples"><summary>Exemples de correction : pages 3 et 4</summary><p class="memo-description">Ces deux exemples montrent le report des signes dans les marges. La page 3 utilise les deux côtés du texte. Observe aussi l’ordre des indications d’une même ligne dans la page 4.</p><button id="c11-order-reference-zoom" class="memo-button" aria-pressed="false">Agrandir les exemples</button><div class="memo-sheet"><img src="{embed('c10-3.png')}" alt="Page 3 complète, méthode Ramat : texte annoté à gauche et texte corrigé à droite." loading="lazy"></div><div class="memo-sheet"><img src="{embed('c10-4.png')}" alt="Page 4 complète, méthode Modulo : texte annoté à gauche et texte corrigé à droite." loading="lazy"></div></details>'''
    source_anchor='<p class="memo-description small">Source : C10-correction-et-signes-DIV-2025.pdf, Département d’infographie de Verdun, 2025, pages 1 et 2.</p>'
    assert source_anchor in html
    html=html.replace(source_anchor,source+source_anchor.replace('pages 1 et 2','pages 1 à 4'),1)
    html=html.replace('</style>',STYLE+'</style>',1)
    script=r'''
<script>
(()=>{
 const corrections=ORDER_CORRECTIONS;
 const root=document.getElementById('c11-margin-order'),el=name=>document.getElementById('c11-order-'+name);
 let mode='right',stage=0,timer=null,playing=false;
 const captions={right:'À droite, les indications s’ajoutent de gauche à droite, en s’éloignant du texte.',left:'À gauche, les indications s’ajoutent de droite à gauche, en s’éloignant du texte.',both:'Dans cet exemple, les corrections 1 et 2 sont reportées à gauche, les corrections 3 et 4 à droite. Chaque marge se lit de l’intérieur vers l’extérieur.'};
 function stop(){clearTimeout(timer);timer=null;playing=false;el('pause').hidden=true;}
 function side(number){return mode==='left'||mode==='both'&&number<=2?'left':'right';}
 function place(){
  el('left').replaceChildren();el('right').replaceChildren();
  corrections.forEach(c=>{const note=document.createElement('div');note.className='order-note';note.dataset.note=String(c.number);note.innerHTML=`<span class="order-note-number">${c.number}</span><span class="order-note-annotation">${c.annotation}</span>`;el(side(c.number)).append(note);});
 }
 function revealCurrent(){
  if(!stage||!root.checkVisibility())return;
  const note=root.querySelector(`[data-note="${stage}"]`),scroll=el('scroll'),outer=scroll.getBoundingClientRect(),box=note.getBoundingClientRect();
  if(box.left<outer.left+16)scroll.scrollLeft-=outer.left+16-box.left;else if(box.right>outer.right-16)scroll.scrollLeft+=box.right-outer.right+16;
 }
 function render(){
  el('canvas').dataset.mode=mode;
  root.querySelectorAll('[data-order-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.orderMode===mode)));
  root.querySelectorAll('[data-order-target]').forEach(target=>{const number=Number(target.dataset.orderTarget);target.classList.toggle('is-marked',number<=stage);target.classList.toggle('is-active',number===stage);});
  root.querySelectorAll('[data-note]').forEach(note=>{const number=Number(note.dataset.note);note.classList.toggle('is-shown',number<=stage);note.classList.toggle('is-active',number===stage);});
  el('caption').textContent=captions[mode];el('previous').disabled=stage===0;el('next').disabled=stage===4;el('result').hidden=stage!==4;
  el('timing').textContent=`${stage} correction${stage>1?'s':''} sur 4 · ${playing?'Lecture en cours, 6 secondes par correction.':'À ton rythme.'}`;
  let description='Quatre corrections sont prévues sur la même ligne. Avance pour voir où chaque indication se place dans la marge.';
  if(stage){const current=corrections[stage-1];let placement='';if(mode==='right')placement=stage===1?'La première indication se place tout près du texte, dans la marge droite.':'Cette indication se place à droite de la précédente, donc plus loin du texte.';else if(mode==='left')placement=stage===1?'La première indication se place tout près du texte, dans la marge gauche.':'Cette indication se place à gauche de la précédente, donc plus loin du texte.';else placement=stage===1?'On commence près du texte, dans la marge gauche.':stage===2?'La deuxième indication se place plus à gauche, vers l’extérieur.':stage===3?'On commence maintenant près du texte dans la marge droite. Chaque côté a son propre ordre vers l’extérieur.':'La quatrième indication se place à droite de la troisième, vers l’extérieur.';description=current.text+' '+placement;}
  el('step-title').textContent=stage?`Correction ${stage} : ${stage===1||mode==='both'&&stage===3?'près du paragraphe':'un peu plus vers l’extérieur'}`:'D’abord, lis les erreurs de gauche à droite.';
  el('step-description').textContent=description;
  const placed=corrections.filter(c=>c.number<=stage).map(c=>`Correction ${c.number} dans la marge ${side(c.number)==='left'?'gauche':'droite'} : ${c.text}`).join(' ');
  el('canvas').setAttribute('aria-label',`${stage} correction${stage>1?'s':''} reportée${stage>1?'s':''}. ${placed} ${captions[mode]}`);
  revealCurrent();
 }
 function manual(next){stop();stage=Math.max(0,Math.min(4,next));render();if(innerWidth<=650)el('scroll').scrollIntoView({block:'start'});}
 function advance(){if(!playing)return;if(stage===4){stop();render();return;}stage++;render();timer=setTimeout(advance,6000);}
 root.querySelectorAll('[data-order-mode]').forEach(b=>b.onclick=()=>{stop();mode=b.dataset.orderMode;stage=0;place();render();el('scroll').scrollLeft=mode==='left'?el('scroll').scrollWidth:0;});
 el('previous').onclick=()=>manual(stage-1);el('next').onclick=()=>manual(stage+1);el('replay').onclick=()=>{stop();stage=0;playing=true;render();el('pause').hidden=false;el('pause').focus();if(innerWidth<=650)el('scroll').scrollIntoView({block:'start'});timer=setTimeout(advance,6000);};el('pause').onclick=()=>{stop();render();el('replay').focus();};
 document.querySelector('[data-order-jump]').onclick=()=>{root.scrollIntoView({block:'start'});document.getElementById('c11-margin-order-title').focus({preventScroll:true});};
 document.getElementById('c11-order-review').onclick=()=>{document.getElementById('c11-review').click();root.scrollIntoView({block:'start'});document.getElementById('c11-margin-order-title').focus({preventScroll:true});};
 document.getElementById('c11-start').addEventListener('click',()=>{stop();render();});
 document.addEventListener('c11-lesson-change',event=>{if(event.detail.id!=='method'&&playing){stop();render();}});document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing){stop();render();}});
 document.addEventListener('click',event=>{if(event.target.closest('[data-open-memo]')&&playing){stop();render();}if(event.target.closest('[data-margin-reference]')){const details=document.getElementById('c11-memo-margin-examples');details.open=true;details.scrollIntoView({block:'start'});}});
 const zoom=document.getElementById('c11-order-reference-zoom'),memo=document.getElementById('c11-memo');zoom.onclick=()=>document.getElementById('c11-memo-zoom').click();new MutationObserver(()=>{const large=memo.classList.contains('is-large');zoom.setAttribute('aria-pressed',String(large));zoom.textContent=large?'Réduire les exemples':'Agrandir les exemples';}).observe(memo,{attributes:true,attributeFilter:['class']});
 place();render();
})();
</script>
'''
    import json
    return html.replace('</body>',script.replace('ORDER_CORRECTIONS',json.dumps(corrections,ensure_ascii=False))+'</body>',1)
