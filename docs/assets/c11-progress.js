(() => {
  'use strict';
  const key='c11:abreviations:progress:v1', definitions=new Map();
  let saved={questions:{},positions:{}}, available=true;
  try {
    const raw=JSON.parse(localStorage.getItem(key)||'null');
    if(raw?.version===1 && raw.questions && raw.positions) saved=raw;
  } catch { available=false; }
  const node=(tag,text)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;return n;};
  const panel=node('section');panel.className='c11-progress';panel.setAttribute('aria-label','Ma progression');
  const message=node('p');message.setAttribute('role','status');
  function persist(){
    saved.version=1;
    try {localStorage.setItem(key,JSON.stringify(saved));available=true;} catch {available=false;}
    refresh();
  }
  function refresh(){
    const records=[...definitions.keys()].map(id=>saved.questions[id]);
    const checked=records.filter(r=>r?.result==='correct'||r?.result==='wrong').length;
    message.textContent=available?`Progression enregistrée dans ce navigateur : ${checked} questions évaluées sur ${definitions.size}. Tu peux fermer la page et revenir ici. Sur un appareil partagé, efface ta progression après avoir remis ton rapport.`:'La sauvegarde dans ce navigateur est indisponible. Garde cette page ouverte et exporte ton rapport avant de la fermer.';
  }
  function register(id,group,prompt,solution,why,definition){
    const signature=JSON.stringify([definition,solution,why]);
    definitions.set(id,{group,prompt,solution,why});
    if(saved.questions[id]?.signature!==signature) saved.questions[id]={signature,state:null,attempts:0,hint:false,revealed:false};
    refresh();return saved.questions[id];
  }
  function edit(id,state){
    const r=saved.questions[id];if(JSON.stringify(r.state)===JSON.stringify(state))return;
    r.state=structuredClone(state);r.dirty=true;
    r.result=state!==null?'unverified':undefined;
    persist();
  }
  function assess(id,state,{ok,hint=false,attempt=true,detail=''}){
    const r=saved.questions[id],signature=JSON.stringify(state);
    const priorHelp=r.hint||r.revealed;
    const newAttempt=attempt && signature!==r.lastAttempt;
    if(newAttempt){r.attempts++;r.lastAttempt=signature;}
    if(ok && (newAttempt||!r.success))r.success={attempt:r.attempts,help:priorHelp};
    r.state=structuredClone(state);r.hint=r.hint||hint;
    r.revealed=r.revealed||!hint;r.result=hint?'pending':ok?'correct':'wrong';
    r.detail=detail;r.dirty=false;persist();
  }
  function describe(r){
    if(!r?.state && !r?.result)return 'Non faite';
    if(r.result==='pending')return 'À essayer, indice affiché';
    if(r.result==='unverified')return 'Réponse modifiée, à vérifier';
    if(r.result==='correct')return r.success?.help?'Réussie après une aide ou un corrigé':r.success?.attempt===1?'Réussie au premier essai':'Réussie après plusieurs essais';
    if(r.result==='wrong')return 'À revoir';
    return 'Commencée, à vérifier';
  }
  const actions=node('div');actions.className='rp-btns';
  function button(text,fn){const b=node('button',text);b.type='button';b.className='rp-btn';b.addEventListener('click',fn);return b;}
  const dialog=node('dialog');dialog.className='c11-export';
  const form=node('form');form.method='dialog';
  const title=node('h2','Exporter mon rapport, Abréviations');title.id='c11-export-title';dialog.setAttribute('aria-labelledby',title.id);
  const label=node('label','Ton nom (seulement sur le rapport)');label.htmlFor='c11-export-name';
  const name=node('input');name.id='c11-export-name';name.type='text';name.maxLength=100;name.required=true;name.autocomplete='off';
  const help=node('p','Choisis « Enregistrer au format PDF » dans la fenêtre d’impression. Ton nom ne sera pas enregistré dans ta progression. Les questions non terminées figurent aussi dans le rapport.');
  const submit=node('button','Préparer le PDF');submit.type='submit';submit.className='rp-btn';
  const report=node('article');report.id='c11-print-report';report.hidden=true;document.body.append(report);
  let previousTitle;
  function clearReport(){report.replaceChildren();report.hidden=true;document.body.classList.remove('c11-printing');if(previousTitle!==undefined){document.title=previousTitle;previousTitle=undefined;}}
  addEventListener('afterprint',clearReport);
  form.addEventListener('submit',event=>{
    event.preventDefault();if(!name.value.trim()){name.setCustomValidity('Inscris ton nom.');name.reportValidity();return;}
    clearReport();report.append(node('h1','Rapport de progression, Abréviations'),node('p',`Nom : ${name.value.trim()}`),node('p',`Exporté le ${new Date().toLocaleString('fr-CA')}`));
    const records=[...definitions.keys()].map(id=>saved.questions[id]);
    report.append(node('p',`${records.filter(r=>r.result==='correct').length} réponses actuellement justes sur ${definitions.size} questions. ${records.filter(r=>r.result==='wrong').length} à revoir.`),node('p','Ce bilan décrit les vérifications faites sur cet appareil. Un corrigé affiché indique une aide disponible, sans prouver qu’il a été lu. Les essais comptent les réponses différentes vérifiées; une vérification vide donnant un indice ou un corrigé ne compte pas comme une tentative.'));
    let group,section;
    for(const [id,d] of definitions){
      if(d.group!==group){group=d.group;section=node('section');section.append(node('h2',group));report.append(section);}
      const r=saved.questions[id],card=node('div');card.className='c11-report-question';
      card.append(node('h3',d.prompt),node('p',`${describe(r)}. Essais : ${r.attempts}. Indice affiché : ${r.hint?'oui':'non'}. Corrigé affiché : ${r.revealed?'oui':'non'}.`));
      card.append(node('p',`Dernière réponse : ${r.answer||'Aucune réponse enregistrée.'}`));
      if(r.detail)card.append(node('p',r.detail));
      if(r.revealed){card.append(node('p',`Réponse attendue : ${d.solution}`));if(d.why)card.append(node('p',`Explication : ${d.why}`));}
      section.append(card);
    }
    name.value='';dialog.close();report.hidden=false;document.body.classList.add('c11-printing');
    previousTitle=document.title;document.title='Rapport - Abréviations';
    requestAnimationFrame(()=>{try{window.print();}catch{clearReport();}});
  });
  name.addEventListener('input',()=>name.setCustomValidity(''));
  form.append(title,label,name,help,submit,button('Annuler',()=>dialog.close()));dialog.append(form);document.body.append(dialog);
  dialog.addEventListener('close',()=>{name.value='';name.setCustomValidity('');});
  actions.append(button('Exporter mon rapport PDF',()=>dialog.showModal()),button('Effacer toute ma progression',()=>{
    if(!confirm('Effacer toutes tes réponses et ton bilan dans Abréviations sur ce navigateur? Exporte ton rapport avant de continuer.'))return;
    try{localStorage.removeItem(key);}catch{message.textContent='Impossible d’effacer la sauvegarde. Vérifie les réglages du navigateur.';return;}
    location.reload();
  }));
  panel.append(node('h2','Ma progression et mon rapport'),message,actions);
  document.querySelector('#pratique').prepend(panel);
  window.C11Progress={register,edit,assess,get:id=>saved.questions[id],answer(id,text){saved.questions[id].answer=text;persist();},position(id,value){if(value===undefined)return saved.positions[id]||0;saved.positions[id]=value;persist();}};
})();
