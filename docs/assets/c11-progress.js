(() => {
  'use strict';
  const assetBase=new URL('.',document.currentScript.src);
  const config=JSON.parse(document.getElementById('c11-progress-config').textContent);
  const key=`c11:${config.slug}:progress:v1`, definitions=new Map();
  const metadata=new Map(Object.entries(config.questions).map(([code,q])=>[q.id,{...q,code}]));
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
    const checked=records.filter(r=>r&&['correct','wrong'].includes(resultFor(r))).length;
    message.textContent=available?`Progression enregistrée dans ce navigateur : ${checked} questions évaluées sur ${definitions.size}. Tu peux fermer la page et revenir ici. Sur un appareil partagé, efface ta progression après avoir remis ton rapport.`:'La sauvegarde dans ce navigateur est indisponible. Garde cette page ouverte et exporte ton rapport avant de la fermer.';
  }
  function register(id,group,prompt,solution,why,definition){
    const signature=config.slug==='abreviations'?JSON.stringify([definition,solution,why]):metadata.get(id).revision;
    definitions.set(id,{group,prompt,solution,why,topics:metadata.get(id).notions,code:metadata.get(id).code,cue:metadata.get(id).repere});
    if(saved.questions[id]?.signature!==signature||window.C11Annotation?.implicitBlankCredit(config.slug,id,saved.questions[id])) saved.questions[id]={signature,state:null,attempts:0,hint:false,revealed:false};
    refresh();return saved.questions[id];
  }
  function edit(id,state){
    const r=saved.questions[id];if(JSON.stringify(r.state)===JSON.stringify(state))return;
    r.state=structuredClone(state);r.dirty=true;
    r.result=state!==null?'unverified':undefined;
    persist();
  }
  function assess(id,state,{ok,hint=false,attempt=true,detail='',aid=false,revealed=true,unanswered=false}){
    const r=saved.questions[id],signature=JSON.stringify(state);
    const priorHelp=r.hint||r.revealed;
    const newAttempt=attempt && signature!==r.lastAttempt;
    if(newAttempt){r.attempts++;r.lastAttempt=signature;}
    if(ok && (newAttempt||!r.success))r.success={attempt:r.attempts,help:priorHelp};
    r.state=structuredClone(state);r.hint=r.hint||hint||aid;
    r.revealed=r.revealed||(!hint&&revealed);r.result=hint||unanswered?'pending':ok?'correct':'wrong';
    r.detail=detail;r.dirty=false;persist();
  }
  const topics=config.notions;
  function reportRows(){
    const order=id=>id.startsWith('rp-base-')?0:id.startsWith('middle-')?1:id.startsWith('proof-')?2:id.startsWith('rp-advanced-')?3:4;
    return [...definitions].sort(([a],[b])=>order(a)-order(b)).map(([id,d])=>({id,...d,record:saved.questions[id]}));
  }
  const resultFor=r=>r.attempts>0&&['correct','wrong'].includes(r.result)?r.result:'non_evaluee';
  function stats(rows){
    const total={questions:rows.length,justes:0,a_revoir:0,non_evaluees:0,sans_aide:0,indices:0,corriges:0,essais:0};
    for(const {record:r} of rows){
      if(resultFor(r)==='correct')total.justes++;
      else if(resultFor(r)==='wrong')total.a_revoir++;
      else total.non_evaluees++;
      if(resultFor(r)==='correct'&&r.success?.help===false)total.sans_aide++;
      if(r.hint)total.indices++;
      if(r.revealed)total.corriges++;
      total.essais+=r.attempts;
    }
    return total;
  }
  function evaluation(rows){
    const strong=[],review=[],help=[],unknown=[];
    for(const [id,label] of Object.entries(topics)){
      const related=rows.filter(q=>q.topics.includes(id));
      const counts=stats(related),checked=counts.justes+counts.a_revoir;
      const conceptualErrors=related.filter(q=>resultFor(q.record)==='wrong'&&q.record.detail!=='Report en marge à revoir.').length;
      if(conceptualErrors)review.push(`${label} (${conceptualErrors} à revoir)`);
      else if(checked>=2&&counts.sans_aide===checked)strong.push(`${label} (${checked} réussies sans aide)`);
      else if(counts.justes>counts.sans_aide)help.push(`${label} (${counts.justes-counts.sans_aide} réussite${counts.justes-counts.sans_aide>1?'s':''} après aide)`);
      else unknown.push(label);
    }
    const margin=rows.filter(q=>resultFor(q.record)==='wrong'&&q.record.detail==='Report en marge à revoir.').length;
    if(margin)review.push(`Report des signes en marge (${margin} à revoir)`);
    return {strong,review,help,unknown};
  }
  function rowResult(r){
    if(r.dirty)return 'MOD';
    const result=resultFor(r);
    return result==='correct'?(r.success?.help===false?'J':'JA'):result==='wrong'?(r.detail==='Report en marge à revoir.'?'ARM':'AR'):'NE';
  }
  function buildReport(studentName){
    if(!saved.dossierId){saved.dossierId=crypto.randomUUID();persist();}
    const rows=reportRows(),total=stats(rows),bilan=evaluation(rows);
    const text=(text,style='body')=>({text,style});
    const content=[text(config.section+', bilan sommatif','title'),text(`Nom : ${studentName}`,'name'),text(`Date : ${new Date().toLocaleString('fr-CA')} · ${total.justes+total.a_revoir} questions évaluées sur ${total.questions}`)];
    content.push(text(`${config.slug==='abreviations'?'Rapport v3':`Rapport v4 · Section : ${config.slug} · Catalogue : ${config.revision}`} · Dossier : ${saved.dossierId}`,'note'));
    const groups=[...new Set(rows.map(q=>q.group))];
    const lines=groups.map(group=>{const c=stats(rows.filter(q=>q.group===group));return [group,c.justes,c.a_revoir,c.non_evaluees,c.indices,c.essais];});
    lines.push(['TOTAL',total.justes,total.a_revoir,total.non_evaluees,total.indices,total.essais]);
    const summaryRows=[['Activité','Bonnes','Mauvaises','Non évaluées','Indices','Essais'],...lines];
    content.push({table:{headerRows:1,widths:['*',42,48,52,35,34],body:summaryRows.map((r,i)=>r.map(v=>({text:String(v),bold:i===0||i===summaryRows.length-1,fillColor:i===0?'#e4edf6':i===summaryRows.length-1?'#edf2f7':null})))},fontSize:9,layout:'lightHorizontalLines',margin:[0,8,0,8]});
    content.push(text(`Parmi les ${total.justes} bonnes réponses : ${total.sans_aide} sans aide et ${total.justes-total.sans_aide} après aide. Corrigé affiché pour ${total.corriges} questions.`));
    content.push(text('Bonnes et mauvaises : dernier résultat vérifié. Non évaluées : non faites, indice ou corrigé seul, ou réponse modifiée. Indices : nombre de questions avec un indice. Essais : réponses différentes vérifiées; les vérifications vides et les clics répétés ne sont pas comptés.','note'));
    content.push(text('Petit bilan des notions','heading'));
    for(const [label,items,empty] of [
      ['Bien réussies sans aide',bilan.strong,'Pas encore assez de réussites sans aide pour dégager un point solide.'],
      ['À retravailler',bilan.review,'Aucune erreur non résolue dans les réponses évaluées.'],
      ['À consolider',bilan.help,total.justes>total.sans_aide?'Des réussites après aide sont aussi présentes dans les notions à retravailler.':'Aucune réussite après aide relevée.']])content.push({text:[{text:label+' : ',bold:true},items.length?items.slice(0,3).join('; ')+(items.length>3?`; et ${items.length-3} autres.`:'.'):empty],margin:[0,0,0,6]});
    if(bilan.unknown.length)content.push(text('À vérifier davantage : '+bilan.unknown.slice(0,3).join('; ')+(bilan.unknown.length>3?`; et ${bilan.unknown.length-3} autres`:'')+'.'));
    const priority=rows.filter(q=>resultFor(q.record)==='wrong');
    if(priority.length)content.push(text(`Questions à revoir : ${priority.slice(0,10).map(q=>q.code).join(', ')}${priority.length>10?` et ${priority.length-10} autres (voir page 2)`:''}.`));
    content.push(text('Bilan indicatif fondé sur les réponses enregistrées. « Bien réussies » exige au moins deux questions évaluées, toutes réussies sans aide. Les notions non exercées restent à vérifier. Une erreur dans une phrase à plusieurs notions ne précise pas quelle règle pose problème.','note'));
    if(config.slug!=='abreviations')content.push(text('Lecture pour analyse de groupe : ce PDF contient toutes les données du bilan. Comparer les mêmes codes de question et repères. Calculer les taux de réussite sur J + JA + AR + ARM; exclure NE et MOD, en signalant leur nombre. Distinguer J de JA et les erreurs de marge des autres erreurs. Les essais mesurent des réponses différentes vérifiées. Garder le PDF le plus récent par dossier pour éviter les doublons. Un dossier représente une progression dans un navigateur, pas une identité vérifiée.','note'));
    if(rows.length>80)content.push(text(Object.entries(topics).map(([id,label])=>`${id} : ${label.slice(0,28)}`).join(' · '),'note'));
    content.push({...text('Résultats par question','heading'),pageBreak:'before'});
    content.push(text('E : choix de réponses · A : associations · EP : épreuve · P : pour aller plus loin · S1Q1 : série 1, question 1.','note'));
    if(rows.length<=80)content.push(text(Object.entries(topics).map(([id,label])=>`${id} : ${label.slice(0,28)}`).join(' · '),'note'));
    content.push(text('J : juste sans aide · JA : juste après aide · AR : à revoir · ARM : marge seule à revoir · NE : non évaluée · MOD : réponse modifiée, non vérifiée. I : indice; C : corrigé affiché; 1 = oui, 0 = non. ^(…) : lettres en exposant dans le repère.','note'));
    const half=Math.ceil(rows.length/2);
    const columns=[rows.slice(0,half),rows.slice(half)].map(part=>({table:{headerRows:1,widths:config.slug==='abreviations'?[34,64,27,23,24,9,9]:[34,56,40,21,22,9,9],body:[['Question','Repère','Notion','État','Essais','I','C'].map(text=>({text,bold:true,fillColor:'#e4edf6'})),...part.map(q=>[q.code,q.cue,q.topics.join('/'),{text:rowResult(q.record),color:resultFor(q.record)==='correct'?'#246136':resultFor(q.record)==='wrong'?'#a72525':'#555555'},q.record.attempts,q.record.hint?1:0,q.record.revealed?1:0].map(v=>typeof v==='object'?v:{text:String(v)}))]},fontSize:config.slug==='abreviations'?8:7.5,layout:{hLineWidth:()=>0.5,vLineWidth:()=>0,hLineColor:()=>'#b9c1ca',paddingLeft:()=>3,paddingRight:()=>3,paddingTop:()=>config.slug==='abreviations'?3:.5,paddingBottom:()=>config.slug==='abreviations'?3:.5}}));
    content.push({columns,columnGap:12,margin:[0,5,0,0]});
    if(config.slug==='abreviations')content.push(text('Lecture pour analyse de groupe : ce PDF contient toutes les données du bilan. Comparer les mêmes codes de question et repères. Calculer les taux de réussite sur J + JA + AR + ARM; exclure NE et MOD, en signalant leur nombre. Distinguer J de JA et les erreurs de marge des autres erreurs. Les essais mesurent des réponses différentes vérifiées. Garder le PDF le plus récent par dossier pour éviter les doublons. Un dossier représente une progression dans un navigateur, pas une identité vérifiée.','note'));
    return {pageSize:'A4',pageMargins:[36,32,36,32],defaultStyle:{font:'Roboto',fontSize:10,lineHeight:1.15},
      styles:{title:{fontSize:19,bold:true,color:'#164d80',margin:[0,0,0,10]},name:{fontSize:11,bold:true,margin:[0,0,0,5]},heading:{fontSize:13,bold:true,color:'#164d80',margin:[0,10,0,7]},body:{margin:[0,0,0,7]},note:{fontSize:8.5,color:'#4b5563',margin:[0,0,0,7]}},
      info:{title:'Bilan sommatif - '+config.section,author:'C11 Typographie'},content,footer:(current,total)=>({text:`C11 Typographie · ${config.section} · ${current} / ${total}`,alignment:'center',fontSize:8,color:'#555555',margin:[0,8,0,0]})};
  }
  let pdfReady;
  function loadPdf(){
    if(!pdfReady)pdfReady=(async()=>{
      for(const file of ['vendor/pdfmake-0.3.16.min.js','vendor/pdfmake-roboto.js'])await new Promise((resolve,reject)=>{
        const existing=document.querySelector(`script[data-pdf-file="${file}"]`);
        if(existing?.dataset.ready){resolve();return;}
        const script=node('script');script.src=new URL(file,assetBase).href;script.dataset.pdfFile=file;
        script.onload=()=>{script.dataset.ready='yes';resolve();};
        script.onerror=()=>{script.remove();reject(new Error('PDF indisponible'));};document.head.append(script);
      });
    })().catch(error=>{pdfReady=null;throw error;});
    return pdfReady;
  }
  const actions=node('div');actions.className='rp-btns';
  function button(text,fn){const b=node('button',text);b.type='button';b.className='rp-btn';b.addEventListener('click',fn);return b;}
  const dialog=node('dialog');dialog.className='c11-export';
  const form=node('form');form.method='dialog';
  const title=node('h2','Télécharger mon rapport, '+config.section);title.id='c11-export-title';dialog.setAttribute('aria-labelledby',title.id);
  const label=node('label','Ton nom (seulement sur le PDF)');label.htmlFor='c11-export-name';
  const name=node('input');name.id='c11-export-name';name.type='text';name.maxLength=100;name.required=true;name.autocomplete='off';
  const help=node('p','Inscris ton nom, puis touche « Télécharger mon rapport PDF ». Le fichier sera enregistré dans tes téléchargements. Tu pourras ensuite le remettre à ton enseignant. Ton nom ne sera pas sauvegardé dans le site.');
  const submit=node('button','Télécharger mon rapport PDF');submit.type='submit';submit.className='rp-btn';
  const exportStatus=node('p');exportStatus.setAttribute('role','status');
  let exportToken=0;
  form.addEventListener('submit',async event=>{
    event.preventDefault();if(!name.value.trim()){name.setCustomValidity('Inscris ton nom.');name.reportValidity();return;}
    const token=++exportToken;
    submit.disabled=true;exportStatus.textContent='Préparation du PDF…';
    let studentName=name.value.trim();
    try{
      await loadPdf();
      if(token!==exportToken)return;
      const blob=await window.pdfMake.createPdf(buildReport(studentName)).getBlob();
      if(token!==exportToken)return;
      const url=URL.createObjectURL(blob),a=node('a');a.href=url;a.download='Bilan-'+config.section.normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[^A-Za-z0-9]+/g,'-')+'-'+(studentName.normalize('NFC').replace(/[^\p{L}\p{M}\p{N}]+/gu,'-').replace(/^-+|-+$/g,'').slice(0,80)||'Eleve')+'.pdf';a.click();
      setTimeout(()=>URL.revokeObjectURL(url),1000);
      name.value='';dialog.close();
      message.textContent='Ton PDF a été téléchargé avec ton nom dans le nom du fichier. Retrouve-le dans tes téléchargements, puis remets-le à ton enseignant.';
    }catch{
      if(token===exportToken)exportStatus.textContent='Le PDF n’a pas pu être préparé. Vérifie que les fichiers du site sont accessibles, puis réessaie. Ta progression est conservée.';
    }finally{studentName='';if(token===exportToken)submit.disabled=false;}
  });
  name.addEventListener('input',()=>name.setCustomValidity(''));
  form.append(title,label,name,help,submit,button('Annuler',()=>dialog.close()),exportStatus);dialog.append(form);document.body.append(dialog);
  dialog.addEventListener('close',()=>{exportToken++;name.value='';name.setCustomValidity('');exportStatus.textContent='';submit.disabled=false;});
  actions.append(button('Télécharger mon rapport PDF',()=>dialog.showModal()),button('Effacer toute ma progression',()=>{
    if(!confirm('Effacer toutes tes réponses et ton bilan dans cette section sur ce navigateur? Exporte ton rapport avant de continuer.'))return;
    try{localStorage.removeItem(key);}catch{message.textContent='Impossible d’effacer la sauvegarde. Vérifie les réglages du navigateur.';return;}
    location.reload();
  }));
  panel.append(node('h2','Ma progression et mon rapport'),message,actions);
  document.querySelector(config.mount||'#pratique').prepend(panel);
  for(const [id,meta]of metadata){definitions.set(id,{...meta,cue:meta.repere,topics:meta.notions,prompt:meta.repere});if(!saved.questions[id])saved.questions[id]={state:null,attempts:0,hint:false,revealed:false};}
  refresh();
  window.C11Progress={register,edit,assess,get:id=>saved.questions[id],answer(id,text){saved.questions[id].answer=text;persist();},position(id,value){if(value===undefined)return saved.positions[id]||0;saved.positions[id]=value;persist();}};
})();
