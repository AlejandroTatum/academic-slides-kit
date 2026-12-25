// Deck fill layout. Components have fixed pixel sizes, so on a sparse slide they sit small in the
// 1920x1080 canvas. After load and the fonts, the content block of each content slide (every child but the
// header, notes, foot and character) is wrapped in .fit and zoomed (CSS zoom, binary search 0.6-1.6) to the
// largest size that keeps every child inside the slide padding and nothing overflowing its own box.
// Skipped: .slide.alt (cover, section, question), .figure-full, and slides without a .kicker/.title child
// (block-split and other slides with their own layout). Runs on screen and in ?print (the PDF).
"use strict";
(() => {
  const SKIP = ".kicker, .title, .lead, .notes, .foot, .mascot, .mascot-say";
  function fits(slide, wrap) {
    const r = slide.getBoundingClientRect(), s = r.height / 1080, cs = getComputedStyle(slide);
    const top = r.top + parseFloat(cs.paddingTop) * s - 1, bottom = r.bottom - parseFloat(cs.paddingBottom) * s + 1;
    const right = r.right - parseFloat(cs.paddingRight) * s + 1;
    for (const el of slide.children) {
      const slack = el === wrap ? 0 : 8 * s; // a tilted title (pop) pokes out a little at any zoom
      if (el.matches(".notes, .foot, .mascot, .mascot-say")) continue;
      const b = el.getBoundingClientRect();
      if (b.height && (b.top < top || b.bottom > bottom || b.right > right + slack)) return false;
    }
    // Absolutely positioned parts (the speech bubble of a mascot-row) grow with the zoom and must not climb onto the header.
    const head = [...slide.querySelectorAll(":scope > :is(.kicker, .title, .lead)")].map((el) => el.getBoundingClientRect());
    for (const el of [wrap, ...wrap.querySelectorAll("*")]) {
      const b = el.getBoundingClientRect();
      if (b.right > right + 8 * s && el instanceof HTMLElement && !el.closest(".katex-mathml")) return false;
      if (b.width && head.some((h) => b.bottom > h.top + 1 && b.top < h.bottom - 1 && b.right > h.left + 1 && b.left < h.right - 1)) return false;
    }
    if (wrap.scrollWidth > wrap.clientWidth + 14) return false; // crop marks (plano-*) are pseudo-elements that poke out 12 px
    for (const pre of wrap.querySelectorAll(".code-block")) { // text in the padding is invisible to scrollWidth
      const ps = getComputedStyle(pre), inner = pre.clientWidth - parseFloat(ps.paddingLeft) - parseFloat(ps.paddingRight);
      for (const line of pre.querySelectorAll("span:not(.hl)")) if (line.offsetWidth > inner + 1) return false;
    }
    // Only clipping boxes: flow-steps arrows are ::after outside their li, so checking every element breaks them.
    // A 1 px box is visually hidden text for screen readers (KaTeX's MathML), not clipped content.
    for (const el of wrap.querySelectorAll("*"))
      if (el.clientWidth > 1 && el.scrollWidth > el.clientWidth + 1 && getComputedStyle(el).overflowX !== "visible") return false;
    return true;
  }
  function fit(slide) {
    if (slide.matches(".alt, .figure-full") || !slide.querySelector(":scope > :is(.kicker, .title)")) return;
    const kids = [...slide.children].filter((el) => !el.matches(SKIP));
    if (!kids.length) return;
    const wrap = document.createElement("div");
    wrap.className = "fit";
    kids[0].before(wrap);
    kids.forEach((el) => wrap.append(el));
    let lo = 0.6, hi = 1.6;
    wrap.style.zoom = 1;
    if (fits(slide, wrap)) lo = 1; else hi = 1;
    for (let k = 0; k < 9; k++) {
      const mid = (lo + hi) / 2;
      wrap.style.zoom = mid;
      if (fits(slide, wrap)) lo = mid; else hi = mid;
    }
    wrap.style.zoom = lo;
  }
  addEventListener("load", () => document.fonts.ready.then(() => {
    document.body.classList.add("fitting"); // deck-base.css: no animation or transition while measuring
    // Count-up numbers (assets/anim) may be mid-count: measure their final text.
    document.querySelectorAll("[data-final]").forEach((el) => { el.textContent = el.dataset.final; });
    document.querySelectorAll(".slide").forEach(fit);
    document.body.classList.remove("fitting");
  }));
})();
