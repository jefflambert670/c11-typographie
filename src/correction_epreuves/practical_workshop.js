const $=id=>document.getElementById(id), root=$('c11-practical-workshop'), proof=$('wp-proof');
const cards=Object.fromEntries(DATA.cards.map(c=>[c.id,c]));
const tracking=window.C11Progress;
const record=tracking?.register('workshop-1','Atelier pratique','Sept corrections','','',DATA.expected);
let ready=false;
const snapshot=()=>({state,emptyHintUsed});
let state=record?.state?.state||{text:{},margin:{}}, history=[], selected=null, erasing=false, zones=false, assessment=null, drag=null, touch=null, suppressClick=false, emptyHintUsed=record?.state?.emptyHintUsed||false;
const escape=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const announce=message=>{$('wp-live').textContent=message;};
function clearFeedback(){assessment=null;$('wp-feedback').hidden=true;$('wp-corrected').hidden=true;root.dataset.result='ready';}
function remember(){history.push(JSON.stringify(state));if(history.length>40)history.shift();clearFeedback();}
function placedAttrs(region,key){return ` data-wp-placement="${region}" data-placement-key="${key}" data-placed-card="${state[region][key]}" draggable="true"`;}
function grade(region,key){return assessment?.[region][key]||'';}
function gapMarkup(key,label,space){const card=cards[state.text[key]];return `<span class="wp-gap${space?' wp-space':''} ${grade('text',key)}" data-gap-target="${key}"${card?placedAttrs('text',key):''}><button class="wp-gap-hit" data-focus-target="${key}" tabindex="-1" aria-label="${escape(label)}${card?', signe posé':''}"></button>${card?card.glyph:''}</span>`;}
function wordMarkup(word,l,w){
 const key=`w:${l}:${w}`,card=cards[state.text[key]], missing=assessment?.missing.has(key);
 let inside='';for(let i=0;i<word.length;i++){
  if(i)inside+=gapMarkup(`g:${l}:${w}:${i}`,`Ligne ${l+1}, dans « ${word} », entre ${word[i-1]} et ${word[i]}`,false);
  const ck=`c:${l}:${w}:${i}`,c=cards[state.text[ck]];
  inside+=`<button class="wp-letter ${grade('text',ck)}" data-letter-target="${ck}" data-focus-target="${ck}" tabindex="-1" aria-label="Ligne ${l+1}, lettre ${escape(word[i])}, position ${i+1} dans ${escape(word)}${c?', signe posé':''}"${c?placedAttrs('text',ck):''}>${escape(word[i])}${c?c.glyph:''}</button>`;
 }
 return `<span class="wp-word ${grade('text',key)}${missing?' wp-missing':''}" data-word-target="${key}"${card?placedAttrs('text',key):''}>${inside}${card?card.glyph:''}</span>`;
}
function render(){
 if(ready)tracking?.edit("workshop-1",snapshot());
 const active=document.activeElement?.dataset.focusTarget;
 let html='<div class="wp-column-label"><span>Extérieur ←</span><span>Texte</span></div><div class="wp-column-label wp-center-label">Épreuve à corriger</div><div class="wp-column-label"><span>Texte</span><span>→ Extérieur</span></div>';
 DATA.lines.forEach((words,l)=>{
  const margin=side=>`<div class="wp-margin-line" data-line="${l}" data-side="${side}">`+[0,1,2].map(rank=>{
   const key=`m:${l}:${side}:${rank}`,card=cards[state.margin[key]];
   return `<button class="wp-slot ${card?'has-note ':''}${grade('margin',key)}" data-margin-target="${key}" data-rank="${rank+1}" aria-label="Ligne ${l+1}, marge de ${side==='left'?'gauche':'droite'}, case ${rank+1} depuis le texte${card?', '+escape(card.label):', vide'}"${card?placedAttrs('margin',key):''}>${card?'<span class="wp-note" aria-hidden="true">'+card.note+'</span>':''}</button>`;
  }).join('')+'</div>';
  html+=margin('left')+`<div class="wp-text-line" data-line="${l}" aria-label="Ligne ${l+1}">`+words.map((word,w)=>wordMarkup(word,l,w)+(w<words.length-1?gapMarkup(`s:${l}:${w}`,`Ligne ${l+1}, espace entre « ${word} » et « ${words[w+1]} »`,true):'')).join('')+'</div>'+margin('right');
 });
 proof.innerHTML=html;proof.classList.toggle('show-zones',zones);proof.classList.toggle('is-erasing',erasing);setInsertionMode();
 const targets=[...proof.querySelectorAll('[data-focus-target]')],current=targets.find(t=>t.dataset.focusTarget===active)||targets[0];
 current.tabIndex=0;if(active&&document.activeElement===document.body)current.focus({preventScroll:true});
 $('wp-undo').disabled=!history.length;$('wp-reset').disabled=!Object.keys(state.text).length&&!Object.keys(state.margin).length;
 document.querySelectorAll('[data-wp-card]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.wpCard===selected)));
 $('wp-erase').setAttribute('aria-pressed',String(erasing));$('wp-zones').setAttribute('aria-pressed',String(zones));
 $('wp-selection').textContent=erasing?'Mode effacement : clique sur un signe posé pour le retirer.':selected?cards[selected].label+' : dépose le repérage dans le texte ou la rectification dans une marge.':'Choisis un signe dans la banque pour commencer.';
}
function setInsertionMode(){proof.classList.toggle('is-inserting',cards[drag?.card||selected]?.kind==='insert');}
function selectCard(id){selected=id;erasing=false;render();announce(cards[id].label+' sélectionné.');}
function resolve(element,x,y,cardId){
 if(!element||!root.contains(element))return null;
 const slot=element.closest('[data-margin-target]');if(slot)return {region:'margin',key:slot.dataset.marginTarget,element:slot};
 const row=element.closest('.wp-text-line');if(!row)return null;
 const card=cards[cardId];if(!card)return null;
 let target;
 if(card.kind==='insert'){
  target=element.closest('[data-gap-target]');
  if(!target){let distance=Infinity;for(const gap of row.querySelectorAll('[data-gap-target]')){const r=gap.getBoundingClientRect(),d=Math.abs(r.left+r.width/2-x);if(d<distance){distance=d;target=gap;}}}
 }else if(['word','italic','caps'].includes(card.kind))target=element.closest('[data-word-target]');
 else target=element.closest('[data-letter-target]');
 if(!target)return null;
 return {region:'text',key:target.dataset.gapTarget||target.dataset.letterTarget||target.dataset.wordTarget,element:target};
}
function place(destination,payload){
 if(!destination||!payload?.card)return false;
 const {region,key}=destination, source=payload.source;
 if(source?.region===region&&source.key===key)return false;
 remember();const displaced=state[region][key];
 // Within the text or within the margins, dragging moves an annotation.
 // Between text and margin, copy it to keep both parts of the correction.
 if(source?.region===region){if(displaced)state[region][source.key]=displaced;else delete state[region][source.key];}
 state[region][key]=payload.card;selected=payload.card;erasing=false;render();announce(region==='text'?'Signe de repérage placé dans le texte.':'Rectification placée dans la marge.');return true;
}
function removeAt(element){const target=element.closest('[data-wp-placement]');if(!target)return;remember();delete state[target.dataset.wpPlacement][target.dataset.placementKey];render();announce('Signe retiré.');}
function sourceAt(element){const bank=element.closest('[data-wp-card]');if(bank)return {card:bank.dataset.wpCard};const placed=element.closest('[data-wp-placement]');if(placed)return {card:placed.dataset.placedCard,source:{region:placed.dataset.wpPlacement,key:placed.dataset.placementKey}};return null;}
function clearHover(){proof.querySelectorAll('.wp-hover').forEach(e=>e.classList.remove('wp-hover'));}
root.addEventListener('click',event=>{
 if(suppressClick){event.preventDefault();return;}
 const bank=event.target.closest('[data-wp-card]');if(bank){selectCard(bank.dataset.wpCard);return;}
 if(!proof.contains(event.target))return;if(erasing){removeAt(event.target);return;}if(!selected){announce('Choisis d’abord une carte dans la banque.');return;}
 const r=event.target.getBoundingClientRect();place(resolve(event.target,event.detail?event.clientX:r.left+r.width/2,event.detail?event.clientY:r.top+r.height/2,selected),{card:selected});
});
proof.addEventListener('keydown',event=>{
 const target=event.target.closest('[data-focus-target]');
 if(['Delete','Backspace'].includes(event.key)&&event.target.closest('[data-wp-placement]')){event.preventDefault();removeAt(event.target);return;}
 if(!target||!['ArrowLeft','ArrowRight','Home','End'].includes(event.key))return;
 event.preventDefault();const all=[...proof.querySelectorAll('[data-focus-target]')],index=all.indexOf(target),next=event.key==='Home'?0:event.key==='End'?all.length-1:Math.max(0,Math.min(all.length-1,index+(event.key==='ArrowRight'?1:-1)));
 target.tabIndex=-1;all[next].tabIndex=0;all[next].focus();
});
root.addEventListener('dragstart',event=>{
 const payload=sourceAt(event.target);if(!payload)return;drag=payload;selected=payload.card;erasing=false;setInsertionMode();event.dataTransfer.effectAllowed='copyMove';event.dataTransfer.setData('application/x-c11-sign',JSON.stringify(payload));event.dataTransfer.setData('text/plain',cards[payload.card].label);
});
proof.addEventListener('dragover',event=>{if(!drag)return;const target=resolve(event.target,event.clientX,event.clientY,drag.card);clearHover();if(target){event.preventDefault();target.element.classList.add('wp-hover');event.dataTransfer.dropEffect=drag.source?.region===target.region?'move':'copy';}});
proof.addEventListener('drop',event=>{if(!drag)return;event.preventDefault();const payload=drag,destination=resolve(event.target,event.clientX,event.clientY,payload.card);drag=null;place(destination,payload);clearHover();setInsertionMode();});
document.addEventListener('dragend',()=>{drag=null;clearHover();setInsertionMode();});
// Pointer dragging supports touch and pen; a short tap still selects a card.
root.addEventListener('pointerdown',event=>{
 if(event.button!==0)return;const bank=event.target.closest('[data-wp-card]');if(bank)selectCard(bank.dataset.wpCard);
 if(event.pointerType==='mouse')return;const payload=sourceAt(event.target);if(!payload)return;
 touch={id:event.pointerId,payload,startX:event.clientX,startY:event.clientY,x:event.clientX,y:event.clientY,started:false,source:event.target};
});
root.addEventListener('pointermove',event=>{
 if(!touch||touch.id!==event.pointerId)return;touch.x=event.clientX;touch.y=event.clientY;
 if(!touch.started&&Math.hypot(touch.x-touch.startX,touch.y-touch.startY)<7)return;
 event.preventDefault();if(!touch.started){touch.started=true;drag=touch.payload;selected=drag.card;setInsertionMode();touch.source.setPointerCapture?.(event.pointerId);const ghost=document.createElement('div');ghost.className='wp-ghost';ghost.innerHTML='<span class="wp-card-visual">'+cards[drag.card].note+'</span>';document.body.append(ghost);touch.ghost=ghost;touch.frame=requestAnimationFrame(touchScroll);}
 touch.ghost.style.left=(touch.x+14)+'px';touch.ghost.style.top=(touch.y+14)+'px';clearHover();const destination=resolve(document.elementFromPoint(touch.x,touch.y),touch.x,touch.y,drag.card);destination?.element.classList.add('wp-hover');
},{passive:false});
function touchScroll(){if(!touch?.started)return;const r=$('wp-board-scroll').getBoundingClientRect();if(touch.y>0&&touch.y<innerHeight){if(touch.y<90)window.scrollBy(0,-12);else if(touch.y>innerHeight-70)window.scrollBy(0,12);}if(touch.y>=r.top&&touch.y<=r.bottom){if(touch.x<r.left+40)$('wp-board-scroll').scrollLeft-=12;else if(touch.x>r.right-40)$('wp-board-scroll').scrollLeft+=12;}touch.frame=requestAnimationFrame(touchScroll);}
function endTouch(event,cancelled){if(!touch||touch.id!==event.pointerId)return;if(touch.started){event.preventDefault();if(!cancelled)place(resolve(document.elementFromPoint(event.clientX,event.clientY),event.clientX,event.clientY,touch.payload.card),touch.payload);suppressClick=true;setTimeout(()=>{suppressClick=false;},350);}cancelAnimationFrame(touch.frame);touch.ghost?.remove();touch=null;drag=null;clearHover();setInsertionMode();}
root.addEventListener('pointerup',event=>endTouch(event,false));root.addEventListener('pointercancel',event=>endTouch(event,true));
function validate(){
 if(!Object.keys(state.text).length&&!Object.keys(state.margin).length&&!emptyHintUsed){
  emptyHintUsed=true;tracking?.assess('workshop-1',snapshot(),{hint:true,attempt:false});root.dataset.result='pending';
  const feedback=$('wp-feedback');feedback.className='wp-feedback';
  feedback.innerHTML='<h3>Un indice</h3><p>Relis la commande, puis cherche les lettres, les mots et les espaces à corriger. Pour chaque changement, il faut un signe dans le texte et une indication dans la marge.</p><p>Fais une tentative. Si tu vérifies encore sans rien placer, tu verras les explications du corrigé.</p>';
  feedback.hidden=false;feedback.focus();announce('Un indice est affiché, sans le corrigé.');return;
 }
 const showAnswer=!Object.keys(state.text).length&&!Object.keys(state.margin).length;
 const keysFor=expected=>expected.acceptedKeys||[expected.key];
 const result={text:{},margin:{},missing:new Set()}, issues=[],expectedKeys=new Set(DATA.expected.flatMap(keysFor));let correctText=0,correctMargin=0;
 for(const key of Object.keys(state.text))result.text[key]='wp-wrong';
 for(const expected of DATA.expected){
  const placed=keysFor(expected).filter(key=>state.text[key]),valid=placed.filter(key=>cards[state.text[key]].kind===expected.kind);
  if(valid.length){result.text[valid[0]]='wp-good';correctText++;}
  else{result.missing.add(expected.word);issues.push(expected.label+' : '+(placed.length?'revois le signe de repérage.':'repérage à placer ou à déplacer.'));}
  if(placed.length>1)issues.push(expected.label+' : garde un seul signe de repérage pour cette correction.');
 }
 const extra=Object.keys(state.text).filter(key=>!expectedKeys.has(key));if(extra.length)issues.push(`${extra.length} signe${extra.length>1?'s':''} de repérage à retirer ou à déplacer : il n’y a que sept interventions dans ce texte.`);
 for(const [key,id] of Object.entries(state.margin)){
  const matches=Object.entries(state.margin).filter(([k,v])=>v===id),expected=DATA.expected.find(e=>e.card===id);
  const good=expected&&+key.split(':')[1]===expected.line&&matches.length===1;
  result.margin[key]=good?'wp-good':'wp-wrong';if(good)correctMargin++;
 }
 for(const expected of DATA.expected){
  const found=Object.keys(state.margin).some(key=>state.margin[key]===expected.card&&result.margin[key]==='wp-good');
  if(!found)issues.push('Marge, ligne '+(expected.line+1)+' : '+cards[expected.card].label.toLowerCase()+(Object.values(state.margin).includes(expected.card)?', indication à déplacer ou à garder en un seul exemplaire.':', indication à ajouter.'));
 }
 const unwanted=Object.entries(state.margin).filter(([key,id])=>!DATA.expected.some(e=>e.card===id));if(unwanted.length)issues.push('Certaines indications en marge ne sont pas demandées. Relis la commande avant de les garder.');
 for(let line=0;line<DATA.lines.length;line++)for(const side of ['left','right']){
  const entries=Object.entries(state.margin).filter(([key])=>key.startsWith(`m:${line}:${side}:`)).sort(([a],[b])=>+a.split(':')[3]- +b.split(':')[3]);
  if(!entries.length)continue;
  let orderError=entries.some(([key],i)=>+key.split(':')[3]!==i),last=-1;
  for(const [key,id] of entries){const e=DATA.expected.find(e=>e.card===id&&e.line===line);if(!e)continue;if(e.order<last)orderError=true;last=e.order;}
  if(orderError){for(const [key] of entries)if(result.margin[key]==='wp-good')result.margin[key]='wp-order-wrong';issues.push(`Ligne ${line+1}, marge de ${side==='left'?'gauche':'droite'} : commence à la case 1 près du texte, sans laisser de trou, et suis l’ordre des erreurs en allant vers l’extérieur.`);}
 }
 const success=correctText===7&&correctMargin===7&&!issues.length;
 tracking?.assess('workshop-1',snapshot(),{ok:success,attempt:!!(Object.keys(state.text).length||Object.keys(state.margin).length),detail:correctText===7&&!success?'Report en marge à revoir.':'Texte et marges à vérifier.'});
 selected=null;erasing=false;assessment=result;render();root.dataset.result=success?'success':'checked';
 const feedback=$('wp-feedback');feedback.hidden=false;feedback.classList.toggle('success',success);
 feedback.innerHTML='<h3>'+(success?'Tu as corrigé toute l’épreuve!':'Regarde tes placements')+'</h3><p><strong>'+correctText+' / 7 repérages</strong> dans le texte · <strong>'+correctMargin+' / 7 rectifications</strong> sur la bonne ligne.</p>'+(success?'<p>Les indications suivent aussi le bon ordre dans chaque marge.</p>':'<p>Vert : bon emplacement. Rouge : à revoir. Orange : ordre à revoir ou repérage manquant.</p><ul>'+issues.map(s=>'<li>'+escape(s)+'</li>').join('')+'</ul>');
 if(showAnswer){
  const solution=document.createElement('div'),heading=document.createElement('h4');
  heading.textContent='Texte corrigé';solution.append(heading,$('wp-corrected').querySelector('p').cloneNode(true));feedback.append(solution);
 }
 $('wp-corrected').hidden=!success;announce(success?'Atelier réussi : les sept corrections et les marges sont bien placées.':correctText+' repérages et '+correctMargin+' rectifications bien placés. Consulte les conseils sous l’épreuve.');
 feedback.scrollIntoView({block:'start',behavior:'instant'});
}
$('wp-check').addEventListener('click',validate);
$('wp-undo').addEventListener('click',()=>{if(!history.length)return;state=JSON.parse(history.pop());clearFeedback();render();announce('Dernier geste annulé.');});
$('wp-erase').addEventListener('click',()=>{erasing=!erasing;selected=null;render();});
$('wp-zones').addEventListener('click',()=>{zones=!zones;render();});
$('wp-reset').addEventListener('click',()=>{emptyHintUsed=false;remember();state={text:{},margin:{}};selected=null;erasing=false;render();announce('Épreuve remise à zéro. Tu peux annuler ce geste.');});
const review=$('c11-lesson-review');
function updateWidth(){document.body.classList.toggle('workshop-active',!review.hidden&&!$('wp-workshop-view').hidden);}
document.querySelectorAll('[data-practice-view]').forEach(button=>button.addEventListener('click',()=>{
 const workshop=button.dataset.practiceView==='workshop';$('wp-workshop-view').hidden=!workshop;$('wp-quiz-view').hidden=workshop;
 document.querySelectorAll('[data-practice-view]').forEach(b=>b.setAttribute('aria-pressed',String(b===button)));updateWidth();
}));
new MutationObserver(updateWidth).observe(review,{attributes:true,attributeFilter:['hidden']});
render();ready=true;updateWidth();
