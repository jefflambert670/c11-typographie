(() => {
  "use strict";
  const root = document.getElementById("espaces-justifies");
  if (!root) return;
  const tracking=window.C11Progress;
  let question=0;
  const {nearest,geometry,overlay} = window.C11Annotation;
  for (const card of root.querySelectorAll(".cps-card")) {
    const assessment=document.createElement("p");assessment.className="rp-assessment";assessment.hidden=true;
    card.querySelector("h4").after(assessment);
    const paper = card.querySelector(".cps-paper");
    const copy = card.querySelector(".cps-copy");
    const marks = card.querySelector(".cps-marks");
    const sign = card.querySelector("[data-close-sign]");
    const divMark = window.C11Signs.close_up;
    sign.insertAdjacentHTML("afterbegin", divMark.marge);
    sign.addEventListener("click",()=>{
      const active=sign.getAttribute("aria-pressed")!=="true";
      sign.setAttribute("aria-pressed",String(active));
      status.textContent=active?"Signe choisi : rapprocher sans joindre.":"Aucun signe sélectionné.";
    });
    const check = card.querySelector("[data-check]");
    const toggle = card.querySelector("[data-show-spaces]");
    const unchanged = card.querySelector("[data-unchanged]");
    const answer = card.querySelector(".cps-answer");
    const status = card.querySelector(".cps-status");
    const choices = [...card.querySelectorAll("[data-align]")];
    const value = copy.textContent;
    const gaps = [...value.matchAll(/ +/g)].map(m=>[m.index,m.index+m[0].length]);
    const id=`paragraph-${++question}`;
    const record=tracking?.register(id,'Paragraphes justifiés',card.querySelector('h4').textContent,answer.textContent,'Repérer les doubles espaces.',value);
    const selected = new Set(record?.state?.selected||[]);
    let confirmed=Boolean(record?.state?.confirmed);
    const snapshot=()=>({selected:[...selected],hintUsed,alignment:card.dataset.alignment,...(confirmed&&{confirmed})});
    let active = -1,hintUsed=record?.state?.hintUsed||false;
    if(record?.state?.alignment)card.dataset.alignment=record.state.alignment;
    const dotsShown = () => toggle.getAttribute("aria-pressed")==="true";
    function paint() {
      marks.replaceChildren();
      for (const i of selected) {
        overlay(copy,marks,...gaps[i],"cps-stroke");
      }
      for(const stroke of marks.querySelectorAll(".cps-stroke")) stroke.innerHTML=divMark.texte;
      if (active>=0 && document.activeElement===copy) overlay(copy,marks,...gaps[active],"cps-caret");
      if (!dotsShown()) return;
      const box = marks.getBoundingClientRect();
      for (let i=0; i<value.length; i++) {
        if (value[i]!==" ") continue;
        const rect=geometry(copy,i,i+1)[0];
        if (!rect || rect.width<=1 || rect.right>box.right) continue;
        const dot=document.createElement("span");
        dot.className="cps-dot c11-hidden-glyph";
        dot.textContent="\uE020";
        if (value[i-1]===" " || value[i+1]===" ") dot.dataset.double="";
        dot.style.left=(rect.left+rect.width/2-box.left)+"px";
        dot.style.top=(rect.top+rect.height*.63-box.top)+"px";
        marks.append(dot);
      }
    }
    const total = n => n===1 ? "1 marque" : `${n} marques`;
    function reveal(show) {
      toggle.setAttribute("aria-pressed",String(show));
      toggle.textContent=show?"Masquer les espaces":"Afficher les espaces";
    }
    function showDecision() {
      if(selected.size)confirmed=false;
      unchanged.disabled=selected.size>0||check.disabled;
      unchanged.setAttribute("aria-pressed",String(confirmed));
    }
    unchanged.addEventListener("click",()=>{
      confirmed=!confirmed;showDecision();
      delete card.dataset.result;assessment.hidden=true;
      tracking?.edit(id,snapshot());
    });
    showDecision();
    function annotate(index) {
      if (index<0 || check.disabled) return;
      if (sign.getAttribute("aria-pressed")!=="true"){status.textContent="Choisis d’abord le signe « Rapprocher sans joindre ».";return;}
      if (selected.has(index)) selected.delete(index); else selected.add(index);
      delete card.dataset.result;assessment.hidden=true;
      showDecision();status.textContent=total(selected.size)+".";
      paint();tracking?.edit(id,snapshot());
    }
    choices.forEach(button=>button.addEventListener("click",()=>{
      card.dataset.alignment=button.dataset.align;
      choices.forEach(x=>x.setAttribute("aria-pressed",String(x===button)));
      paint();
    }));
    copy.addEventListener("click",e=>{
      active=-1;
      const gap=nearest(copy,gaps,e.clientX,e.clientY);
      if (!gap) return;
      // Touch tolerance helps place a mark; touching the middle of a word does not mark a distant gap.
      const nearGap=geometry(copy,...gap).some(r=>r.width>0 && e.clientX>=r.left-5 && e.clientX<=r.right+5 && e.clientY>=r.top-3 && e.clientY<=r.bottom+3);
      if (nearGap) annotate(gaps.indexOf(gap));
    });
    copy.addEventListener("keydown",e=>{
      if (!["ArrowLeft","ArrowRight","Home","End","Enter"," "].includes(e.key) || check.disabled) return;
      e.preventDefault();
      if (e.key==="Enter" || e.key===" ") {active=Math.max(0,active);annotate(active);return;}
      active=e.key==="Home"?0:e.key==="End"?gaps.length-1:
        active<0?0:Math.max(0,Math.min(gaps.length-1,active+(e.key==="ArrowLeft"?-1:1)));
      const [from,to]=gaps[active];
      status.textContent=`Blanc entre ${value.slice(0,from).split(" ").at(-1)} et ${value.slice(to).split(" ")[0]}${selected.has(active)?" (marqué)":""}.`;
      paint();
    });
    copy.addEventListener("blur",paint);
    check.addEventListener("click",()=>{
      const unanswered=!selected.size&&!confirmed;
      if(unanswered&&!hintUsed){
        hintUsed=true;tracking?.assess(id,snapshot(),{hint:true,attempt:false});card.dataset.result="pending";assessment.textContent="À essayer";assessment.hidden=false;
        status.textContent="Un indice. Compare les blancs sur une même ligne, car la justification peut les élargir. Certains paragraphes sont déjà justes. Vérifie encore sans rien marquer pour voir le corrigé.";
        return;
      }
      let found=0,missed=0,extra=0;
      gaps.forEach(([a,b],i)=>{
        const marked=selected.has(i);
        if (b-a>1) {if (marked) found++; else missed++;}
        else if (marked) extra++;
      });
      const ok=!unanswered&&!missed&&!extra;
      tracking?.assess(id,snapshot(),{ok,unanswered,attempt:!unanswered});
      card.dataset.result=unanswered?"pending":ok?"correct":"wrong";
      assessment.textContent=unanswered?"Non évalué":ok?"Réponse juste":"À revoir";assessment.hidden=false;
      status.textContent=unanswered ? "Corrigé affiché. Ce paragraphe reste non évalué." : missed||extra ? `Doubles espaces repérées : ${found}. Oubliées : ${missed}. Marques sur des espaces simples : ${extra}.` :
        found ? "Toutes les doubles espaces sont repérées." : "Bien vu : aucune double espace.";
      answer.hidden=false;
      toggle.hidden=false;
      check.disabled=true;showDecision();
      toggle.focus({preventScroll:true});
      paint();
    });
    toggle.addEventListener("click",()=>{reveal(!dotsShown());paint();});
    card.querySelector("[data-reset]").addEventListener("click",()=>{
      active=-1;selected.clear();check.disabled=false;sign.setAttribute("aria-pressed","false");
      hintUsed=false;confirmed=false;showDecision();tracking?.edit(id,snapshot());
      delete card.dataset.result;assessment.hidden=true;
      reveal(false);toggle.hidden=true;answer.hidden=true;
      status.textContent="Les marques sont effacées.";
      paint();copy.focus({preventScroll:true});
    });
    if(record?.result&&!record.dirty){card.dataset.result=record.result;assessment.hidden=false;assessment.textContent=record.result==='pending'?'À essayer':record.result==='correct'?'Réponse juste':'À revoir';}
    if (typeof ResizeObserver==="function") new ResizeObserver(paint).observe(paper);
    if (document.fonts) document.fonts.ready.then(paint);
  }
})();
