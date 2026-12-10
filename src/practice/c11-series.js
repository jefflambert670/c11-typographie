(() => {
  "use strict";
  const root = document.getElementById("series");
  if (!root) return;
  const data = JSON.parse(document.getElementById("series-data").textContent);
  const {nearest, overlay, geometry} = window.C11Annotation;
  const host = root.querySelector(".cs-host");
  const status = root.querySelector(".cs-status");
  const controls = root.querySelector(".cs-lots");
  let observer, index = 0;
  const spaceSigns = new Map([[" ","·"],[" ","◦"],[" ","˙"],[" ","□"]]);
  const el = (tag, text, cls) => {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    if (cls) node.className = cls;
    return node;
  };
  function button(label, action) {
    const b = el("button", label, "rp-btn");
    b.type = "button";
    b.addEventListener("click", action);
    return b;
  }
  const italic = (part, i) => Boolean(part.italic_choices?.[i] ?? part.italic);
  function material(row, fixed = false) {
    const spans = [];
    let word = "";
    const pieces = row.text.split(/(\{\d+\})/);
    for (let k = 0; k < pieces.length; k++) {
      if (!(k%2)) { word += pieces[k]; continue; }
      const part = row.parts[Number(pieces[k].slice(1,-1))];
      const choice = fixed ? 0 : part.start;
      const form = part.choices[choice];
      spans.push({a:word.length,b:word.length+form.length,italic:italic(part,choice),part});
      word += form;
    }
    return {text:word,spans};
  }
  const fonts = ({text,spans}) => Array.from({length:text.length}, (_,i) => spans.some(s=>s.italic && i>=s.a && i<s.b));
  function show(dest, text, styles) {
    for (let from=0;from<text.length;) {
      const style = styles[from];
      let to=from+1;
      while (to<text.length && styles[to]===style) to++;
      const content = text.slice(from,to);
      if (style) dest.append(el("em",content)); else dest.append(document.createTextNode(content));
      from=to;
    }
  }
  function comparison(part, i) {
    const wrap = el("span");
    wrap.append(el(italic(part,i) ? "em" : "span",part.choices[i],"cs-preserve"));
    if (part.choice_labels?.[i]) wrap.append(document.createTextNode(` (${part.choice_labels[i]})`));
    return wrap;
  }
  // Spaces that describe width/no-break must match exactly in the spacing exercises.
  // Elsewhere allow width variants only where the rule is not judging that distinction.
  function grade(material, notes, fixed) {
    const initial = fonts(material), expected = fonts(fixed);
    let actual = "", styles = [], at = 0;
    const append = (str, bits) => { actual += str; styles.push(...bits); };
    for (const mark of [...notes].sort((a,b)=>a.a-b.a)) {
      append(material.text.slice(at,mark.a),initial.slice(at,mark.a));
      append(mark.text,mark.format === undefined
        ? (mark.text===material.text.slice(mark.a,mark.b)
          ? initial.slice(mark.a,mark.b) : Array(mark.text.length).fill(initial[mark.a] || false))
        : Array(mark.text.length).fill(mark.format));
      at=mark.b;
    }
    append(material.text.slice(at),initial.slice(at));
    const norm = s => {
      s=s.normalize("NFC").replace(/'/g,"’");
      if (data.slug==="coupures") s=s.replace(/[ \u00a0\u202f]*⏎[ \u00a0\u202f]*/g," ⏎ ");
      if (data.slug==="nombres" || data.slug==="abreviations") s=s.replace(/[\u00a0\u202f]/g," ");
      return s;
    };
    return norm(actual)===norm(fixed.text) && (data.slug!=="italiques" ||
      styles.length===expected.length && styles.every((style,i)=>/\s/u.test(actual[i]) || style===expected[i]));
  }

  function openLot(i, focus = true) {
    observer?.disconnect();
    observer = typeof ResizeObserver === "function" ? new ResizeObserver(entries => {
      for (const entry of entries) entry.target.paint?.();
    }) : null;
    index = i;
    const [title, rows] = data.series[i];
    [...controls.children].forEach((b,j) => b.setAttribute("aria-pressed", String(j === i)));
    const heading = el("h4", `Série ${i+1} · ${title}`);
    heading.tabIndex = -1;
    const list = el("ol", undefined, "cs-lines");
    let activeClose, showSpaces=false;
    const states = rows.map((row, rowIndex) => {
      const initial = material(row), fixed = material(row,true), {text} = initial;
      const initialStyles = fonts(initial);
      // Each word and each whitespace run gets the same invisible treatment.
      const units = [...text.matchAll(/[\p{L}\p{M}\p{N}]+(?:[’'‑-][\p{L}\p{M}\p{N}]+)*|\s+|[^\s]/gu)].map(m=>[m.index,m.index+m[0].length]);
      const item = el("li");
      const paper = el("div",undefined,"cs-paper");
      const line = el("p",undefined,"cs-sentence");
      line.tabIndex = 0;
      line.setAttribute("aria-label",`Phrase ${rowIndex+1} : ${text}`);
      line.setAttribute("aria-describedby","cs-keys");
      show(line,text,initialStyles);
      const layer=el("div",undefined,"cs-layer");
      layer.setAttribute("aria-hidden","true");
      paper.append(line,layer);
      const editor = el("div",undefined,"cs-editor");
      editor.hidden = true;
      editor.addEventListener("keydown",e=>{if(e.key==="Escape"){e.preventDefault();close();line.focus({preventScroll:true});}});
      const feedback = el("div",undefined,"cs-feedback");
      feedback.hidden = true;
      const marks = el("div",undefined,"cs-marks rp-btns");
      let notes=[], cursor=0, selected, base, extending=false;
      function paint() {
        layer.replaceChildren();
        if (showSpaces) {
          const box=layer.getBoundingClientRect();
          for (let j=0;j<text.length;j++) {
            const sign=spaceSigns.get(text[j]);
            if (!sign) continue;
            const rect=geometry(line,j,j+1)[0];
            if (!rect || rect.width<.1) continue;
            const dot=el("span",sign,"cs-space-symbol");
            Object.assign(dot.style,{left:`${rect.left+rect.width/2-box.left}px`,top:`${rect.top+rect.height*.58-box.top}px`});
            layer.append(dot);
          }
        }
        for (const note of notes) overlay(line,layer,note.a,note.b,"cs-annotation");
        if (selected) overlay(line,layer,...selected,"cs-selection");
      }
      paper.paint=paint;
      observer?.observe(paper);
      function close() {
        selected=base=undefined;extending=false;editor.hidden=true;paint();
        if (activeClose===close) activeClose=null;
      }
      function renderMarks() {
        marks.replaceChildren(...notes.map((note,k)=>{
          const original=text.slice(note.a,note.b);
          const brief=value=>value ? (/^\s+$/u.test(value)
            ? [...value].map(c=>({" ":"sécable"," ":"insécable"," ":"fine insécable"," ":"demi-cadratin"}[c]||"saut de ligne")).join(" + ")
            : `« ${value} »`) : "supprimer";
          const entry=el("div",undefined,"cs-mark-entry");
          const proposed=note.format===undefined ? `${brief(original)} → ${brief(note.text)}` :
            `${brief(original)} → ${note.format?"italique":"romain"}`;
          entry.append(el("span",`${k+1}. ${proposed}`,"cs-preserve"),
            button(`Retirer l’annotation ${k+1}`,()=>{
              notes=notes.filter(n=>n!==note);feedback.hidden=true;renderMarks();paint();
              (marks.querySelector("button") || line).focus();
            }));
          return entry;
        }));
      }
      function select(a,b,preserveBase=false) {
        if (activeClose && activeClose!==close) activeClose();
        activeClose=close;
        if (!preserveBase) base=[a,b];
        selected=[a,b];
        editor.hidden=false;
        const original=text.slice(a,b);
        const caption=/^\s+$/u.test(original) ? "Blanc sélectionné" : `Passage : « ${original} »`;
        const label=el("label",caption);
        const field=el("textarea");
        field.rows=2;
        field.value=original;
        field.spellcheck=false;
        field.setAttribute("autocapitalize","off");
        field.setAttribute("autocorrect","off");
        field.setAttribute("autocomplete","off");
        field.setAttribute("aria-label","Texte de remplacement");
        const tools=el("div",undefined,"rp-btns cs-edit-actions");
        const end=button(extending?"Touche la fin du passage":"Étendre la sélection",()=>{
          extending=true;end.textContent="Touche la fin du passage";line.focus({preventScroll:true});
        });
        const hint=el("p",undefined,"cs-editor-note");
        hint.setAttribute("role","status");
        function save(replacement,format) {
          if (replacement===original && (format===undefined || initialStyles.slice(a,b).every(s=>s===format))) {
            hint.textContent="Rien n’a changé. Modifie le passage ou annule.";return;
          }
          notes=notes.filter(n=>n.b<=a || n.a>=b);
          notes.push({a,b,text:replacement,format});
          feedback.hidden=true;
          status.textContent="";
          renderMarks();close();line.focus({preventScroll:true});
        }
        function insert(text) {
          const start=field.selectionStart,end=field.selectionEnd;
          field.setRangeText(text,start,end,"end");field.focus();
        }
        tools.append(end,button("Annuler",()=>{close();line.focus({preventScroll:true});}));
        editor.replaceChildren(label,tools);
        if (data.slug==="italiques") {
          tools.append(button("Mettre en italique",()=>save(original,true)),button("Mettre en romain",()=>save(original,false)));
        } else {
          label.append(field);
          tools.append(button("Annoter",()=>save(field.value)));
          const special=el("details",undefined,"cs-special");
          special.append(el("summary","Caractères spéciaux"));
          const keys=el("div",undefined,"rp-btns");
          const characters=[
            ["Espace insécable"," "],["Espace fine insécable"," "],
            ...(data.slug==="adressage"?[["Demi-cadratin"," "]]:[]),
            ...(data.slug==="coupures"?[["Fin de ligne (⏎)"," ⏎ "]]:[]),
            ...(["nombres","abreviations","adressage"].includes(data.slug)?
              [["ᵉ","ᵉ"],["ᵉʳ","ᵉʳ"],["ʳᵉ","ʳᵉ"],["ᵒ","ᵒ"],["ˢ","ˢ"],["°","°"]]:[])
          ];
          for (const [name,value] of characters) keys.append(button(name,()=>insert(value)));
          special.append(keys);
          editor.append(special);
        }
        editor.append(hint);
        paint();
      }
      function pick(unit, extend) {
        if (!unit) return;
        cursor=units.indexOf(unit);
        if (base && extend) {
          extending=false;
          select(Math.min(base[0],unit[0]),Math.max(base[1],unit[1]),true);
        } else {
          extending=false;select(...unit);
        }
      }
      line.addEventListener("click", e => {
        const sel=window.getSelection();
        if (sel && !sel.isCollapsed && sel.rangeCount && line.contains(sel.anchorNode) && line.contains(sel.focusNode)) {
          const range=sel.getRangeAt(0);
          const before=range.cloneRange();
          before.selectNodeContents(line);
          before.setEnd(range.startContainer,range.startOffset);
          const a=before.toString().length;
          const b=a+range.toString().length;
          if (b>a) {sel.removeAllRanges();select(a,b);return;}
        }
        pick(nearest(line,units,e.clientX,e.clientY),extending||e.shiftKey);
      });
      line.addEventListener("keydown",e=>{
        const arrows=["ArrowLeft","ArrowRight","Home","End"];
        if (e.key==="Escape") {close();return;}
        if (!arrows.includes(e.key) && !["Enter"," "].includes(e.key)) return;
        e.preventDefault();
        const delta=e.key==="ArrowLeft"?-1:e.key==="ArrowRight"?1:0;
        const next=e.key==="Home"?0:e.key==="End"?units.length-1:Math.max(0,Math.min(units.length-1,cursor+delta));
        pick(units[next],extending||e.shiftKey);
        if (["Enter"," "].includes(e.key)) editor.querySelector("textarea,button")?.focus();
      });
      item.append(paper,editor,marks,feedback);
      list.append(item);
      return {initial,fixed,feedback,close,notes:()=>notes};
    });
    const check = button("Vérifier la série", () => {
      let correct=0;
      states.forEach(({initial,fixed,feedback,close,notes})=>{
        close();
        const marks=notes();
        const applicable=initial.spans.filter(({part})=>part.start!==0);
        const ok=grade(initial,marks,fixed);
        if (ok) correct++;
        const label=el("strong",ok ? applicable.length ? "Bien corrigé." : "Bien vu : rien à changer." : "À revoir.");
        const solution=el("p",undefined,"cs-preserve");
        show(solution,fixed.text,fonts(fixed));
        feedback.replaceChildren(label,solution);
        const relevant=initial.spans.filter(({a,b,part})=>part.start!==0 || marks.some(n=>n.a<b && n.b>a && !applicable.some(p=>p.a<n.b && p.b>n.a)));
        const refs=el("ul");
        for (const {part} of relevant) {
          const [number,page,why]=data.rules[part.rule];
          const detail=el("li");
          if (part.start!==0) detail.append(comparison(part,part.start),document.createTextNode(" → "));
          detail.append(comparison(part,0),document.createTextNode(" : "+why+" "));
          const link=el("a",number==="report"?"Signes de report sur le site":`Règle ${number} du site`);
          link.href=number==="report"?"#report":"#regle-"+number;
          detail.append(el("span",page?`Modulo, p. ${page} · `:"Convention DIV · "),link);
          refs.append(detail);
        }
        if (relevant.length) feedback.append(refs);
        if (!ok && !applicable.length) feedback.append(el("p","La phrase de départ était déjà juste."));
        feedback.hidden=false;
      });
      status.textContent=`${correct} phrases justes sur ${rows.length}. Le corrigé se trouve sous chaque phrase.`;
      status.focus();
    });
    const actions=el("div",undefined,"rp-btns cs-actions");
    actions.append(check,button("Recommencer cette série",()=>openLot(index)));
    if (i+1<data.series.length) actions.append(button("Série suivante",()=>openLot(index+1)));
    status.textContent="";
    host.replaceChildren(heading,list,actions);
    if (focus) heading.focus();
  }
  data.series.forEach((_,i)=>controls.append(button(`Série ${i+1}`,()=>openLot(i))));
  openLot(0,false);
})();
