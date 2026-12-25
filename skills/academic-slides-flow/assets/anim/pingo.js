// Opt-in signature: with <html data-signature="pingo">, sign every slide, including printed pages.
// The mascot class excludes the portrait from fit.js.
(() => {
  if (document.documentElement.dataset.signature !== "pingo") return;
  const portrait = document.createElement("template");
  portrait.innerHTML = `
  <svg class="mascot pingo-signature" viewBox="0 0 112 112" aria-hidden="true" focusable="false">
    <g fill="#1C2230" stroke-linejoin="round">
      <path stroke="#FFF7E5" stroke-width="4" d="M23 83C-5 60 10 22 43 17Q48 5 70 4L60 13Q72 8 85 12L71 19C101 28 107 63 87 80L107 91L99 106L78 96Q52 110 22 99Q16 94 23 83Z"/>
      <path fill="#FFF1D6" d="M53 43C36 17 13 39 18 62C21 76 36 84 54 88C73 83 88 74 90 59C93 35 69 17 53 43Z"/>
      <ellipse cx="37" cy="55" rx="8" ry="11"/>
      <ellipse cx="69" cy="53" rx="8" ry="11"/>
      <g fill="white">
        <circle cx="34" cy="51" r="3.5"/><circle cx="66" cy="49" r="3.5"/>
        <circle cx="40" cy="59" r="1.6"/><circle cx="72" cy="57" r="1.6"/>
      </g>
      <g fill="#F79389">
        <ellipse cx="29" cy="68" rx="6" ry="3.5"/><ellipse cx="78" cy="65" rx="6" ry="3.5"/>
      </g>
      <path fill="#FFA338" stroke="#1C2230" stroke-width="2.5" d="M42 67Q52 57 64 65Q55 79 42 67Z"/>
      <g fill="var(--a1)" stroke="#1C2230" stroke-width="3">
        <path d="M75 89L84 79L107 91L99 106Z"/>
        <path d="M24 81Q51 91 82 78Q90 82 87 92Q58 109 23 99Q17 92 24 81Z"/>
      </g>
      <path fill="none" stroke="#FFF1D6" stroke-width="4" d="M33 85L31 99M42 87L40 100"/>
    </g>
  </svg>
`;
  document.head.insertAdjacentHTML("beforeend", `<style>
  /* Keep the signature in the outer gutter, even on mirrored grids and retro windows. */
  #stage .slide > .pingo-signature {
    position: absolute; grid-area: auto; top: 16px; right: 10px; z-index: 3;
    width: 100px; height: auto; margin: 0; pointer-events: none;
    stroke: none; animation: none;
  }
  #stage :is(.editorial-cover, .visual-close) > .pingo-signature { width: 112px; right: 6px; }
</style>`);
  for (const slide of document.querySelectorAll("#stage .slide")) {
    if (!slide.querySelector('use[href^="#m-pingo-"]')) {
      slide.append(portrait.content.cloneNode(true));
    }
  }
})();
