(() => {
  "use strict";
  const root = document.getElementById("series");
  const data = JSON.parse(document.getElementById("series-data").textContent);
  const host = root.querySelector(".cs-host");
  const status = root.querySelector(".cs-status");
  const controls = root.querySelector(".cs-lots");
  let index = 0;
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
  function partIsShort(part) {
    return part.choices.every(choice => choice.length <= 18 && !choice.includes("⏎"));
  }
  function form(part, choice, emphatic = false) {
    const italic = part.italic_choices?.[choice] ?? part.italic;
    return el(italic ? "em" : emphatic ? "strong" : "span", part.choices[choice], part.choice_labels ? "cs-preserve" : undefined);
  }
  function sentence(dest, row, part) {
    const pieces = row.text.split(/(\{\d+\})/);
    pieces.forEach((fragment, i) => {
      if (i % 2 === 0) { dest.append(document.createTextNode(fragment)); return; }
      const node = part(Number(fragment.slice(1, -1)));
      const mark = pieces[i+1]?.match(/^[.,;:!?]+/)?.[0];
      if (!mark || !node.classList.contains("cs-token")) { dest.append(node); return; }
      // Keep sentence punctuation with an interactive form, even when a long button wraps.
      pieces[i+1] = pieces[i+1].slice(mark.length);
      const group = el("span", undefined, "cs-token-end");
      group.append(node, document.createTextNode(mark));
      dest.append(group);
    });
  }
  function openLot(i, focus = true) {
    index = i;
    const [title, rows] = data.series[i];
    [...controls.children].forEach((b,j) => b.setAttribute("aria-pressed", String(j === i)));
    const heading = el("h4", `Série ${i+1} · ${title}`);
    heading.tabIndex = -1;
    const list = el("ol", undefined, "cs-lines");
    const states = rows.map((row, rowIndex) => {
      const state = row.parts.map(p => p.start);
      const item = el("li");
      const line = el("p", undefined, "cs-sentence");
      const options = el("fieldset", undefined, "cs-options");
      options.hidden = true;
      let open = -1;
      const fields = [];
      const feedback = el("div", undefined, "cs-feedback");
      feedback.hidden = true;
      sentence(line, row, p => {
        const b = button("", () => {
          const prev = open;
          fields.forEach(e => e.setAttribute("aria-expanded", "false"));
          if (prev === p) { options.hidden = true; open = -1; return; }
          open = p;
          b.setAttribute("aria-expanded", "true");
          options.replaceChildren(el("legend", `Choisis la graphie pour « ${b.textContent} ».`));
          const part = row.parts[p];
          const choice = (rowIndex+p+i)%2 ? [0,1] : [1,0];
          for (const k of choice) {
            const c = button(part.choices[k], () => {
              state[p] = k;
              b.replaceChildren(form(part,k));
              b.setAttribute("aria-expanded","false");
              options.hidden = true;
              open = -1;
              b.focus({preventScroll:true});
            });
            c.dataset.seriesChoice = String(k);
            if (part.italic || part.italic_choices || part.choice_labels) c.replaceChildren(form(part,k));
            if (part.choice_labels?.[k]) c.append(el("span", part.choice_labels[k], "cs-choice-label"));
            c.setAttribute("aria-pressed", String(state[p] === k));
            options.append(c);
          }
          options.hidden = false;
          options.querySelector("button").focus({preventScroll:true});
        });
        b.append(form(row.parts[p],state[p]));
        b.classList.add("cs-token");
        if (partIsShort(row.parts[p])) b.classList.add("cs-token-short");
        b.setAttribute("aria-expanded","false");
        fields.push(b);
        return b;
      });
      options.addEventListener("keydown", e => {
        if (e.key !== "Escape" || open < 0) return;
        e.preventDefault();
        const b = fields[open];
        options.hidden = true;
        b.setAttribute("aria-expanded","false");
        open = -1;
        b.focus({preventScroll:true});
      });
      item.append(line, options, feedback);
      list.append(item);
      return {state, fields, options, feedback};
    });
    const check = button("Vérifier la série", () => {
      let correct = 0;
      rows.forEach((row,n) => {
        const {state, fields, options, feedback} = states[n];
        const result = state.every(v => v === 0);
        const initiallyWrong = row.parts.some(p => p.start === 1);
        if (result) correct++;
        fields.forEach(b => { b.disabled = true; b.setAttribute("aria-expanded","false"); });
        options.hidden = true;
        const label = el("strong", result ? initiallyWrong ? "Bien corrigé." : "Bien vu : rien à changer." : "À revoir.");
        const fixed = el("p");
        sentence(fixed, row, pos => form(row.parts[pos], 0, row.parts[pos].start === 1 || state[pos] !== 0));
        feedback.replaceChildren(label, fixed);
        const notes = el("ul");
        row.parts.forEach((part,pos) => {
          if (part.start === 0 && state[pos] === 0) return;
          const [number, page, why] = data.rules[part.rule];
          const detail = el("li");
          const label = state[pos] === 0 ? "Bien corrigé" : "À revoir";
          const previous = state[pos] === 0 ? part.start : state[pos];
          const comparison = el("strong", label+" · ");
          function mention(i) {
            comparison.append(form(part,i));
            if (part.choice_labels?.[i]) comparison.append(document.createTextNode(" ("+part.choice_labels[i]+")"));
          }
          if (part.italic_choices && part.choices[0] === part.choices[1] && part.choice_labels) {
            comparison.append(form(part,0), document.createTextNode(" ("+part.choice_labels[previous]+" → "+part.choice_labels[0]+")"));
          } else {
            mention(previous);
            comparison.append(document.createTextNode(" → "));
            mention(0);
          }
          detail.append(comparison, document.createTextNode(" : "+why+" "));
          const report = number === "report";
          const link = el("a", report ? "Signes de report sur le site" : `Règle ${number} du site`);
          link.href = report ? "#report" : "#regle-"+number;
          detail.append(el("span", page ? `Modulo, p. ${page} · ` : "Convention DIV · "), link);
          notes.append(detail);
        });
        if (notes.children.length) feedback.append(notes);
        feedback.hidden = false;
      });
      status.textContent = `${correct} phrases justes sur 10. Le corrigé se trouve sous chaque phrase.`;
      check.disabled = true;
      status.focus({preventScroll:false});
    });
    const actions = el("div",undefined,"rp-btns cs-actions");
    actions.append(check,button("Recommencer cette série", () => openLot(index)));
    if (i+1 < data.series.length) actions.append(button("Série suivante", () => openLot(index+1)));
    status.textContent = "";
    host.replaceChildren(heading, list, actions);
    if (focus) heading.focus();
  }
  data.series.forEach((_,j) => controls.append(button(`Série ${j+1}`, () => openLot(j))));
  openLot(0, false);
})();
