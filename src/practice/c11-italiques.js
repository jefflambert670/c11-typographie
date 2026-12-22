(() => {
 const box = document.getElementById("detail");
 function revealRule() {
  if (!/^#regle-\d+$/.test(location.hash)) return;
  const rule = document.getElementById(location.hash.slice(1));
  if (!rule || !box.contains(rule)) return;
  box.open = true;
  rule.open = true;
  requestAnimationFrame(() => {
   rule.querySelector("summary").focus({preventScroll:true});
   rule.scrollIntoView({block:"start"});
  });
 }
 window.addEventListener("hashchange", revealRule);
 document.querySelectorAll('a[href^="#regle-"]').forEach(link => link.addEventListener("click", () => {
  if (link.hash === location.hash) revealRule();
 }));
 box.querySelectorAll("[data-back-memo]").forEach(link => link.addEventListener("click", () => {
  box.querySelectorAll("details[open]").forEach(rule => rule.open = false);
  box.open = false;
  requestAnimationFrame(() => document.getElementById(link.hash.slice(1))?.querySelector('a[href^="#regle-"]')?.focus({preventScroll:true}));
 }));
 revealRule();
})();
(()=>{
const tracking=window.C11Progress;
const create=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n;};
const control=(label,fn)=>{const e=create("button","pilot-action",label);e.type="button";e.addEventListener("click",fn);return e;};
const feedback=()=>{const e=create("div","pilot-result");e.setAttribute("role","status");return e;};
const renderFeedback=(e,title,rows=[],ok)=>{
 if(ok===undefined)delete e.dataset.result;else e.dataset.result=ok?"correct":"wrong";
 e.replaceChildren(create("p","",title));
 if(rows.length){const ol=create("ol");for(const row of rows){const li=create("li","",row);if(/^(À revoir|Juste|Indice)/u.test(row))li.dataset.result=row.startsWith("Indice")?"pending":row.startsWith("À revoir")?"wrong":"correct";ol.append(li);}e.append(ol);}
};
function markResult(node,ok,unanswered=false){
 node.dataset.result=ok===null?"pending":ok?"correct":"wrong";
 let badge=node.querySelector(":scope > .pilot-assessment");
 if(!badge){badge=create("span","pilot-assessment");node.append(badge);}
 badge.textContent=unanswered?"Non évaluée":ok===null?"À essayer":ok?"Réponse juste":"À revoir";
}
function unchangedButton(label, onChange){
 const button=control("Rien à corriger",()=>onChange(button.getAttribute("aria-pressed")!=="true"));
 button.setAttribute("aria-label",label);
 return button;
}
function showDecision(button,confirmed,hasSigns){
 button.disabled=hasSigns;
 button.setAttribute("aria-pressed",String(confirmed));
}
function clearResult(node){delete node.dataset.result;node.querySelector(":scope > .pilot-assessment")?.remove();}
const simple=[
 {a:"Titre d’un livre : ",w:"La route du lac",z:".",answer:true,why:"Mets le titre du livre en italique."},
 {a:"Marque d’un camion : ",w:"Ford",z:".",answer:false,why:"Le nom de la marque reste en caractères droits."},
 {a:"Nom d’un voilier : ",w:"Écume bleue",z:".",answer:true,why:"Mets le nom donné au voilier en italique."},
 {a:"Note de musique : ",w:"sol",z:".",answer:true,why:"Mets le nom de la note en italique."},
 {a:"Unité de mesure : ",w:"kg",z:".",answer:false,why:"Le symbole de kilogramme reste en caractères droits."}
];
const duo=[
 {a:"J’ai mangé un ",w:"sandwich",z:".",answer:false,why:"Ici, on parle de ce qu’on mange, pas du mot lui-même. Garde les caractères droits."},
 {a:"Le mot ",w:"sandwich",z:" compte huit lettres.",answer:true,why:"Ici, on parle du mot lui-même. Mets sandwich en italique."},
 {a:"Je coupe du ",w:"papier",z:".",answer:false,why:"Ici, on parle de la matière utilisée. Garde les caractères droits."},
 {a:"Le mot ",w:"papier",z:" commence par un p.",answer:true,why:"Ici, on parle du mot lui-même. Mets papier en italique."},
 {a:"",w:"Si",z:" tu veux, on commence.",answer:false,why:"Ici, « si » commence une phrase qui pose une condition. Ce n’est pas une note de musique : garde les caractères droits."},
 {a:"Elle joue un ",w:"si",z:".",answer:true,why:"Ici, si est une note de musique. Mets-le en italique."}
];
function mountChoices(host,questions){
 const kind=host.id==='pilot-simple'?'simple':'duo';
 questions.forEach((q,n)=>tracking?.register(`ital-${kind}-${n+1}`,kind==='simple'?'Choisir italique ou romain':'Le mot et son contexte',q.a+q.w+q.z,q.answer?'Italique':'Romain',q.why,q));
 let qi=tracking?.position(host.id)||0;
 function view(focus=false){
  const q=questions[qi], block=create("div"), line=create("p","pilot-sentence");
  line.tabIndex=-1;
  line.append(q.a,create("strong","",q.w),q.z);
  const result=feedback(),bar=create("div","pilot-actions");
  const next=control(qi===questions.length-1?"Reprendre":"Phrase suivante",()=>{qi=(qi+1)%questions.length;tracking?.position(host.id,qi);view(true);});
  next.disabled=true;
  const options=[false,true].map(v=>{
   const b=control(v?"Italique":"Romain",()=>{
    next.disabled=false;tracking?.assess(`ital-${kind}-${qi+1}`,v,{ok:v===q.answer});
    for(const[other,btn]of options)btn.setAttribute("aria-pressed",String(v===other));
    line.querySelector("strong").style.fontStyle=v?"italic":"normal";
    for(const[,btn]of options)delete btn.dataset.result;b.dataset.result=v===q.answer?"correct":"wrong";
    renderFeedback(result,(v===q.answer?"Oui. ":"Pas tout à fait. ")+q.why,[],v===q.answer);
   });
   b.setAttribute("aria-pressed","false");if(v)b.style.fontStyle="italic";return [v,b];
  });
  const restored=tracking?.get(`ital-${kind}-${qi+1}`);
  if(restored?.state!==null&&restored?.state!==undefined){
   const v=restored.state;next.disabled=false;line.querySelector('strong').style.fontStyle=v?'italic':'normal';
   for(const [value,b]of options)b.setAttribute('aria-pressed',String(value===v));
   renderFeedback(result,(v===q.answer?'Oui. ':'Pas tout à fait. ')+q.why,[],v===q.answer);
  }
  for(const[,button]of options)bar.append(button);bar.append(next);
  block.append(create("p","pilot-progress",`Exemple ${qi+1} sur ${questions.length}`),line,bar,result);
  host.replaceChildren(block);if(focus)line.focus();
 }
 view();
}
mountChoices(document.querySelector("#pilot-simple"),simple);
mountChoices(document.querySelector("#pilot-duo"),duo);
function tokens(text){return text.match(/[^ \t\r\n]+|[ \t\r\n]+/gu)||[];}
function splitWord(part){return part.match(/^([«“(]*[  ]*)(.*?)([  ]*[»”.,!?;:…)]+)?$/u).slice(1).map(v=>v||"");}
function placeWord(p,lead,w,tail){
 if(lead||tail){const wrap=create("span","pilot-token");wrap.append(lead,w,tail);p.append(wrap);}
 else p.append(w);
}
function word(label,index,handler){
 const w=create("button","pilot-word",label);w.type="button";
 w.setAttribute("aria-pressed","false");
 w.addEventListener("click",()=>handler(index,w));return w;
}
function exercise(host,lines){
 const kind=host.id==='pilot-mini'?'mini':'advanced';
 lines.forEach((q,n)=>tracking?.register(`ital-${kind}-${n+1}`,kind==='mini'?'Choisir les mots':'Pour aller plus loin',q.text,JSON.stringify(q.ital),q.why,q));
 const snapshot=i=>({selected:[...current[i]],hintUsed:hintUsed[i],...(confirmed[i]&&{confirmed:true})});
 const current=lines.map((_,i)=>new Set(tracking?.get(`ital-${kind}-${i+1}`).state?.selected||[]));
 const confirmed=lines.map((_,i)=>Boolean(tracking?.get(`ital-${kind}-${i+1}`).state?.confirmed));
 const nodes=[],sentences=[],decisions=[],hintUsed=lines.map((_,i)=>tracking?.get(`ital-${kind}-${i+1}`).state?.hintUsed||false);
 const result=feedback(),actions=create("div","pilot-actions");
 for(const [i,line]of lines.entries()){
  const p=create("p","pilot-sentence");sentences.push(p);nodes[i]=[];
  const update=()=>{
   if(current[i].size)confirmed[i]=false;
   showDecision(decisions[i],confirmed[i],current[i].size>0);
   clearResult(p);result.replaceChildren();tracking?.edit(`ital-${kind}-${i+1}`,snapshot(i));
  };
  decisions[i]=unchangedButton(`Phrase ${i+1} : rien à corriger`,value=>{confirmed[i]=value;update();});
  let n=0;
  for(const part of tokens(line.text)){
   if(/^\s+$/u.test(part)){p.append(part);continue;}
   const [lead,label,tail]=splitWord(part);
   if(!label){p.append(part);continue;}
   const j=n++;
   const w=word(label,j,(k,w)=>{
    if(current[i].has(k))current[i].delete(k);else current[i].add(k);
    w.dataset.look=current[i].has(k)?"italic":"roman";
    w.setAttribute("aria-pressed",String(current[i].has(k)));
    update();
   });
   w.dataset.look=current[i].has(j)?'italic':'roman';w.setAttribute('aria-pressed',String(current[i].has(j)));
   nodes[i].push(w);placeWord(p,lead,w,tail);
  }
  showDecision(decisions[i],confirmed[i],current[i].size>0);
  p.append(" ",decisions[i]);host.append(p);
  const r=tracking?.get(`ital-${kind}-${i+1}`);if(r?.result&&!r.dirty)markResult(p,r.result==='pending'?null:r.result==='correct');
 }
 actions.append(control("Vérifier",()=>{
  const rows=lines.map((line,i)=>{
   const unanswered=!current[i].size&&!confirmed[i];
   if(unanswered&&!hintUsed[i]){
    hintUsed[i]=true;markResult(sentences[i],null);tracking?.assess(`ital-${kind}-${i+1}`,snapshot(i),{hint:true,attempt:false});
    return {ok:false,pending:true,message:"Indice. Demande-toi si la phrase parle d’un titre, d’un nom particulier ou d’un mot lui-même. Certaines phrases sont déjà justes. Vérifie encore sans rien choisir pour voir le corrigé."};
   }
   const ok=!unanswered&&line.ital.every(j=>current[i].has(j))&&current[i].size===line.ital.length;
   markResult(sentences[i],unanswered?null:ok,unanswered);
   tracking?.assess(`ital-${kind}-${i+1}`,snapshot(i),{ok,unanswered,attempt:!unanswered});
   return {ok,unanswered,message:`${unanswered?"Corrigé, phrase non évaluée":ok?"Juste":"À revoir"}. ${line.why}`};
  });
  renderFeedback(result,rows.every(r=>r.ok)?"Toutes tes décisions sont justes.":"Compare tes choix avec ces explications.",rows.map(r=>r.message),rows.every(r=>r.ok));
  if(rows.every(r=>r.ok||r.pending||r.unanswered)&&!rows.every(r=>r.ok))result.dataset.result="pending";
 }),control("Recommencer",()=>{
  for(const s of current)s.clear();hintUsed.fill(false);confirmed.fill(false);decisions.forEach(b=>showDecision(b,false,false));current.forEach((_,i)=>tracking?.edit(`ital-${kind}-${i+1}`,snapshot(i)));sentences.forEach(clearResult);delete result.dataset.result;
  for(const w of nodes.flat()){w.dataset.look="roman";w.setAttribute("aria-pressed","false");}
  result.replaceChildren(create("p","","Texte remis à zéro."));
 }));
 host.append(actions,result);
}
exercise(document.querySelector("#pilot-mini"),[
 {text:"J’ai lu La route du lac hier.",ital:[2,3,4,5],why:"Mets La route du lac en italique : c’est le titre du livre."},
 {text:"Le voilier se nomme Écume.",ital:[4],why:"Mets Écume en italique : c’est le nom du voilier."},
 {text:"Elle chante un sol.",ital:[3],why:"Mets sol en italique : c’est une note de musique."},
 {text:"Le camion est un Ford.",ital:[],why:"Garde Ford en caractères droits : c’est une marque."},
 {text:"Le film Les matins clairs commence.",ital:[2,3,4],why:"Mets Les matins clairs en italique : c’est le titre du film."},
 {text:"La boîte pèse 2 kg.",ital:[],why:"Garde kg en caractères droits : c’est le symbole d’une unité de mesure."}
]);
exercise(document.querySelector("#pilot-advanced"),[
 {text:"Dans le roman Les cartes du jardin, le chapitre « Le départ » ouvre le récit.",ital:[3,4,5,6],why:"Mets Les cartes du jardin en italique. Le titre du chapitre, « Le départ », reste en romain entre guillemets."},
 {text:"Le récit parle du voilier Écume bleue et d’un camion Ford.",ital:[5,6],why:"Mets Écume bleue en italique : c’est le nom du voilier. Garde Ford en caractères droits : c’est une marque."},
 {text:"Le mot papier revient souvent dans cette notice.",ital:[2],why:"Mets papier en italique : la phrase parle du mot, pas de la matière."}
]);
const steps=[
 {text:"Je lis La maison des marées ce soir.",start:[],fix:{2:"ital",3:"ital",4:"ital",5:"ital"},why:"Mets La maison des marées en italique : c’est le titre du livre."},
 {text:"Le bateau est un modèle Évasion.",start:[5],fix:{5:"roman"},why:"Remets Évasion en caractères droits. Ce nom désigne un modèle qui peut être utilisé pour plusieurs bateaux. Ce n’est pas le nom donné à un bateau précis."},
 {text:"J’apporte du papier à l’atelier.",start:[],fix:{},why:"Ne change rien : papier désigne la matière."},
 {text:"Le mot encre apparaît ici.",start:[],fix:{2:"ital"},why:"Mets encre en italique : on parle du mot lui-même."}
];
const actionLabels={ital:"Mettre en italique",roman:"Remettre en romain",erase:"Effacer"};
const marks={"ital": {"texte": "<svg class=\"source-underline source-single\" viewBox=\"162 420.8 16 2\" preserveAspectRatio=\"none\" aria-hidden=\"true\" focusable=\"false\"><path d=\"M162.54876724 421.6150085 L177.39131208 421.6150085\" fill=\"none\" stroke=\"rgb(89.8%,13.3%,21.6%)\" stroke-width=\"0.85\" pathLength=\"1\"/></svg>", "marge": "<img aria-hidden=\"true\" alt=\"\" src=\"data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAALEAAABkCAMAAAD+BCFrAAADAFBMVEX////lIjcAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAmWtp+AAAACXBIWXMAAD2EAAA9hAHVrK90AAACXklEQVR4nO3X65LDIAgFYM77v/TO9JLECAoINs56/jUifM2mtku0s7Ozs7Oz4w++oQWMrdA61DJLYS9ZCnvkIdqx8vCMjcVsdNQwzEFHT0EyOqc7stAT7wWFtwzpmDshnRs8ZpL3lYhRE7kx8/K8kJoOmfm9MXzIJD9Z8oaQ0WrjIwu7Qg8gsk7vdpR/hrml33S7WCeJ9cKDou17pK+xkeViZiFJTJYnsFXKfxYNVsMuNdn2BCWKSSnxPPLa4iORN896GqSKSfEF4DsH9eXmXV2P+bydI0ZnPWf2Neaj1rcqbzH3g/U0koqVj3nxokhV+smIuP9DL0QsLnjFyi80r7j1XuxiyhczC8Co2PlxqPbKd7B6Y+QWU6SY3cTW4Mli4p4BPFrc3QabWKjXdPk3Ytrid/Y9/gTcd0jMcxx/Vsjfenii+MbFiHjGeVx78Wzx3YkcsfW3m7invqsYEmOWuFEFu1jpcYmZNhgRt1hdskbMNcGwmBYSo1ncI6vFFCaGmfRjMXRiPEYM7Wmgf9A1V6i6pDlypGY2skuMuqVQYrLoyiRfazrcYiW4WSj+xV8Xrz8iPmW4RO7DVFjAUoOO+Fwprrwi3VPwL83gBpm7/C0+l4orOO51Y0A9TyR0yPyTJRUfS/yboHqPKLaCZXK7WiZVuS0zr2xg966IwDv5/qeeFIyM/YEZgyOrj1RyEDCvPgfSgqhRk8yIHIN0NMInFB2j1UjqnYPGxHsR+vl4J0zanDJ4zp9J0DamWf+Tn8htjhUAMFX/UK0LTc5S2DNLYYssROXzfOHOzs7Ozn/LH5EaDA4TUxY+AAAAAElFTkSuQmCC\">", "label": "Mettre en italique"}, "roman": {"texte": "<svg class=\"source-underline source-single\" viewBox=\"81.4 420.8 16 2\" preserveAspectRatio=\"none\" aria-hidden=\"true\" focusable=\"false\"><path d=\"M81.92875684 421.6150085 L96.77130168 421.6150085\" fill=\"none\" stroke=\"rgb(89.8%,13.3%,21.6%)\" stroke-width=\"0.85\" pathLength=\"1\"/></svg>", "marge": "<img aria-hidden=\"true\" alt=\"\" src=\"data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAALEAAABkCAMAAAD+BCFrAAADAFBMVEX////lIjcAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAmWtp+AAAACXBIWXMAAD2EAAA9hAHVrK90AAACMElEQVR4nO2X4ZLCMAiE2fd/6ZsbPa0NEEIgaT32l0OA/YpJtESlUqlUKpW+W+iIbkN61p1Yj7oV7Fs3w31oI21qqVsxdlgFHWuDbOic9kiDTpwG0icR0zLVIP18BLus4Y1zWoYbZLeYd95yPe+c6x7eCedtvF7znbwu/93ANEiwn3eQQkvlFqyNIZR6OLhEzonpcbhA29aHKJis7qVgQ+ahBOAjrzZCMEla4RBym/MMMO3PwOfefyEwSfqzyjSWFJG4Be5VPjXwX15fFRIeoXbl04uzbpDw/NyG3MjcsjCIJtYmtZVgmnWYHA9kBGaqmUK0sZkh84v892aJKRuFrEz6Mr9kBhaIqVfo2apqpQmOjUYSY+BZ0ompQ0wuYhPwOTebGANxlRjRxDQwyyKmmjFqV/yK6uS9xAxEjH/Z7UZXJCY+GVcnxmZiGnmSpcSQ1odmb6FZQww/MYKIYX9HGSEW3+polhhsGxZY25xS8vny7Q4HPeJzX8erqXpQn2uvz/HEUHf5EPEBkwdeQUz9XaYyW7vBTtwBlq8ANV0Ajjh56AFz50eXiOsXzsB673D/GdlgLoQMI8plkGEGid+ZHg1RXAEZYwwJF8CYHABbmeEy34gMr/UmZkzYyj+/ecKkJ9ZCI8AOC5kR5IU10Ii0QTo04h0yoZHU+7NvVGekdBXb41LtjCZOHwT1cZvZDTFVHU/N+2Moex+1TbRY96J9606sH7oRqqDrE5ZKpVLp/+kHrQEMdBk4MTkAAAAASUVORK5CYII=\">", "label": "Remettre en romain"}};
const proof=document.querySelector("#pilot-proof"),paper=create("div","pilot-paper"),heading=create("div","pilot-line pilot-head");
heading.append(create("span","","Texte"),create("span","","Marge"));paper.append(heading);
steps.forEach((q,n)=>tracking?.register(`ital-steps-${n+1}`,'Épreuve sans indices',q.text,JSON.stringify(q.fix),q.why,q));
const state=steps.map((_,i)=>{const r=tracking?.get(`ital-steps-${i+1}`).state;return {words:new Map(r?.words||[]),margin:new Set(r?.margin||[]),confirmed:Boolean(r?.confirmed)};});
const proofSnapshot=i=>({words:[...state[i].words],margin:[...state[i].margin],hintUsed:proofHintUsed[i],...(state[i].confirmed&&{confirmed:true})});
const proofWords=[],margins=[],proofDecisions=[];
let mode="";const proofResult=feedback(),alert=create("p","pilot-help");alert.setAttribute("role","status");alert.textContent="Choisis un signe pour commencer.";
const bank=create("div","pilot-actions");bank.setAttribute("role","group");bank.setAttribute("aria-label","Signes de correction DIV");
const paint=Object.keys(actionLabels).map(key=>{
 const b=control(actionLabels[key],()=>{
  mode=key;
  for(const [k,btn]of paint)btn.setAttribute("aria-pressed",String(k===key));
  alert.textContent=key==="erase"?"Touche une annotation à retirer.":`${actionLabels[key]}.`;
 });
 b.setAttribute("aria-pressed","false");
 if(key!=="erase")b.insertAdjacentHTML("afterbegin",marks[key].marge);
 bank.append(b);return [key,b];
});
function writeWord(i,j,w){
 const key=state[i].words.get(j), slot=w.querySelector(".pilot-ink");
 if(key){w.dataset.ink=key;slot.innerHTML=marks[key].texte;}
 else{delete w.dataset.ink;slot.replaceChildren();}
 w.setAttribute("aria-pressed",String(!!key));
 if(key)w.setAttribute("aria-description",actionLabels[key]);else w.removeAttribute("aria-description");
}
function writeMargin(i){
 const el=margins[i];el.replaceChildren();
 for(const value of state[i].margin)el.insertAdjacentHTML("beforeend",marks[value].marge);
 el.setAttribute("aria-label",`Marge, ligne ${i+1}${state[i].margin.size?": "+[...state[i].margin].map(k=>actionLabels[k]).join(", "):""}`);
}
function showProofDecision(i){
 const s=state[i],hasSigns=Boolean(s.words.size||s.margin.size);
 if(hasSigns)s.confirmed=false;
 showDecision(proofDecisions[i],s.confirmed,hasSigns);
}
for(const [i,line]of steps.entries()){
 const div=create("div","pilot-line"),p=create("p","pilot-line-body");
 const update=()=>{
  showProofDecision(i);clearResult(div);proofResult.replaceChildren();tracking?.edit(`ital-steps-${i+1}`,proofSnapshot(i));
 };
 proofDecisions[i]=unchangedButton(`Ligne ${i+1} : rien à corriger`,value=>{state[i].confirmed=value;update();});
 proofWords[i]=[];let tick=0;
 for(const part of tokens(line.text)){
  if(/^\s+$/u.test(part)){p.append(part);continue;}
  const [lead,label,tail]=splitWord(part);
  if(!label){p.append(part);continue;}
  const j=tick++;
  const w=word(label,j,(k,w)=>{
   if(!mode){alert.textContent="Choisis d’abord un signe dans la banque.";return;}
   if(mode==="erase"||state[i].words.get(k)===mode)state[i].words.delete(k);
   else state[i].words.set(k,mode);
   writeWord(i,k,w);update();
  });
  if(line.start.includes(j))w.dataset.look="italic";
  const ink=create("span","pilot-ink");ink.setAttribute("aria-hidden","true");w.append(ink);
  proofWords[i].push(w);placeWord(p,lead,w,tail);
 }
 const m=control("",()=>{
  if(!mode){alert.textContent="Choisis d’abord un signe dans la banque.";return;}
  if(mode==="erase")state[i].margin.clear();
  else if(state[i].margin.has(mode))state[i].margin.delete(mode);
  else state[i].margin.add(mode);
  writeMargin(i);update();
 });
 p.append(" ",proofDecisions[i]);showProofDecision(i);
 m.className="pilot-margin";margins[i]=m;writeMargin(i);div.append(p,m);paper.append(div);proofWords[i].forEach((w,j)=>writeWord(i,j,w));
 const restored=tracking?.get(`ital-steps-${i+1}`);if(restored?.result&&!restored.dirty)markResult(div,restored.result==='pending'?null:restored.result==='correct');
}
const proofHintUsed=steps.map((_,i)=>tracking?.get(`ital-steps-${i+1}`).state?.hintUsed||false);
const proofActions=create("div","pilot-actions");
proofActions.append(control("Vérifier mes annotations",()=>{
 const rows=steps.map((q,i)=>{
  const s=state[i],unanswered=!s.words.size&&!s.margin.size&&!s.confirmed;
  if(unanswered&&!proofHintUsed[i]){
   proofHintUsed[i]=true;markResult(paper.children[i],null);tracking?.assess(`ital-steps-${i+1}`,proofSnapshot(i),{hint:true,attempt:false});
   return {ok:false,pending:true,txt:"Indice. Vérifie quels mots doivent être en italique ou en caractères droits. Il faut aussi recopier le signe dans la marge. Certaines lignes sont déjà justes. Vérifie encore sans rien ajouter pour voir le corrigé."};
  }
  const keys=Object.entries(q.fix),expectedMargin=new Set(Object.values(q.fix));
  const words=keys.length===s.words.size&&keys.every(([j,k])=>s.words.get(Number(j))===k);
  const margin=expectedMargin.size===s.margin.size&&[...expectedMargin].every(k=>s.margin.has(k));
  const ok=!unanswered&&words&&margin;
  markResult(paper.children[i],unanswered?null:ok,unanswered);
  tracking?.assess(`ital-steps-${i+1}`,proofSnapshot(i),{ok,unanswered,attempt:!unanswered,detail:words&&!margin?"Report en marge à revoir.":words?"Texte et marge justes.":"Signes dans le texte à revoir."});
  return {ok,unanswered,txt:`${unanswered?"Corrigé, ligne non évaluée":ok?"Juste":"À revoir"}. ${q.why}${words&&!margin?" Vérifie le signe en marge.":""}`};
 });
 renderFeedback(proofResult,rows.every(r=>r.ok)?"Toutes les annotations sont justes.":"Voici le corrigé, une ligne à la fois.",rows.map(r=>r.txt),rows.every(r=>r.ok));
 if(rows.every(r=>r.ok||r.pending||r.unanswered)&&!rows.every(r=>r.ok))proofResult.dataset.result="pending";
}),control("Recommencer",()=>{
 for(const [i,s]of state.entries()){
  s.words.clear();s.margin.clear();s.confirmed=false;showProofDecision(i);
  proofWords[i].forEach((w,j)=>writeWord(i,j,w));writeMargin(i);
 }
 mode="";for(const [,btn]of paint)btn.setAttribute("aria-pressed","false");
 alert.textContent="Choisis un signe pour commencer.";
 [...paper.children].forEach(clearResult);proofHintUsed.fill(false);state.forEach((_,i)=>tracking?.edit(`ital-steps-${i+1}`,proofSnapshot(i)));
 renderFeedback(proofResult,"Épreuve remise à zéro.");
}));
proof.append(bank,alert,paper,proofActions,proofResult);
})();

