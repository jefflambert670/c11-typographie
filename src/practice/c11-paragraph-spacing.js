(() => {
  "use strict";
  const root = document.getElementById("espaces-justifies");
  if (!root) return;
  for (const card of root.querySelectorAll(".cps-card")) {
    const paper = card.querySelector(".cps-paper");
    const copy = card.querySelector(".cps-copy");
    const marks = card.querySelector(".cps-marks");
    const toggle = card.querySelector("[data-show-spaces]");
    const answer = card.querySelector(".cps-answer");
    const choices = [...card.querySelectorAll("[data-align]")];
    function paint() {
      marks.replaceChildren();
      if (toggle.getAttribute("aria-pressed") !== "true") return;
      // Overlay marks on the real spaces rather than replacing them with glyphs
      // that would change the justification and the line breaks we are teaching.
      const node = copy.firstChild;
      const value = node.data;
      const box = marks.getBoundingClientRect();
      const range = document.createRange();
      const layer = document.createDocumentFragment();
      for (let i = 0; i < value.length; i++) {
        if (value[i] !== " ") continue;
        range.setStart(node,i);
        range.setEnd(node,i+1);
        const rect = range.getBoundingClientRect();
        if (rect.width <= 1 || rect.right > box.right) continue;
        const dot = document.createElement("span");
        dot.className = "cps-dot";
        dot.textContent = "·";
        if (value[i-1] === " " || value[i+1] === " ") dot.dataset.double = "";
        dot.style.left = (rect.left + rect.width/2 - box.left) + "px";
        dot.style.top = (rect.top + rect.height*.63 - box.top) + "px";
        layer.append(dot);
      }
      marks.append(layer);
    }
    choices.forEach(button => button.addEventListener("click", () => {
      card.dataset.alignment = button.dataset.align;
      choices.forEach(x => x.setAttribute("aria-pressed",String(x===button)));
      paint();
    }));
    toggle.addEventListener("click", () => {
      const show = toggle.getAttribute("aria-pressed") !== "true";
      toggle.setAttribute("aria-pressed",String(show));
      toggle.textContent = show ? "Masquer les espaces" : "Afficher les espaces";
      answer.hidden = !show;
      paint();
    });
    if (typeof ResizeObserver === "function") new ResizeObserver(paint).observe(paper);
    if (document.fonts) document.fonts.ready.then(paint);
  }
})();
