(() => {
  'use strict';
  const sections=JSON.parse(document.getElementById('home-progress-config').textContent);
  const rows=document.getElementById('home-progress-rows'),summary=document.getElementById('home-progress-summary');
  const node=(tag,text)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;return n;};
  function render(){
    let finished=0,totalChecked=0,totalQuestions=0,inaccessible=0;
    rows.replaceChildren();
    for(const section of sections){
      let saved,unavailable=false;
      try{
        const data=JSON.parse(localStorage.getItem(`c11:${section.slug}:progress:v1`)||'null');
        if(data?.version===1&&data.questions&&typeof data.questions==='object')saved=data;
      }catch{unavailable=true;inaccessible++;}
      let checked=0,wrong=0,started=false;
      for(const q of section.questions){
        const r=saved?.questions[q.id];
        if(!r||r.signature!==q.signature||window.C11Annotation.implicitBlankCredit(section.slug,q.id,r))continue;
        if(r.state!==null&&r.state!==undefined||r.attempts>0||r.hint||r.revealed)started=true;
        if(r.attempts>0&&!r.dirty&&['correct','wrong'].includes(r.result)){
          checked++;if(r.result==='wrong')wrong++;
        }
      }
      const count=section.questions.length,done=checked===count;
      if(done)finished++;
      totalChecked+=checked;totalQuestions+=count;
      const row=node('tr');row.setAttribute('role','row');row.dataset.section=section.slug;
      const heading=node('th');heading.scope='row';heading.setAttribute('role','rowheader');
      const link=node('a',section.title);link.href=section.slug+'/index.html'+(section.slug==='correction-epreuves'?'':'#pratique');heading.append(link);
      const progress=node('td');progress.dataset.label='Exercices vérifiés';
      const label=node('span',unavailable?'Indisponible':`${checked} / ${count}`);label.className='home-progress-count';
      const bar=node('progress');bar.max=count;bar.value=checked;bar.setAttribute('aria-label',`${section.title} : ${checked} exercices vérifiés sur ${count}`);
      progress.append(label);if(!unavailable)progress.append(bar);
      const state=node('td');state.dataset.label='État';
      const badge=node('span',unavailable?'Sauvegarde inaccessible':done?'Terminée':started?'En cours':'À commencer');
      badge.className='home-progress-badge';badge.dataset.state=unavailable?'unknown':done?(wrong?'review':'done'):started?'started':'new';state.append(badge);
      const review=node('td',unavailable?'Indisponible':String(wrong));review.dataset.label='À revoir';
      for(const cell of [progress,state,review])cell.setAttribute('role','cell');
      row.append(heading,progress,state,review);rows.append(row);
    }
    summary.textContent=`${finished} section${finished>1?'s':''} terminée${finished>1?'s':''} sur ${sections.length} · ${totalChecked} exercices vérifiés sur ${totalQuestions}${inaccessible?' · Certaines sauvegardes sont inaccessibles.':''}`;
  }
  render();
  addEventListener('pageshow',render);
  addEventListener('storage',event=>{if(event.key===null||event.key.startsWith('c11:'))render();});
  document.addEventListener('visibilitychange',()=>{if(!document.hidden)render();});
})();
