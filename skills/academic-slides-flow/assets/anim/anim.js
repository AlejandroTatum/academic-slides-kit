// Deck animation layer. Load after the shell script: it wraps show() and reads
// slides, current and PRINT. Print (the PDF) skips it, so no element stays hidden.
"use strict";
(() => {
  if (PRINT) return;
  // Theme motion character (D3): the theme declares --motion on :root, anim.css styles body[data-motion].
  // Missing or unknown values keep the default motion.
  const MOTIONS = ["sweep", "line", "type", "chalk", "fade", "shape", "ink", "pop", "window", "plot"];
  const motion = getComputedStyle(document.documentElement).getPropertyValue("--motion").trim().replace(/^["']|["']$/g, "");
  if (MOTIONS.includes(motion)) document.body.dataset.motion = motion;
  const STILL = matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Charts (chart-bars, chart-line) animate themselves: nothing inside them is staggered or drawn here.
  const CHARTS = ".chart-bars, .chart-line";
  const ITEMS = ".fx, .kicker, .title, .lead, .compare-criterion, .compare-side, .compare-takeaway, .big-number, "
    + ".stat-cards > li, .icon-row > li, .flow-steps > li, .recap > li, .case-card, .code-note, .case-node, .case-link, .pin-legend > li, "
    + ".cycle-grid > .cyc, .cycle-grid > .hub, .stair-steps > li, .scatter-cards > .paper, .pipeline-flow > .stage, .rail-timeline > .node, "
    + ".browser-frame, .terminal-frame, .sheet-frame, .avatar-cards > li, .rings-key > li, .quiz-choice > li, .formula-hero .tex, "
    + ".formula-hero .parts > li, .deck-annotated-code .code-block code > span, .demo-link, .demo-script > li, .demo-cmd, .bar-rows > li, "
    + ".stat-hero .hero-num, .stat-hero .hero-ring, .hero-chips > li";
  slides.forEach((slide) => {
    const items = [...slide.querySelectorAll(ITEMS)].filter((el) => !el.hasAttribute("data-step") && !el.parentElement.closest(CHARTS));
    // Stagger shrinks on busy slides so the whole entrance stays under ~2 s.
    slide.style.setProperty("--stagger", Math.min(110, Math.round(1000 / Math.max(1, items.length))) + "ms");
    items.forEach((el, i) => {
      el.setAttribute("data-anim", "");
      el.style.setProperty("--i", i);
      el.style.setProperty("--enter-side", i % 2 ? 1 : -1);
      el.querySelectorAll(".dot, .icon, .pin").forEach((child) => child.style.setProperty("--i", i));
    });
    slide.querySelectorAll(".rail-timeline > *").forEach((el, n) => el.style.setProperty("--n", n));
    // Strokes that draw on entry: pathLength="1" makes one dash cover any shape; dashed strokes keep their dashes.
    slide.querySelectorAll(".figure-full svg:not(.mascot), .sheet-frame svg").forEach((svg) => {
      if (svg.closest(CHARTS)) return;
      [...svg.querySelectorAll("path, line, polyline, rect")]
        .filter((el) => getComputedStyle(el).stroke !== "none" && getComputedStyle(el).strokeDasharray === "none")
        .forEach((el, d) => {
          el.setAttribute("pathLength", "1");
          el.setAttribute("stroke-dasharray", "1");
          el.classList.add("draw");
          el.style.setProperty("--d", Math.min(d, 10));
        });
    });
    // The hero ring already carries its value as the first dash: it draws from that length to 0.
    slide.querySelectorAll(".stat-hero .hero-ring circle.val").forEach((el) => {
      const dash = parseFloat(el.getAttribute("stroke-dasharray"));
      if (!dash) return;
      el.classList.add("draw");
      el.style.setProperty("--len", dash);
    });
  });

  // Count numbers up from zero; keeps the original text (decimal comma) as the final state.
  // Elements with child elements (e.g. a quiz score inside .num) keep their markup and are skipped.
  function countUp(slide) {
    if (STILL) return;
    slide.querySelectorAll(".stat-cards .big, .count, .big-number .num, .hero-chips .big, .avatar-cards .nums b").forEach((el) => {
      if (el.children.length) return;
      const final = el.dataset.final || (el.dataset.final = el.textContent);
      const match = final.match(/[\d.,]+/);
      if (!match) return;
      const decimals = (match[0].split(",")[1] || "").length;
      const target = parseFloat(match[0].replace(/\./g, "").replace(",", "."));
      const t0 = performance.now(), duration = 1400;
      const step = (t) => {
        const p = Math.min(1, (t - t0) / duration), eased = 1 - Math.pow(1 - p, 3);
        el.textContent = final.replace(match[0], (target * eased).toFixed(decimals).replace(".", ","));
        if (p < 1 && slide.classList.contains("active")) requestAnimationFrame(step);
        else el.textContent = final;
      };
      requestAnimationFrame(step);
    });
  }

  const bar = document.createElement("div");
  bar.id = "progress";
  document.body.appendChild(bar);
  const paint = () => {
    slides.forEach((slide, index) => slide.classList.toggle("back", index < current));
    bar.style.width = ((current + 1) / slides.length * 100) + "%";
  };
  let last = current;
  const baseShow = show;
  show = function (...args) {
    baseShow(...args);
    if (current !== last) countUp(slides[current]);
    last = current;
    paint();
  };
  paint();
  countUp(slides[current]);
})();
