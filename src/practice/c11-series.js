(() => {
  "use strict";
  const root=document.getElementById("series");
  if(!root)return;
  const data=JSON.parse(document.getElementById("series-data").textContent);
  const {nearest,overlay,geometry}=window.C11Annotation, bank=window.C11Signs;
  const host=root.querySelector(".cs-host"), status=root.querySelector(".cs-status"), controls=root.querySelector(".cs-lots");
  const keys=new Set(data.series.flatMap(([,rows])=>rows.flatMap(row=>row.parts.flatMap(part=>part.actions.flatMap(a=>a.other?[a.kind,a.other[0]]:[a.kind])))));
  const tracking=window.C11Progress;
  const questionId=(lot,row)=>`series-${lot+1}-${row+1}`;
  let observer,index=0,paletteCleanup;
  const el=(tag,text,cls)=>{
    const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;
  };
  function button(label,action){
    const b=el("button",label,"rp-btn");b.type="button";b.addEventListener("click",action);return b;
  }
  function glyph(key,where="marge"){
    const n=el("span",undefined,"cs-glyph");
    n.setAttribute("aria-hidden","true");n.innerHTML=bank[key][where];return n;
  }
  const ital=(part,n)=>Boolean(part.italic_choices?.[n]??part.italic);
  const spaces=new Set(["space","nbsp","fine","demi"]);
  const replacements=new Set([...spaces].map(s=>"swap_"+s));
  if([...keys].some(k=>spaces.has(k)||replacements.has(k))){
    for(const s of ["space","nbsp","fine"]){keys.add(s);keys.add("swap_"+s);}
  }
  const chars=new Set(["cap","lower","delete","replace_char"]);
  const hints={
    abreviations:"Observe les points, les lettres gardées dans les abréviations et les symboles d’unités.",
    adressage:"Compare la façon d’écrire une adresse dans une phrase et dans un bloc postal. Regarde aussi les espaces et les majuscules.",
    capitales:"Demande-toi ce que le mot nomme et où il se trouve dans la phrase. Vérifie aussi les accents.",
    coupures:"Observe les endroits où les mots ou les groupes passent à la ligne. Demande-toi quels éléments doivent rester ensemble.",
    espacements:"Regarde les blancs entre les mots, les nombres et les signes. Compare-les sur la même ligne.",
    italiques:"Demande-toi si le passage est un titre, un nom particulier, un mot dont on parle ou un mot utilisé normalement.",
    nombres:"Demande-toi si le nombre indique une quantité, un numéro, une date ou une mesure. Vérifie sa présentation.",
  };
  function material(row){
    let text="",fixed="";
    const originalStyles=[],fixedStyles=[], marks=[];
    row.text.split(/(\{\d+\})/).forEach((frag,i)=>{
      if(!(i%2)){text+=frag;fixed+=frag;originalStyles.push(...Array(frag.length).fill(false));fixedStyles.push(...Array(frag.length).fill(false));return;}
      const part=row.parts[Number(frag.slice(1,-1))];
      const from=part.start,old=part.choices[from],next=part.choices[0],at=text.length;
      marks.push(...part.actions.map(mark=>({...mark,a:at+mark.a,b:at+mark.b,
        alternate:mark.alternate?.map(x=>x+at),
        other:mark.other&&[mark.other[0],mark.other[1]+at,mark.other[2]+at]})));
      text+=old;fixed+=next;
      originalStyles.push(...Array(old.length).fill(ital(part,from)));fixedStyles.push(...Array(next.length).fill(ital(part,0)));
    });
    return {text,fixed,originalStyles,fixedStyles,marks};
  }
  function show(dest,text,styles){
    for(let a=0;a<text.length;){
      const style=styles[a];let b=a+1;
      while(b<text.length && styles[b]===style)b++;
      const s=text.slice(a,b);
      const container=style?el("em"):dest;
      if(data.slug==="coupures"){
        for(const part of s.split(/( ⏎ )/u)){
          if(part===" ⏎ ")container.append(el("span",part,"cs-line-break"));
          else if(part)container.append(document.createTextNode(part));
        }
      }
      else for(const part of s.split(/(\d+(?:[ \u00a0\u202f]+\d+)+)/gu)){
        if(/^\d+[ \u00a0\u202f]+\d/u.test(part))container.append(el("span",part,"cs-no-wrap"));
        else if(part)container.append(document.createTextNode(part));
      }
      if(style)dest.append(container);
      a=b;
    }
  }
  function form(part,i){
    const wrap=el("span");
    wrap.append(el(ital(part,i)?"em":"span",part.choices[i],"cs-preserve"));
    if(part.choice_labels?.[i])wrap.append(document.createTextNode(` (${part.choice_labels[i]})`));
    return wrap;
  }
  function ruleReferences(row){
    const refs=el("ul");
    for(const part of row.parts.filter(p=>p.start!==0)){
      const [number,page,why]=data.rules[part.rule],detail=el("li");
      detail.append(form(part,part.start),document.createTextNode(" → "),form(part,0),document.createTextNode(" : "+why+" "));
      const link=el("a",number==="report"?"Signes de report sur le site":`Règle ${number} du site`);
      link.href=number==="report"?"#report":"#regle-"+number;
      detail.append(el("span",page?`Modulo, p. ${page} · `:"Convention DIV · "),link);
      refs.append(detail);
    }
    return refs;
  }
  const norm=s=>s.normalize("NFC").replace(/'/g,"’");
  function units(mark,text){
    const style=mark.kind==="ital"||mark.kind==="roman";
    if(!style && mark.kind!=="cap" && mark.kind!=="lower")return [mark];
    const result=[];
    let at=mark.a;
    for(const char of text.slice(mark.a,mark.b)){
      const changes=style?!/^\s$/u.test(char):
        char!==(mark.kind==="cap"?char.toUpperCase():char.toLowerCase());
      if(changes)result.push({...mark,a:at,b:at+char.length});
      at+=char.length;
    }
    // An annotation that changes nothing must still be rejected as an extra sign.
    return result.length?result:[mark];
  }
  function match(expected,note,text){
    if(expected.other){
      const [kind,a,b]=expected.other;
      if(note.kind===kind && note.a>=a && note.b<=b && note.b>note.a)return true;
    }
    const identical=note.kind===expected.kind;
    const equivalentFine=data.slug==="nombres" &&
      ((expected.kind==="fine" && note.kind==="nbsp")||(expected.kind==="swap_fine" && note.kind==="swap_nbsp"));
    if(!identical&&!equivalentFine)return false;
    if(expected.kind==="prev"||expected.kind==="next")return note.a>=expected.a && note.b<=expected.b && note.b>note.a;
    if(expected.payload!==undefined){
      const correct=text.slice(0,expected.a)+expected.payload+text.slice(expected.b);
      const proposed=text.slice(0,note.a)+(note.payload||"")+text.slice(note.b);
      return norm(proposed)===norm(correct);
    }
    return (note.a===expected.a && note.b===expected.b) ||
      (expected.alternate && note.a===expected.alternate[0] && note.b===expected.alternate[1]);
  }
  function openLot(i,focus=true){
    observer?.disconnect();
    paletteCleanup?.();
    observer=typeof ResizeObserver==="function"?new ResizeObserver(entries=>entries.forEach(e=>e.target.paint?.())):null;
    index=i;tracking?.position("series",i);
    const [title,rows]=data.series[i];
    [...controls.children].forEach((b,j)=>b.setAttribute("aria-pressed",String(j===i)));
    const heading=el("h4",`Série ${i+1} · ${title}`);heading.tabIndex=-1;
    const tray=el("div",undefined,"rp-btns cs-bank");
    tray.setAttribute("role","group");tray.setAttribute("aria-label","Banque de signes DIV");
    const choice=el("p","Choisis un signe DIV.","cs-choice");
    choice.setAttribute("role","status");
    const list=el("ol",undefined,"cs-lines");
    const workspace=el("div",undefined,"cs-workspace");
    const palette=el("div",undefined,"cs-palette");
    palette.setAttribute("role","toolbar");palette.setAttribute("aria-label","Signes de correction, accès rapide");
    const context=el("p","Phrase 1","cs-palette-context");context.id="cs-palette-context";
    palette.append(context);palette.setAttribute("aria-describedby",context.id);
    const compact=matchMedia("(max-width:899px)");
    const orient=()=>palette.setAttribute("aria-orientation",compact.matches?"horizontal":"vertical");
    orient();compact.addEventListener("change",orient);
    paletteCleanup=()=>compact.removeEventListener("change",orient);
    let mode="",activeClose;
    const signControls=[];
    function selectSign(key){
      activeClose?.();mode=key;
      signControls.forEach(control=>{
        const selected=control.key===key;
        control.legend.setAttribute("aria-pressed",String(selected));
        control.quick.setAttribute("aria-pressed",String(selected));
        control.quick.tabIndex=selected?0:-1;
      });
      choice.textContent=`Signe choisi : ${bank[key].label}.`;
    }
    for(const key of Object.keys(bank).filter(k=>keys.has(k))){
      const control=button(bank[key].label,()=>selectSign(key));
      control.prepend(glyph(key));control.dataset.sign=key;control.setAttribute("aria-pressed","false");tray.append(control);
      const quick=button("",()=>selectSign(key));
      quick.classList.add("cs-tool");quick.append(glyph(key));quick.dataset.quickSign=key;
      quick.setAttribute("aria-label",`Palette : ${bank[key].label}`);quick.title=bank[key].label;
      quick.setAttribute("aria-pressed","false");quick.tabIndex=signControls.length?-1:0;
      signControls.push({key,legend:control,quick});palette.append(quick);
    }
    palette.addEventListener("keydown",event=>{
      const current=signControls.findIndex(control=>control.quick===event.target);
      if(current<0)return;
      let next;
      if(event.key==="Home")next=0;
      else if(event.key==="End")next=signControls.length-1;
      else if(event.key==="ArrowLeft")next=current-1;
      else if(event.key==="ArrowRight")next=current+1;
      else if(event.key==="ArrowUp")next=current-(compact.matches?1:2);
      else if(event.key==="ArrowDown")next=current+(compact.matches?1:2);
      else return;
      event.preventDefault();next=(next+signControls.length)%signControls.length;
      const selected=signControls[next];selectSign(selected.key);selected.quick.focus({preventScroll:true});
      const box=selected.quick.getBoundingClientRect(),outer=palette.getBoundingClientRect();
      if(box.left<outer.left)palette.scrollLeft-=outer.left-box.left;
      if(box.right>outer.right)palette.scrollLeft+=box.right-outer.right;
      if(box.top<outer.top)palette.scrollTop-=outer.top-box.top;
      if(box.bottom>outer.bottom)palette.scrollTop+=box.bottom-outer.bottom;
    });
    const states=rows.map((row,rowIndex)=>{
      const model=material(row),{text}=model;
      const id=questionId(i,rowIndex),record=tracking?.get(id),restored=record?.state;
      const progress={hintUsed:restored?.hintUsed||false};
      let ready=false;
      let confirmed=Boolean(restored?.confirmed);
      const snapshot=()=>({notes,marginNotes,hintUsed:progress.hintUsed,...(confirmed&&{confirmed})});
      const unchanged=button("Rien à corriger",()=>{
        confirmed=!confirmed;
        feedback.hidden=true;
        renderNotes();
      });
      unchanged.setAttribute("aria-label",`Phrase ${rowIndex+1} : rien à corriger`);
      function saveProgress(){
        if(!ready||!tracking)return;
        tracking.edit(id,snapshot());
        tracking.answer(id,notes.length?notes.map(n=>`${bank[n.kind].label} sur « ${text.slice(n.a,n.b)} »${n.payload?` → ${n.payload}`:''}`).join('; ')+`. Marge : ${marginNotes.map(n=>bank[n.kind].label+(n.payload?' '+n.payload:'')).join(', ')||'aucun report'}`:'Aucune annotation.');
      }
      const words=[...text.matchAll(/[\p{L}\p{M}\p{N}]+(?:[’'‑-][\p{L}\p{M}\p{N}]+)*|[^\s]/gu)].map(m=>[m.index,m.index+m[0].length]);
      const visible=[...text.matchAll(/[^\s]/gu)].map(m=>[m.index,m.index+m[0].length]);
      const blanks=[...text.matchAll(/\s+/gu)].map(m=>[m.index,m.index+m[0].length]);
      const individual=[...text.matchAll(/[\s\S]/gu)].map(m=>[m.index,m.index+m[0].length]);
      const gaps=Array.from({length:text.length+1},(_,n)=>[n,n]);
      const item=el("li");
      const assessment=el("p",undefined,"cs-assessment");assessment.hidden=true;
      const layout=el("div",undefined,"cs-proof-layout");
      const paper=el("div",undefined,"cs-paper");
      const line=el("p",undefined,"cs-sentence");line.tabIndex=0;
      line.setAttribute("aria-label",`Phrase ${rowIndex+1} : ${text}`);
      line.setAttribute("aria-describedby","cs-keys");
      show(line,text,model.originalStyles);
      const layer=el("div",undefined,"cs-layer");layer.setAttribute("aria-hidden","true");paper.append(line,layer);
      const editor=el("div",undefined,"cs-editor");editor.hidden=true;
      const feedback=el("div",undefined,"cs-feedback");feedback.hidden=true;
      const margin=el("div",undefined,"cs-proof-margin");
      const marginHead=el("span","Marge","cs-margin-label");
      const marginList=el("div",undefined,"cs-margin-list");
      const marginButton=button("Reporter le signe",()=>{
        if(!mode){choice.textContent="Choisis d’abord un signe DIV.";return;}
        const sign=mode;
        const available=notes.filter(n=>!marginNotes.some(m=>m.source===n.id));
        const matching=available.find(n=>n.id===lastNote && n.kind===sign)||available.find(n=>n.kind===sign);
        const pending=matching||available[0];
        if(!pending){choice.textContent="Pose d’abord le signe dans le texte.";return;}
        const report={id:++marginCounter,source:pending.id,kind:sign,payload:bank[sign].payload?pending.payload:""};
        marginNotes.push(report);
        selectedMargin=null;
        feedback.hidden=true;renderNotes();
      });
      const marginActions=el("div",undefined,"cs-margin-actions");
      const marginStatus=el("p",undefined,"cs-margin-status");marginStatus.setAttribute("role","status");
      margin.append(marginHead,marginButton,marginList,marginActions,marginStatus);
      layout.append(paper,margin);
      const notesList=el("div",undefined,"cs-marks");
      let notes=[],marginNotes=[],counter=0,marginCounter=0,lastNote,
        selectedMargin=null,dragged=null,selected,base,extending=false,cursor=0;
      function caret(at){
        const end=at===text.length;
        const rect=geometry(line,end?at-1:at,end?at:at+1)[0];
        return rect&&{left:end?rect.right:rect.left,right:end?rect.right:rect.left,top:rect.top,height:rect.height,width:0};
      }
      function markRects(a,b){return a===b?[caret(a)].filter(Boolean):geometry(line,a,b);}
      function paint(){
        layer.replaceChildren();const box=layer.getBoundingClientRect();
        for(const n of notes){
          const {kind}=n;
          const insertion=spaces.has(kind)||kind==="insert";
          const rects=markRects(n.a,n.b);
          for(const [j,r] of rects.entries()){
            if(insertion&&j>0)break;
            const sign=glyph(kind,"texte");
            sign.classList.add("cs-proof-mark");sign.dataset.kind=kind;
            const underline=["cap","ital","roman","replace","delete_word"].includes(kind);
            const x=insertion?(n.a===n.b?r.left:r.left+r.width/2):underline?r.left:r.left+r.width/2;
            const em=parseFloat(getComputedStyle(line).fontSize);
            const w=insertion?em*.689:underline?Math.max(r.width,5):(kind==="prev"||kind==="next")?Math.max(r.width,15):kind==="join"?13:9;
            const h=kind==="close_up"?8:insertion?em*1.55:underline?kind==="cap"?7:kind==="ital"||kind==="roman"?3:10:kind==="join"?17:r.height+1;
            const y=kind==="close_up"?r.top+r.height-1:insertion?r.top-em*.10:underline?r.top+r.height-1:r.top;
            Object.assign(sign.style,{left:`${x-box.left-(underline?0:w/2)}px`,top:`${y-box.top}px`,width:`${w}px`,height:`${h}px`});layer.append(sign);
          }
        }
        if(selected){
          if(selected[0]===selected[1]){
            const r=caret(selected[0]);
            if(r){const n=el("span",undefined,"cs-selection cs-caret-line");Object.assign(n.style,{left:`${r.left-box.left}px`,top:`${r.top-box.top}px`,height:`${r.height}px`});layer.append(n);}
          }else overlay(line,layer,...selected,"cs-selection");
        }
      }
      paper.paint=paint;observer?.observe(paper);
      function close(){selected=base=undefined;extending=false;editor.hidden=true;paint();if(activeClose===close)activeClose=null;}
      function renderNotes(){
        const hasSigns=Boolean(notes.length||marginNotes.length);
        if(hasSigns)confirmed=false;
        unchanged.disabled=hasSigns;
        unchanged.setAttribute("aria-pressed",String(confirmed));
        saveProgress();
        if(feedback.hidden){delete item.dataset.result;assessment.hidden=true;}
        notes.sort((a,b)=>a.a-b.a||a.b-b.b);
        notesList.replaceChildren();
        marginList.replaceChildren();
        notes.forEach((note,k)=>{
          const number=k+1;
          const entry=el("div",undefined,"cs-mark-entry");
          const where=text.slice(note.a,note.b);
          const label=`${number}. ${bank[note.kind].label}${where.trim()? ` (« ${where} »)`:""}`;
          entry.append(el("span",label),button(`Retirer le signe ${number}`,()=>{
            notes=notes.filter(n=>n!==note);marginNotes=marginNotes.filter(n=>n.source!==note.id);
            feedback.hidden=true;renderNotes();paint();line.focus({preventScroll:true});
          }));
          notesList.append(entry);
        });
        marginActions.replaceChildren();
        marginActions.hidden=true;
        for(const [i,report] of marginNotes.entries()){
          const entry=button(String(i+1),()=>{
            selectedMargin=selectedMargin===report.id?null:report.id;
            renderNotes();
            marginList.querySelector(`[data-report-id="${report.id}"]`)?.focus({preventScroll:true});
          });
          entry.dataset.reportId=report.id;
          entry.dataset.kind=report.kind;
          entry.setAttribute("aria-label",`Signe ${i+1} en marge : ${bank[report.kind].label}`);
          entry.setAttribute("aria-pressed",String(selectedMargin===report.id));
          entry.prepend(glyph(report.kind));
          if(report.payload)entry.append(el("span",report.payload,"cs-preserve"));
          const slot=el("span",undefined,"cs-report-slot");
          slot.draggable=true;
          slot.addEventListener("dragstart",e=>{
            dragged=report.id;
            e.dataTransfer.setData("text/plain",String(report.id));
            e.dataTransfer.effectAllowed="move";
            slot.classList.add("cs-dragging");
          });
          slot.addEventListener("dragend",()=>{
            dragged=null;slot.classList.remove("cs-dragging");
            marginList.querySelectorAll(".cs-drop").forEach(n=>n.classList.remove("cs-drop"));
          });
          slot.addEventListener("dragover",e=>{
            if(dragged===null || dragged===report.id)return;
            e.preventDefault();e.dataTransfer.dropEffect="move";slot.classList.add("cs-drop");
          });
          slot.addEventListener("dragleave",()=>slot.classList.remove("cs-drop"));
          slot.addEventListener("drop",e=>{
            if(dragged===null || dragged===report.id)return;
            e.preventDefault();
            const from=dragged;dragged=null;
            moveReport(from,i);
          });
          entry.addEventListener("keydown",e=>{
            if(e.key==="ArrowLeft" || e.key==="ArrowRight"){
              e.preventDefault();moveReport(report.id,i+(e.key==="ArrowLeft"?-1:1));
            }else if(e.key==="Delete" || e.key==="Backspace"){
              e.preventDefault();removeReport(report.id);
            }
          });
          slot.append(entry);marginList.append(slot);
          if(report.id===selectedMargin){
            const previous=button("←",()=>moveReport(report.id,i-1));
            const next=button("→",()=>moveReport(report.id,i+1));
            previous.setAttribute("aria-label","Déplacer le signe vers le début de la marge");
            next.setAttribute("aria-label","Déplacer le signe vers la fin de la marge");
            previous.disabled=i===0;next.disabled=i===marginNotes.length-1;
            marginActions.append(previous,next,button("Retirer le signe en marge",()=>removeReport(report.id)));
            marginActions.hidden=false;
          }
        }
        marginButton.setAttribute("aria-label",`Reporter le signe, marge de la phrase ${rowIndex+1}`);
      }
      function moveReport(id,to){
        const from=marginNotes.findIndex(m=>m.id===id);
        if(from<0||to<0||to>=marginNotes.length||from===to)return;
        const [report]=marginNotes.splice(from,1);
        marginNotes.splice(to,0,report);
        selectedMargin=id;
        feedback.hidden=true;renderNotes();
        marginStatus.textContent=`Signe déplacé à la position ${to+1}.`;
        marginList.querySelector(`[data-report-id="${id}"]`)?.focus({preventScroll:true});
      }
      function removeReport(id){
        marginNotes=marginNotes.filter(m=>m.id!==id);
        selectedMargin=null;
        feedback.hidden=true;renderNotes();marginButton.focus({preventScroll:true});
      }
      if(restored){
        notes=restored.notes||[];marginNotes=restored.marginNotes||[];
        counter=Math.max(0,...notes.map(n=>n.id));marginCounter=Math.max(0,...marginNotes.map(n=>n.id));
      }
      renderNotes();ready=true;
      if(record?.result && !record.dirty){
        item.dataset.result=record.result;assessment.hidden=false;
        assessment.textContent=record.result==='pending'?'À essayer':record.result==='correct'?'Réponse juste':'À revoir';
        if(record.feedback){
          const cached=record.feedback;
          const current=cached.includes(model.fixed)&&row.parts.filter(p=>p.start!==0)
            .every(p=>cached.some(text=>text.includes(data.rules[p.rule][2])));
          if(current||cached[0]==="Un indice"){
            feedback.replaceChildren(...cached.map(text=>el("p",text)));
          }else{
            const solution=el("p",undefined,"cs-preserve");
            show(solution,model.fixed,model.fixedStyles);
            feedback.replaceChildren(el("strong","Corrigé mis à jour."),solution);
            const refs=ruleReferences(row);
            if(refs.children.length)feedback.append(refs);
          }
          feedback.hidden=false;
        }
      }
      function candidates(){
        if(mode==="delete"||mode==="replace_char")return individual;
        if(chars.has(mode))return visible;
        if(mode==="insert"||spaces.has(mode))return gaps;
        if(mode==="join"||mode==="close_up")return blanks;
        if(replacements.has(mode))return [...blanks,...individual];
        return words;
      }
      function hit(x,y){
        const points=candidates();
        if(mode==="insert"||spaces.has(mode)){
          let best,dist=Infinity;
          for(const point of points){
            for(const r of markRects(...point)){
              if(point[0]!==point[1]&&r.width<.1)continue;
              const dx=Math.max(r.left-x,x-r.right,0),dy=Math.max(r.top-y,y-r.top-r.height,0);
              const d=dx+5*dy+(point[0]===point[1]?.1:0);
              if(d<dist){dist=d;best=point;}
            }
          }
          return dist<24?best:undefined;
        }
        return nearest(line,points,x,y);
      }
      function place(a,b,preserveBase=false){
        if(activeClose&&activeClose!==close)activeClose();
        activeClose=close;if(!preserveBase)base=[a,b];
        selected=[a,b];editor.hidden=false;
        const kind=mode;
        const old=text.slice(a,b);
        const label=el("label",`${bank[kind].label} ${old.trim()?`sur « ${old} »`:a===b?"au point d’insertion":"sur le blanc sélectionné"}`);
        const field=el("textarea");
        field.rows=1;field.spellcheck=false;field.setAttribute("autocomplete","off");field.setAttribute("autocapitalize","off");field.setAttribute("autocorrect","off");
        field.setAttribute("aria-label","Caractères à reporter en marge");
        const panel=el("div",undefined,"rp-btns cs-edit-actions");
        const hint=el("p",undefined,"cs-editor-note");hint.setAttribute("role","status");
        function save(){
          if(bank[kind].payload && !field.value){hint.textContent="Indique quoi écrire dans la marge.";return;}
          if(notes.some(n=>(n.a===a&&n.b===b)||(n.a<b&&n.b>a))){
            hint.textContent="Retire d’abord le signe déjà posé à cet endroit.";return;
          }
          if(spaces.has(kind) && a!==b){hint.textContent="Choisis un point où il manque une espace, ou utilise le signe de remplacement.";return;}
          if(replacements.has(kind) && b-a!==1 && !/^[ \u00a0\u202f\u2002]+$/u.test(old)){hint.textContent="Pose le trait oblique sur le caractère ou le blanc à remplacer.";return;}
          lastNote=++counter;
          notes.push({a,b,kind,payload:field.value,id:lastNote});
          feedback.hidden=true;status.textContent="";
          renderNotes();close();line.focus({preventScroll:true});
        }
        const commit=button("Poser le signe",save);
        panel.append(commit);
        if(a!==b && (!chars.has(kind)||kind==="cap"||kind==="lower") && !replacements.has(kind))panel.append(button(extending?"Touche la fin du passage":"Étendre la sélection",e=>{
          extending=true;e.currentTarget.textContent="Touche la fin du passage";line.focus({preventScroll:true});
        }));
        panel.append(button("Annuler",()=>{close();line.focus({preventScroll:true});}));
        editor.replaceChildren(label,panel);
        if(bank[kind].payload){
          label.append(field);
          const special=el("details",undefined,"cs-special");
          const choices=el("div",undefined,"rp-btns");
          for(const [name,value] of [["Insécable"," "],["Fine insécable"," "],["Demi-cadratin"," "],["ᵉ","ᵉ"],["ᵉʳ","ᵉʳ"],["ʳᵉ","ʳᵉ"],["ᵒ","ᵒ"],["°","°"]]){
            choices.append(button(name,()=>{field.setRangeText(value,field.selectionStart,field.selectionEnd,"end");field.focus();}));
          }
          special.append(el("summary","Caractères spéciaux"),choices);editor.append(special);
        }
        editor.append(hint);paint();
      }
      function pick(point,extend=false){
        if(!point)return;
        const points=candidates();
        cursor=Math.max(0,points.findIndex(p=>p[0]===point[0]&&p[1]===point[1]));
        if(base&&extend){extending=false;place(Math.min(base[0],point[0]),Math.max(base[1],point[1]),true);}
        else{extending=false;place(...point);}
      }
      line.addEventListener("click",e=>{
        if(!mode){choice.textContent="Choisis d’abord un signe DIV.";return;}
        const sel=getSelection();
        if(sel && !sel.isCollapsed && sel.rangeCount && line.contains(sel.anchorNode) && line.contains(sel.focusNode)){
          const r=sel.getRangeAt(0),before=r.cloneRange();before.selectNodeContents(line);before.setEnd(r.startContainer,r.startOffset);
          const a=before.toString().length,b=a+r.toString().length;
          if(b>a){sel.removeAllRanges();place(a,b);return;}
        }
        pick(hit(e.clientX,e.clientY),extending||e.shiftKey);
      });
      line.addEventListener("keydown",e=>{
        if(e.key==="Escape"){close();return;}
        if(!["ArrowLeft","ArrowRight","Home","End","Enter"," "].includes(e.key))return;
        if(!mode){choice.textContent="Choisis d’abord un signe DIV.";return;}
        e.preventDefault();
        const points=candidates();if(!points.length)return;
        const at=e.key==="Home"?0:e.key==="End"?points.length-1:Math.max(0,Math.min(points.length-1,cursor+(e.key==="ArrowLeft"?-1:e.key==="ArrowRight"?1:0)));
        pick(points[at],extending||e.shiftKey);
        if(["Enter"," "].includes(e.key)) (editor.querySelector("textarea")||editor.querySelector("button"))?.focus();
      });
      editor.addEventListener("keydown",e=>{if(e.key==="Escape"){e.preventDefault();close();line.focus({preventScroll:true});}});
      item.append(assessment,layout,editor,notesList,unchanged,feedback);list.append(item);
      return {id,snapshot,item,assessment,model,feedback,close,progress,confirmed:()=>confirmed,notes:()=>notes,margin:()=>marginNotes};
    });
    const check=button("Vérifier la série",()=>{
      let count=0,pending=0;
      states.forEach(({id,snapshot,item,assessment,model,feedback,close,progress,confirmed,notes,margin},n)=>{
        close();
        const placed=notes();
        const hasSigns=Boolean(placed.length||margin().length);
        const unanswered=!hasSigns&&!confirmed();
        if(unanswered&&!progress.hintUsed){
          progress.hintUsed=true;pending++;item.dataset.result="pending";
          assessment.textContent="À essayer";assessment.hidden=false;
          feedback.replaceChildren(el("strong","Un indice"),el("p",hints[data.slug]),
            el("p","Certaines phrases sont déjà justes. Fais une tentative. Si tu vérifies encore sans rien ajouter, tu verras le corrigé."));
          feedback.hidden=false;
          tracking?.assess(id,snapshot(),{hint:true,attempt:false});
          if(tracking){tracking.get(id).feedback=[...feedback.children].map(n=>n.textContent);tracking.answer(id,tracking.get(id).answer||'Aucune annotation.');}
          return;
        }
        // Compare the covered characters, allowing grouped case changes and
        // styling word by word. Keep one margin report per sign actually placed.
        const remaining=placed.flatMap(note=>units(note,model.text));
        let matched=0;
        for(const expected of model.marks){
          let complete=true;
          for(const unit of units(expected,model.text)){
            const found=remaining.findIndex(note=>match(unit,note,model.text));
            if(found!==-1)remaining.splice(found,1);
            else complete=false;
          }
          if(complete)matched++;
        }
        const textOK=matched===model.marks.length&&remaining.length===0;
        const entries=margin(), inOrder=[...placed].sort((a,b)=>a.a-b.a||a.b-b.b);
        const marginOK=entries.length===inOrder.length && inOrder.every((note,i)=>
          entries[i]?.kind===note.kind && norm(entries[i].payload||"")===norm(note.payload||""));
        const ok=textOK&&marginOK&&!unanswered;if(ok)count++;
        item.dataset.result=unanswered?"pending":ok?"correct":"wrong";
        assessment.textContent=unanswered?"Non évaluée":ok?"Réponse juste":"À revoir";assessment.hidden=false;
        const label=el("strong",unanswered?"Corrigé, phrase non évaluée.":ok?model.marks.length?"Bien corrigé.":"Bien vu : rien à changer.":"À revoir.");
        const solution=el("p",undefined,"cs-preserve");
        show(solution,model.fixed,model.fixedStyles);
        feedback.replaceChildren(label);
        if(!textOK)feedback.append(el("p",`Signes bien placés : ${matched} sur ${model.marks.length}.${remaining.length?" Vérifie les signes en trop ou mal placés.":""}`));
        if(!marginOK)feedback.append(el("p","Vérifie le report en marge : reprends les signes du texte dans l’ordre, de gauche à droite."));
        feedback.append(solution);
        if(model.marks.length){
          const solutionSigns=el("div",undefined,"cs-solution-signs");
          for(const m of model.marks){
            const mark=el("span");mark.append(glyph(m.kind),document.createTextNode(bank[m.kind].label));
            const segment=model.text.slice(m.a,m.b);
            if(segment.trim())mark.append(document.createTextNode(` : « ${segment} »`));
            if(m.payload)mark.append(document.createTextNode(` → « ${m.payload} »`));
            solutionSigns.append(mark);
          }
          feedback.append(solutionSigns);
        }
        const refs=ruleReferences(rows[n]);
        if(refs.children.length)feedback.append(refs);
        if(!ok&&!model.marks.length)feedback.append(el("p","La phrase de départ était déjà juste."));
        feedback.hidden=false;
        tracking?.assess(id,snapshot(),{ok,unanswered,attempt:!unanswered,detail:!textOK?'Signes dans le texte à revoir.':!marginOK?'Report en marge à revoir.':'Texte et marge justes.'});
        if(tracking){tracking.get(id).feedback=[...feedback.children].map(n=>n.textContent);tracking.answer(id,tracking.get(id).answer||'Aucune annotation (phrase laissée telle quelle).');}
      });
      status.textContent=`${count} phrases justes sur ${rows.length}. ${pending?`${pending} phrases ont un indice sans leur réponse. `:""}Les phrases à revoir sont indiquées en rouge. Le corrigé apparaît sous les phrases évaluées.`;
      status.focus();
    });
    const footer=el("div",undefined,"rp-btns cs-actions");
    footer.append(check,button("Recommencer cette série",()=>{
      if(tracking)states.forEach(state=>tracking.edit(state.id,{notes:[],marginNotes:[],hintUsed:false}));
      openLot(index);
    }));
    if(i+1<data.series.length)footer.append(button("Série suivante",()=>openLot(index+1)));
    status.textContent="";
    workspace.append(palette,list,footer);
    host.replaceChildren(heading,tray,choice,workspace);
    let activeQuestion=0,positionFrame=0,offsetY=0,scrollRequested=false,activated=false;
    function positionPalette(){
      positionFrame=0;
      const area=workspace.getBoundingClientRect(),height=innerHeight,pad=10;
      if(area.bottom<=0||area.top>=height){offsetY=0;palette.style.transform="";scrollRequested=false;return;}
      if(scrollRequested&&!activated){
        let closest=Infinity;
        states.forEach((state,n)=>{
          const box=state.item.getBoundingClientRect();
          if(box.bottom<=pad||box.top>=height-pad)return;
          const center=(Math.max(pad,box.top)+Math.min(height-pad,box.bottom))/2;
          const distance=Math.abs(center-height/2);
          if(distance<closest){closest=distance;activeQuestion=n;}
        });
      }
      scrollRequested=false;activated=false;
      context.textContent=`Phrase ${activeQuestion+1}`;palette.dataset.activeQuestion=String(activeQuestion+1);
      if(compact.matches){offsetY=0;palette.style.transform="";return;}
      const question=states[activeQuestion].item.getBoundingClientRect();
      const paletteBox=palette.getBoundingClientRect(),baseTop=paletteBox.top-offsetY;
      const minTop=Math.max(pad,area.top),maxTop=Math.min(height-pad,area.bottom)-paletteBox.height;
      if(maxTop<minTop){offsetY=0;palette.style.transform="";return;}
      const center=(Math.max(pad,question.top)+Math.min(height-pad,question.bottom))/2;
      const target=Math.max(minTop,Math.min(maxTop,center-paletteBox.height/2));
      offsetY=target-baseTop;palette.style.transform=`translateY(${offsetY}px)`;
    }
    function queuePosition(scroll=false){
      scrollRequested=scrollRequested||scroll;
      if(!positionFrame)positionFrame=requestAnimationFrame(positionPalette);
    }
    function activateQuestion(event){
      const n=states.findIndex(state=>state.item.contains(event.target));
      if(n<0)return;
      activeQuestion=n;activated=true;queuePosition();
    }
    list.addEventListener("pointerdown",activateQuestion);
    list.addEventListener("focusin",activateQuestion);
    list.addEventListener("pointerover",event=>{
      if(event.pointerType==="mouse"&&event.target.closest(".cs-sentence"))activateQuestion(event);
    });
    const onScroll=()=>queuePosition(true),onResize=()=>queuePosition();
    addEventListener("scroll",onScroll,{passive:true});addEventListener("resize",onResize);
    const layoutObserver=typeof ResizeObserver==="function"?new ResizeObserver(()=>queuePosition()):null;
    layoutObserver?.observe(workspace);layoutObserver?.observe(palette);
    const cleanOrientation=paletteCleanup;
    paletteCleanup=()=>{
      cleanOrientation();removeEventListener("scroll",onScroll);removeEventListener("resize",onResize);
      layoutObserver?.disconnect();cancelAnimationFrame(positionFrame);
    };
    queuePosition(true);
    if(focus)heading.focus();
  }
  if(tracking) data.series.forEach(([title,rows],lot)=>rows.forEach((row,n)=>{
    const model=material(row),why=row.parts.filter(p=>p.start!==0).map(p=>data.rules[p.rule][2]).join(' ');
    tracking.register(questionId(lot,n),`Série ${lot+1} · ${title}`,`Question ${n+1}. ${model.text}`,model.fixed,why,row);
  }));
  data.series.forEach((_,i)=>controls.append(button(`Série ${i+1}`,()=>openLot(i))));
  openLot(tracking?.position("series")<data.series.length?tracking.position("series"):0,false);
})();
