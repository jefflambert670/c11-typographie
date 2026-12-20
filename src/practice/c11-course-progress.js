(() => {
  'use strict';
  const tracking=window.C11Progress,config=JSON.parse(document.getElementById('c11-progress-config').textContent);
  const replaying={value:true};
  for(const quiz of config.quizzes){
    const options=document.getElementById(quiz.prefix+'options'),count=document.getElementById(quiz.prefix+'count'),next=document.getElementById(quiz.prefix+(quiz.prefix?'question-next':'next'));
    const index=()=>Number(count.textContent.match(/Question (\d+)/u)?.[1]||0)-1;
    quiz.ids.forEach(id=>tracking.register(id,config.questions[Object.keys(config.questions).find(k=>config.questions[k].id===id)].group,id,'','',id));
    options.addEventListener('click',event=>{
      const b=event.target.closest('button');if(!b||replaying.value)return;
      const n=index(),id=quiz.ids[n];if(!id)return;
      const choice=[...options.children].indexOf(b);
      queueMicrotask(()=>{
        const ok=b.classList.contains('correct'),wrong=b.classList.contains('wrong');if(!ok&&!wrong)return;
        tracking.assess(id,[...(tracking.get(id).state||[]),choice],{ok,aid:wrong,revealed:ok});
      });
    });
    next.addEventListener('click',()=>{if(!replaying.value&&index()<0){
      quiz.ids.forEach(id=>tracking.edit(id,null));
      tracking.position('quiz-'+quiz.name,0);
    }},true);
    next.addEventListener('click',()=>{if(!replaying.value)queueMicrotask(()=>tracking.position('quiz-'+quiz.name,index()<0?quiz.ids.length:index()));});
    const target=Math.min(tracking.position('quiz-'+quiz.name),quiz.ids.length);
    for(let n=0;n<=target&&n<quiz.ids.length;n++){
      for(const choice of tracking.get(quiz.ids[n]).state||[])options.children[choice]?.click();
      if(n<target&&!next.disabled)next.click();
    }
  }
  const active=tracking.position('active-tab');
  if(active&&!location.hash){
    document.querySelector(`[data-lesson="${active==='insert'?'letters':active}"]`)?.click();
    if(active==='insert')document.querySelector('[data-letter-mode="insert"]')?.click();
  }
  replaying.value=false;
  document.addEventListener('c11-lesson-change',event=>tracking.position('active-tab',event.detail.id));
})();
