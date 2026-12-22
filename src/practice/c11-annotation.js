// Shared hit testing for plain proof text. All characters are eligible, not just errors.
window.C11Annotation = (() => {
  function geometry(copy, from, to) {
    const nodes = document.createTreeWalker(copy, NodeFilter.SHOW_TEXT);
    let current, at = 0, start, end;
    while ((current = nodes.nextNode())) {
      const stop = at + current.length;
      if (!start && from < stop) start = [current, from-at];
      if (to <= stop) {
        end = [current, to-at];
        if (!start) start = end;
        break;
      }
      at = stop;
    }
    if (!start || !end) return [];
    const range = document.createRange();
    range.setStart(...start);
    range.setEnd(...end);
    return [...range.getClientRects()];
  }
  function nearest(copy, parts, x, y) {
    let best, bestDistance = Infinity;
    for (const part of parts) {
      for (const rect of geometry(copy, ...part)) {
        if (rect.width < .1 || rect.height < .1) continue;
        const dx = Math.max(rect.left-x, x-rect.right, 0);
        const dy = Math.max(rect.top-y, y-rect.bottom, 0);
        const score = dx + 6*dy;
        if (score < bestDistance) { best = part; bestDistance = score; }
      }
    }
    return bestDistance < 24 ? best : undefined;
  }
  function overlay(copy, layer, from, to, cls) {
    const base = layer.getBoundingClientRect();
    for (const rect of geometry(copy, from, to)) {
      if (!rect.width) continue;
      const mark = document.createElement("span");
      mark.className = cls;
      Object.assign(mark.style, {left:`${rect.left-base.left}px`,top:`${rect.top-base.top}px`,
        width:`${rect.width}px`,height:`${rect.height}px`});
      layer.append(mark);
    }
  }
  // Ignore saved results that the old verification assigned without a response.
  function implicitBlankCredit(id, record) {
    const state=record?.state;
    if(!record?.attempts||!["correct","wrong"].includes(record.result)||!state||state.confirmed)return false;
    if(id.startsWith("series-"))return state.notes?.length===0&&state.marginNotes?.length===0;
    if(id.startsWith("proof-"))return state.marks?.length===0&&state.side?.length===0;
    if(id.startsWith("ital-steps-"))return state.words?.length===0&&state.margin?.length===0;
    if(id==="workshop-1"&&state.state?.text&&state.state?.margin)
      return !Object.keys(state.state.text).length&&!Object.keys(state.state.margin).length;
    return /^(ital-(mini|advanced)-|paragraph-)/u.test(id)&&state.selected?.length===0;
  }
  return { geometry, nearest, overlay, implicitBlankCredit };
})();
