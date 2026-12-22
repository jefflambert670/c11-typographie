(() => {
  "use strict";
  const tracking=window.C11Progress;
  const data = JSON.parse(document.getElementById("rp-data").textContent);
  const el = (tag, cls, text) => {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  };
  function control(label, fn, cls = "rp-btn") {
    const b = el("button", cls, label);
    b.type = "button";
    b.addEventListener("click", fn);
    return b;
  }
  function steps(...items) {
    const list = el("ol", "c11-instructions");
    for (const item of items) list.append(el("li", "", item));
    return list;
  }
  function result() {
    const n = el("div", "rp-result");
    n.setAttribute("role", "status");
    return n;
  }
  function output(node, message, lines = [], ok) {
    if(ok===undefined)delete node.dataset.result;
    else node.dataset.result=ok?"correct":"wrong";
    node.replaceChildren(el("p", "", message));
    if (lines.length) {
      const list = el("ol");
      for (const text of lines) {
        const item=el("li", "", text);
        if(/^(À revoir|Juste|Indice)/u.test(text))item.dataset.result=text.startsWith("Indice")?"pending":text.startsWith("À revoir")?"wrong":"correct";
        list.append(item);
      }
      node.append(list);
    }
  }
  function jumpToRule() {
    if (!/^#(?:regle-\d+|report)$/.test(location.hash)) return;
    const target = document.getElementById(location.hash.slice(1));
    const group = document.getElementById("detail");
    if (!target || !group.contains(target)) return;
    group.open = true;
    target.open = true;
    requestAnimationFrame(() => {
      target.querySelector("summary").focus({preventScroll: true});
      target.scrollIntoView({block: "start"});
    });
  }
  window.addEventListener("hashchange", jumpToRule);
  document.querySelectorAll('a[href^="#regle-"],a[href="#report"]').forEach(a => {
    a.addEventListener("click", () => { if (location.hash === a.hash) jumpToRule(); });
  });
  document.querySelectorAll("[data-rp-back]").forEach(a => a.addEventListener("click", () => {
    a.closest(".rp-rule").open = false;
    document.getElementById("detail").open = false;
    requestAnimationFrame(() => document.getElementById(a.hash.slice(1))?.querySelector("a")?.focus({preventScroll: true}));
  }));
  jumpToRule();

  function cards(host, questions) {
    const group=host.id==='rp-base'?'L’essentiel, choix de réponses':'Pour aller plus loin';
    questions.forEach((q,n)=>tracking?.register(`${host.id}-${n+1}`,group,`Question ${n+1}. ${q[0]}`,q[1][q[2]],q[3],q));
    let index = Math.min(tracking?.position(host.id)||0,questions.length-1);
    function show(focus = false) {
      const [prompt, options, correct, why] = questions[index];
      const id=`${host.id}-${index+1}`,record=tracking?.get(id);
      const question = el("p", "rp-question", prompt);
      question.tabIndex = -1;
      const choices = el("div", "rp-btns rp-options");
      const actions = el("div", "rp-btns");
      const note = result();
      const next = control(index === questions.length - 1 ? "Reprendre" : "Exemple suivant", () => {
        index = (index + 1) % questions.length;
        tracking?.position(host.id,index);
        show(true);
      });
      next.disabled = true;
      const buttons = options.map((value, i) => {
        const b = control(value, () => {
          buttons.forEach((x, j) => x.setAttribute("aria-pressed", String(j === i)));
          buttons.forEach(x=>delete x.dataset.result);b.dataset.result=i===correct?"correct":"wrong";
          output(note, (i === correct ? "Oui. " : "Pas tout à fait. ") + why, [], i===correct);
          next.disabled = false;
          tracking?.assess(id,i,{ok:i===correct});tracking?.answer(id,options[i]);
        });
        b.setAttribute("aria-pressed", "false");
        return b;
      });
      if(record?.state!==null && record?.state!==undefined){
        const chosen=record.state;
        buttons[chosen]?.setAttribute('aria-pressed','true');
        if(buttons[chosen])buttons[chosen].dataset.result=chosen===correct?'correct':'wrong';
        output(note,(chosen===correct?'Oui. ':'Pas tout à fait. ')+why,[],chosen===correct);next.disabled=false;
      }
      choices.append(...buttons);
      actions.append(next);
      host.replaceChildren(el("p", "rp-counter", `Exemple ${index + 1} sur ${questions.length}`), question, choices, note, actions);
      if (focus) question.focus();
    }
    show();
  }
  cards(document.getElementById("rp-base"), data.base);
  cards(document.getElementById("rp-advanced"), data.advanced);
  const middle = document.getElementById("rp-middle");
  if (data.middle) {
    const {labels, rows} = data.middle;
    rows.forEach((row,n)=>tracking?.register(`middle-${n+1}`,'L’essentiel, associations',`Question ${n+1}. ${row[0]}`,labels[row[1]],row[2],row));
    const grid = el("div", "rp-match");
    const note = result();
    const selects = rows.map(([example],n) => {
      const label = el("label", "rp-match-row");
      label.append(el("span", "", example));
      const select = el("select", "rp-select");
      const empty = el("option", "", "Choisir…");
      empty.value = "";
      select.append(empty, ...labels.map((value, index) => {
        const option = el("option", "", value);
        option.value = String(index);
        return option;
      }));
      select.value=tracking?.get(`middle-${n+1}`).state??'';
      const record=tracking?.get(`middle-${n+1}`);
      if(record?.result && !record.dirty)label.dataset.result=record.result;
      select.addEventListener("change", () => {
        tracking?.edit(`middle-${n+1}`,select.value);
        tracking?.answer(`middle-${n+1}`,select.value===''?'Aucune réponse.':labels[Number(select.value)]);
        delete label.dataset.result;delete note.dataset.result;
        note.replaceChildren();
        check.disabled = !selects.every(n => n.value !== "");
      });
      label.append(select);
      grid.append(label);
      return select;
    });
    const check = control("Vérifier", () => {
      const evaluation = rows.map(([example, answer, why], i) => {
        const ok = selects[i].value === String(answer);
        selects[i].closest("label").dataset.result=ok?"correct":"wrong";
        tracking?.assess(`middle-${i+1}`,selects[i].value,{ok});
        tracking?.answer(`middle-${i+1}`,labels[Number(selects[i].value)]);
        return {ok, text: (ok ? "Juste." : "À revoir.") + " " + why};
      });
      output(note, evaluation.every(e=>e.ok) ? "Toutes les associations sont justes." : "Compare avec le corrigé.", evaluation.map(e=>e.text), evaluation.every(e=>e.ok));
    });
    check.disabled = !selects.every(n=>n.value!=="");
    const actions = el("div", "rp-btns");
    actions.append(check, control("Recommencer", () => {
      for (const [n,field] of selects.entries()) {field.value = "";delete field.closest("label").dataset.result;tracking?.edit(`middle-${n+1}`,"");tracking?.answer(`middle-${n+1}`,"Aucune réponse.");}
      delete note.dataset.result;
      check.disabled = true;
      note.replaceChildren();
      selects[0].focus();
    }));
    middle.append(steps("Choisis une réponse pour chaque exemple.", "Touche « Vérifier » à la fin."), grid, actions, note);
  } else {
    const {items, answer, why} = data.order;
    const orderId='order-1';tracking?.register(orderId,'L’ordre du bloc','Ordre de l’adresse',answer.map(i=>items[i]).join(' / '),why,data.order);
    const selected = [...(tracking?.get(orderId).state||[])];
    const choices = el("div", "rp-btns");
    const list = el("ol", "rp-order");
    const note = result();
    const commands = el("div", "rp-btns");
    const buttons = items.map((text, i) => control(text, () => {
      if (selected.includes(i)) return;
      selected.push(i);tracking?.edit(orderId,selected);
      refresh();
      const next = buttons.find(b => !b.disabled);
      if (next) next.focus(); else check.focus();
    }));
    const check = control("Vérifier", () => {
      const same = selected.length === answer.length && answer.every((n, i) => n === selected[i]);
      tracking?.assess(orderId,selected,{ok:same});
      output(note, same ? "Le bloc est dans le bon ordre. " + why : "À revoir. " + why, same ? [] : answer.map(i => items[i]), same);
    });
    function refresh() {
      list.replaceChildren(...selected.map(i => el("li", "", items[i])));
      buttons.forEach((b, i) => { b.disabled = selected.includes(i); });
      check.disabled = selected.length < items.length;
      note.replaceChildren();
    }
    choices.append(...buttons);
    commands.append(check, control("Recommencer", () => { selected.length = 0;tracking?.edit(orderId,selected); refresh(); buttons[0].focus(); }));
    middle.append(steps("Touche les lignes une à une dans le bon ordre.", "Touche « Vérifier »."), choices, list, commands, note);
    refresh();
  }

  const proof = document.getElementById("rp-proof");
  const progressConfig=document.getElementById("c11-progress-config");
  const requireDecision=progressConfig&&JSON.parse(progressConfig.textContent).slug==="nombres";
  const paper = el("div", "rp-paper");
  const head = el("div", "rp-row rp-head");
  head.append(el("span", "", "Texte"), el("span", "", "Marge"));
  paper.append(head);
  const signs = data.bank;
  const keys = Object.keys(signs);
  let mode = "";
  const models = [];
  const bar = el("div", "rp-btns");
  bar.setAttribute("role", "group");
  bar.setAttribute("aria-label", "Signes de correction DIV");
  const status = el("p", "rp-proof-status", "Choisis un signe pour commencer.");
  status.setAttribute("role", "status");
  const feedback = result();
  const save = (n, k) => { n.dataset.rpMode = k; };
  const bank = [...keys, "erase"].map(key => {
    const b = control(key === "erase" ? "Effacer" : signs[key].label, () => {
      mode = key;
      bank.forEach(btn => btn.setAttribute("aria-pressed", String(btn.dataset.rpMode === key)));
      status.textContent = key === "erase" ? "Touche une annotation à retirer." : signs[key].label + " : choisis où poser le signe.";
      models.forEach(m => drawCaret(m));
    });
    save(b, key);
    if (key !== "erase") b.insertAdjacentHTML("afterbegin", signs[key].marge);
    b.setAttribute("aria-pressed", "false");
    return b;
  });
  bar.append(...bank);
  function charBox(m, from, to) {
    const range = document.createRange();
    range.setStart(m.node, from);
    range.setEnd(m.node, to);
    return range.getBoundingClientRect();
  }
  const letters = /[\p{L}\p{N}]/u;
  function candidates(m, key) {
    if (key === "prev" || key === "next") return m.words;
    if (key === "cap" || key === "lower") return m.chars;
    return m.gaps;
  }
  function placeBox(m, point, key) {
    if (point.b > point.a) {
      const box = charBox(m, point.a, point.b);
      return {x: box.left, y: box.top, width: Math.max(box.width, 2), height: box.height};
    }
    const pos = point.a;
    if (key === "join" && /[\s\u00a0\u202f]/u.test(m.text[pos] ?? "x")) {
      const box = charBox(m, pos, pos + 1);
      return {x: box.left, y: box.top, width: box.width, height: box.height};
    }
    const back = pos === m.text.length;
    const box = charBox(m, back ? pos - 1 : pos, back ? pos : pos + 1);
    return {x: back ? box.right : box.left, y: box.top, width: 0, height: box.height};
  }
  function nearest(m, key, x, y) {
    const points = key === "erase" ? [...m.marks.values()].map(x => x.point) : candidates(m, key);
    let best = null, bestScore = Infinity;
    for (const point of points) {
      const b = placeBox(m, point, key);
      const dx = x < b.x ? b.x - x : Math.max(0, x - b.x - b.width);
      const dy = y < b.y ? b.y - y : Math.max(0, y - b.y - b.height);
      const score = dx + 3 * dy + (b.width ? Math.abs(b.x + b.width / 2 - x) * 0.01 : 0);
      if (score < bestScore) { best = point; bestScore = score; }
    }
    return best;
  }
  function drawCaret(m) {
    if (!m.caret) return;
    m.caret.remove();
    m.caret = null;
    if (document.activeElement !== m.body || !m.keyboard || !mode) return;
    const points = mode === "erase" ? [...m.marks.values()].map(x => x.point) : candidates(m, mode);
    const point = points.find(p => p.a === m.cursor) ?? points[0];
    if (!point) return;
    const box = placeBox(m, point, mode);
    const base = m.body.getBoundingClientRect();
    const caret = el("span", "rp-caret");
    caret.setAttribute("aria-hidden", "true");
    Object.assign(caret.style, {left:`${box.x-base.left}px`,top:`${box.y-base.top}px`,height:`${box.height}px`});
    m.caret = caret;
    m.body.append(caret);
  }
  function drawMarks(m) {
    m.body.querySelectorAll(".rp-mark").forEach(n => n.remove());
    const base = m.body.getBoundingClientRect();
    for (const {point, key} of m.marks.values()) {
      const box = placeBox(m, point, key);
      const n = el("span", "rp-mark");
      n.setAttribute("aria-hidden", "true");
      n.innerHTML = signs[key].texte;
      const isReport = key === "prev" || key === "next";
      const isInsert = n.querySelector(".c11-insert-sign") !== null;
      const em = isInsert ? parseFloat(getComputedStyle(m.body).fontSize) : 0;
      const width = isInsert ? .689 * em : isReport ? Math.max(14, box.width + 7) : key === "cap" ? Math.max(12, box.width) : key === "lower" ? 13 : 18;
      const left = isReport ? box.x-3 : key === "cap" ? box.x : box.x + box.width / 2 - width / 2;
      const h = isInsert ? 1.55 * em : isReport || key === "lower" ? box.height + 3 : key === "cap" ? 6 : 20;
      // The DIV insertion stroke starts near the top of its SVG, not at the baseline.
      // Align that tip with the top of the adjacent letter, as in the demonstration.
      const top = isInsert ? box.y - .10 * em : isReport || key === "lower" ? box.y-1 : key === "cap" ? box.y+box.height-1 : box.y+box.height-4;
      Object.assign(n.style,{left:`${left-base.left}px`,top:`${top-base.top}px`,width:`${width}px`,height:`${h}px`});
      m.body.append(n);
    }
  }
  function margin(m) {
    m.margin.replaceChildren();
    for (const key of m.side) m.margin.insertAdjacentHTML("beforeend", signs[key].marge);
    m.margin.setAttribute("aria-label", `Marge, ligne ${m.index+1}${m.side.size ? ": " + [...m.side].map(k => signs[k].label).join(", ") : ""}`);
  }
  function proofSnapshot(m){return {marks:[...m.marks],side:[...m.side],hintUsed:m.hintUsed,...(m.confirmed&&{confirmed:true})};}
  function updateDecision(m){
    if(!m.unchanged)return;
    const hasSigns=Boolean(m.marks.size||m.side.size);
    if(hasSigns)m.confirmed=false;
    m.unchanged.disabled=hasSigns;
    m.unchanged.setAttribute("aria-pressed",String(m.confirmed));
  }
  function saveProof(m){
    updateDecision(m);
    tracking?.edit(m.id,proofSnapshot(m));
    tracking?.answer(m.id,[...m.marks.values()].map(x=>`${signs[x.key].label} sur « ${m.text.slice(x.point.a,x.point.b)||'point d’insertion '+x.point.a} »`).join('; ')+`. Marge : ${[...m.side].map(k=>signs[k].label).join(', ')||'aucun report'}`);
  }
  function change(m, point) {
    if (!mode) { status.textContent = "Choisis d’abord un signe."; return; }
    if (!point) return;
    delete m.row.dataset.result;m.assessment.hidden=true;
    if (mode === "erase" || m.marks.get(point.a)?.key === mode) m.marks.delete(point.a);
    else m.marks.set(point.a, {point, key: mode});
    feedback.replaceChildren();
    drawMarks(m);
    drawCaret(m);saveProof(m);
  }
  data.proof.forEach((line, index) => {
    const id=`proof-${index+1}`;
    const record=tracking?.register(id,'Épreuve sans indices',`Ligne ${index+1}. ${line.text}`,line.key?`${signs[line.key].label}, position ${line.pos+1}, avec report en marge.`:'Aucun changement.',line.why,line);
    const row = el("div", "rp-row");
    const body = el("div", "rp-line");
    const label = document.createElement("span");
    label.className = "rp-text";
    const node = document.createTextNode(line.text);
    label.append(node);
    body.append(label);
    body.setAttribute("role", "group");
    body.setAttribute("aria-label", `Ligne ${index + 1} : ${line.text}`);
    body.tabIndex = 0;
    const m = {
      id,body,node,index,row,text:line.text,marks:new Map(),side:new Set(),cursor:0,caret:null,keyboard:false,hintUsed:false,
      gaps:Array.from({length:line.text.length+1},(_,a)=>({a,b:a})),
      chars:[...line.text].flatMap((c,a)=>letters.test(c)?[{a,b:a+1}]:[]),
      words:[...line.text.matchAll(/[\p{L}\p{N}]+(?:[’'-][\p{L}\p{N}]+)*\.?/gu)].map(w=>({a:w.index,b:w.index+w[0].length}))
    };
    m.assessment=el("span","rp-assessment");m.assessment.hidden=true;body.append(m.assessment);
    m.margin = control("", () => {
      if (!mode) { status.textContent = "Choisis d’abord un signe.";return; }
      delete m.row.dataset.result;m.assessment.hidden=true;
      if (mode === "erase") m.side.clear();
      else if (m.side.has(mode)) m.side.delete(mode);
      else m.side.add(mode);
      margin(m);saveProof(m);
      feedback.replaceChildren();
    }, "rp-margin");
    if(requireDecision){
      m.confirmed=Boolean(record?.state?.confirmed);
      m.unchanged=control("Rien à corriger",()=>{
        m.confirmed=!m.confirmed;
        delete m.row.dataset.result;m.assessment.hidden=true;
        feedback.replaceChildren();saveProof(m);
      });
      m.unchanged.setAttribute("aria-label",`Ligne ${index+1} : rien à corriger`);
      body.append(m.unchanged);
    }
    body.addEventListener("click", event => {
      if(event.target.closest("button"))return;
      m.keyboard = false;
      if (!mode) { status.textContent = "Choisis d’abord un signe."; return; }
      const point = nearest(m, mode, event.clientX, event.clientY);
      if (point) m.cursor = point.a;
      change(m, point);
    });
    body.addEventListener("keydown", event => {
      if(event.target.closest("button"))return;
      if (!["ArrowLeft","ArrowRight","Home","End","Enter"," "].includes(event.key)) return;
      if (!mode) { if (event.key === "Enter" || event.key === " ") status.textContent = "Choisis d’abord un signe."; return; }
      event.preventDefault();
      const points = mode === "erase" ? [...m.marks.values()].map(x => x.point).sort((a,b)=>a.a-b.a) : candidates(m, mode);
      if (!points.length) return;
      const old = points.findIndex(p=>p.a>=m.cursor);
      const from = old < 0 ? points.length - 1 : old;
      const offset = event.key==="Home" ? 0 : event.key==="End" ? points.length-1 :
        Math.max(0,Math.min(points.length-1,from+(event.key==="ArrowLeft"?-1:event.key==="ArrowRight"?1:0)));
      const point = points[offset];
      m.cursor=point.a;m.keyboard=true;
      if (event.key==="Enter" || event.key===" ") change(m, point);
      else {
        drawCaret(m);
        const context = point.b > point.a ? m.text.slice(point.a,point.b) : m.text[point.a] ?? "fin de ligne";
        status.textContent = `Ligne ${index+1}, ${point.b>point.a?"sur":"avant"} ${context === " " ? "l’espace" : context}.`;
      }
    });
    body.addEventListener("blur", () => { m.keyboard = false; drawCaret(m); });
    if(record?.state){m.marks=new Map(record.state.marks);m.side=new Set(record.state.side);m.hintUsed=record.state.hintUsed;}
    if(record?.result && !record.dirty){m.row.dataset.result=record.result;m.assessment.hidden=false;m.assessment.textContent=record.result==='pending'?'À essayer':record.result==='correct'?'Réponse juste':'À revoir';}
    margin(m);updateDecision(m);
    models.push(m);
    row.append(body,m.margin);
    paper.append(row);
  });
  const main = el("div","rp-btns");
  main.append(control("Vérifier mes annotations", () => {
    const anyAttempt=models.some(m=>m.marks.size||m.side.size);
    const rows = data.proof.map((line,i)=>{
      const m = models[i];
      const hasSigns=Boolean(m.marks.size||m.side.size);
      const unanswered=requireDecision&&!hasSigns&&!m.confirmed;
      if(!hasSigns&&(requireDecision?unanswered:line.key||!anyAttempt)&&!m.hintUsed){
        m.hintUsed=true;m.row.dataset.result="pending";
        tracking?.assess(m.id,proofSnapshot(m),{hint:true,attempt:false});
        m.assessment.textContent="À essayer";m.assessment.hidden=false;
        return {ok:false,pending:true,text:"Indice. Compare cette ligne avec les règles du mémo. Regarde les lettres, les espaces et la ponctuation. Certaines lignes sont déjà correctes. Vérifie encore sans rien ajouter pour voir le corrigé."};
      }
      const mark = !line.key ? !m.marks.size : m.marks.size === 1 && m.marks.get(line.pos)?.key === line.key;
      const marginOk = !line.key ? !m.side.size : m.side.size === 1 && m.side.has(line.key);
      const ok=mark&&marginOk&&!unanswered;
      tracking?.assess(m.id,proofSnapshot(m),{ok,unanswered,attempt:!unanswered&&(hasSigns||m.confirmed||!line.key),detail:!mark?'Signes dans le texte à revoir.':!marginOk?'Report en marge à revoir.':'Texte et marge justes.'});
      if(tracking&&!tracking.get(m.id).answer)tracking.answer(m.id,'Aucune annotation (ligne laissée telle quelle).');
      m.row.dataset.result=unanswered?"pending":ok?"correct":"wrong";
      m.assessment.textContent=unanswered?"Non évaluée":ok?"Réponse juste":"À revoir";m.assessment.hidden=false;
      return {ok, text:`${unanswered?"Corrigé, ligne non évaluée":ok?"Juste":"À revoir"}. ${line.why}${mark && !marginOk ? " Vérifie le signe en marge." : ""}`};
    });
    output(feedback, rows.every(x=>x.ok) ? "Toutes les annotations sont justes." : rows.some(x=>x.pending)?"Un indice pour les lignes sans tentative. Leur réponse n’est pas encore affichée.":"Voici le corrigé, une ligne à la fois.", rows.map(x=>x.text), rows.every(x=>x.ok));
    if(rows.every(x=>x.ok||x.pending)&&rows.some(x=>x.pending))feedback.dataset.result="pending";
  }), control("Recommencer", () => {
    for (const m of models) {
      m.marks.clear();m.side.clear();m.cursor=0;m.keyboard=false;
      m.hintUsed=false;m.confirmed=false;
      delete m.row.dataset.result;m.assessment.hidden=true;
      drawMarks(m);drawCaret(m);margin(m);saveProof(m);
    }
    mode="";bank.forEach(b=>b.setAttribute("aria-pressed","false"));
    status.textContent="Choisis un signe pour commencer.";
    output(feedback,"Épreuve remise à zéro.");
  }));
  proof.append(bar,status,paper,main,feedback);
  requestAnimationFrame(()=>models.forEach(m=>drawMarks(m)));
  if (typeof ResizeObserver==="function") new ResizeObserver(()=>models.forEach(m=>{drawMarks(m);drawCaret(m);})).observe(paper);
})();
