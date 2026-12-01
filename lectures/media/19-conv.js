// Lecture 19 · one filter, sliding (29 Nov 2026).
// A 7 drawn on 8 × 8 pixels, a 3 × 3 filter, and the map it makes. Each click (a reveal
// fragment) is one step, as in 18-perceptron.js: three windows one at a time, with the
// multiply-and-add written out; then the filter sweeps the other 33 windows; then Friday's
// switch (below zero becomes 0); then pooling (each 2 × 2 block keeps its largest number).
// Three filters to choose from, and every pixel can be clicked to change the picture.
(function () {
  const NAVY = "#002f57", GOLD = "#b8860b", MUTED = "#5f6b75", LIGHT = "#f3f5f7", GOLDL = "#fbf1d9", GREY = "#c9d1d9", SKY = "#5f8fb4";
  const css = `
  .conv19 { position:relative; width:1150px; margin:0 auto; font-family:"Libre Franklin",sans-serif; color:${NAVY};
            user-select:none; -webkit-user-select:none; }
  .conv19 .hd { display:flex; align-items:center; gap:10px; font-size:19px; color:${MUTED}; height:40px; }
  .conv19 button { font:600 17px "Libre Franklin",sans-serif; border:1.5px solid ${NAVY}; background:#fff; color:${NAVY};
                   border-radius:16px; padding:3px 13px; cursor:pointer; }
  .conv19 button.sel { background:${NAVY}; color:#fff; }
  .conv19 .ep { margin-left:auto; font-size:18px; font-weight:700; color:${GOLD}; }
  .conv19 svg { width:1150px; height:420px; display:block; overflow:visible; }
  .conv19 svg .px { cursor:pointer; }
  .conv19 .f19 { position:absolute; width:0; height:0; overflow:hidden; visibility:hidden; }`;
  const style = document.createElement("style"); style.textContent = css; document.head.appendChild(style);

  const SEVEN = ["00000000", "01111110", "00000100", "00001000", "00010000", "00100000", "01000000", "00000000"];
  const FILTERS = {
    h: { name: "horizontal strokes", k: [[-1, -1, -1], [2, 2, 2], [-1, -1, -1]] },
    d: { name: "diagonal strokes", k: [[-1, -1, 2], [-1, 2, -1], [2, -1, -1]] },
    v: { name: "vertical strokes", k: [[-1, 2, -1], [-1, 2, -1], [-1, 2, -1]] } };
  const STEPS = 6, M = 6;                                        // 6 clicks; the map is 6 × 6
  const MINUS = "−", sgn = v => (v < 0 ? MINUS + Math.abs(v) : "" + v), par = v => (v < 0 ? "(" + sgn(v) + ")" : "" + v);
  // geometry, in svg pixels
  const IC = 46, IX = 0, IY = 40;                                // the picture
  const FC = 44, FX = 464, FY = 40;                              // the filter
  const PCW = 80, PCH = 46, PX0 = 410, PY0 = 222;                // the products
  const MC = 44, MX = 690, MY = 40;                              // the map
  const QC = 52, QX = 992, QY = 94;                              // the pooled map

  function mount(root) {
    const img = SEVEN.map(r => r.split("").map(Number));
    let fk = "h", step = 0, sweep = null, sweepAt = 0;
    root.className = "conv19";
    root.innerHTML = `<div class="hd">filter: ${Object.entries(FILTERS).map(([k, f]) => `<button type="button" data-f="${k}">${f.name}</button>`).join("")}
        <span style="font-size:16px">· click a pixel to change it</span><span class="ep"></span></div>
      <svg viewBox="0 0 1150 420"></svg>
      ${Array.from({ length: STEPS }, (_, i) => `<span class="fragment f19" data-fragment-index="${i + 1}"></span>`).join("")}`;
    const svg = root.querySelector("svg"), ep = root.querySelector(".ep");

    const K = () => FILTERS[fk].k;
    const at = (r, c) => { let s = 0; const k = K(); for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) s += img[r + i][c + j] * k[i][j]; return s; };
    const mapAll = () => Array.from({ length: M }, (_, r) => Array.from({ length: M }, (_, c) => at(r, c)));
    const t = (x, y, s, o = {}) => `<text x="${x}" y="${y}" font-size="${o.size || 19}" fill="${o.fill || NAVY}" text-anchor="${o.anchor || "middle"}"${o.weight ? ` font-weight="${o.weight}"` : ""}${o.math ? ` font-family="KaTeX_Main,serif"` : ""}>${s}</text>`;
    const cellFill = v => v > 0 ? `rgba(184,134,11,${(0.18 + 0.82 * Math.min(1, v / 6)).toFixed(2)})` : v < 0 ? `rgba(95,143,180,${(0.18 + 0.6 * Math.min(1, -v / 4)).toFixed(2)})` : "#fff";
    const ink = v => Math.abs(v) >= 4 ? "#fff" : NAVY;

    function draw() {
      const k = K(), mp = mapAll();
      const filled = step === 0 ? 0 : step <= 3 ? step : sweep !== null ? sweepAt + 1 : M * M;
      const cur = step >= 1 && step <= 3 ? step - 1 : sweep !== null ? sweepAt : -1;     // the window shown
      const relu = step >= 5, pool = step >= 6;
      let g = "";
      // the picture
      g += t(IX + 4 * IC, 24, "the picture: 8 × 8 numbers", { size: 18, fill: MUTED });
      for (let r = 0; r < 8; r++) for (let c = 0; c < 8; c++) {
        const v = img[r][c], x = IX + c * IC, y = IY + r * IC;
        g += `<rect class="px" data-r="${r}" data-c="${c}" x="${x}" y="${y}" width="${IC}" height="${IC}" fill="${v ? NAVY : "#fff"}" stroke="${GREY}" stroke-width="1"/>`
          + `<text x="${x + IC / 2}" y="${y + IC / 2 + 6}" font-size="17" fill="${v ? "#fff" : GREY}" text-anchor="middle" font-family="KaTeX_Main,serif" pointer-events="none">${v}</text>`;
      }
      if (cur >= 0) {
        const r = Math.floor(cur / M), c = cur % M;
        g += `<rect x="${IX + c * IC}" y="${IY + r * IC}" width="${3 * IC}" height="${3 * IC}" fill="none" stroke="${GOLD}" stroke-width="4" pointer-events="none"/>`;
      }
      // the filter
      g += t(FX + 1.5 * FC, 24, "the filter: 9 weights", { size: 18, fill: MUTED });
      for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) {
        const v = k[i][j], x = FX + j * FC, y = FY + i * FC;
        g += `<rect x="${x}" y="${y}" width="${FC}" height="${FC}" fill="${v > 0 ? GOLDL : v < 0 ? "#e3ecf3" : "#fff"}" stroke="${GOLD}" stroke-width="1.5"/>`
          + t(x + FC / 2, y + FC / 2 + 7, sgn(v), { size: 20, math: true, weight: v > 0 ? 700 : null });
      }
      // this window, pixel by weight, and the sum
      if (cur >= 0) {
        const r = Math.floor(cur / M), c = cur % M, terms = [];
        g += t(PX0 + 1.5 * PCW, PY0 - 14, "this window: pixel × weight", { size: 18, fill: MUTED });
        for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) {
          const p = img[r + i][c + j], w = k[i][j], x = PX0 + j * PCW, y = PY0 + i * PCH;
          g += `<rect x="${x}" y="${y}" width="${PCW}" height="${PCH}" fill="${p * w ? (p * w > 0 ? GOLDL : "#e3ecf3") : "#fff"}" stroke="${GREY}" stroke-width="1"/>`
            + t(x + PCW / 2, y + PCH / 2 + 7, `${p} × ${par(w)}`, { size: 18, math: true, fill: p * w ? NAVY : MUTED });
          if (p * w) terms.push(p * w);
        }
        const s = mp[r][c];
        const sum = terms.length ? terms.map((v, n) => n === 0 ? sgn(v) : v < 0 ? ` ${MINUS} ${-v}` : ` + ${v}`).join("") : "0";
        g += `<text x="${PX0}" y="${PY0 + 3 * PCH + 42}" font-size="20" fill="${NAVY}"><tspan font-family="Libre Franklin,sans-serif">add the nine: </tspan><tspan font-family="KaTeX_Main,serif">${sum} = </tspan><tspan font-family="KaTeX_Main,serif" font-weight="700" fill="${GOLD}" font-size="26">${sgn(s)}</tspan></text>`;
      } else {
        const lines = step === 0 ? ["one window at a time:", "each pixel × its weight,", "the nine added up,", "the sum into the map"]
          : !relu ? ["36 windows, the same", "9 weights every time:", "one neuron, reused", "all over the picture"]
          : !pool ? ["Friday's switch:", "below zero becomes 0,", "the rest stays"]
          : ["pooling: each 2 × 2", "block keeps its", "largest number:", "64 pixels → 9 numbers"];
        lines.forEach((s, n) => { g += t(PX0, PY0 + 10 + 30 * n, s, { size: 20, anchor: "start", weight: n === 0 ? 700 : null }); });
      }
      // the map
      g += t(MX + 3 * MC, 24, "the map: 6 × 6", { size: 18, fill: MUTED });
      for (let r = 0; r < M; r++) for (let c = 0; c < M; c++) {
        const n = r * M + c, x = MX + c * MC, y = MY + r * MC, done = n < filled;
        let v = mp[r][c]; if (relu && v < 0) v = 0;
        g += `<rect x="${x}" y="${y}" width="${MC}" height="${MC}" fill="${done ? cellFill(v) : "#fff"}" stroke="${GREY}" stroke-width="1"/>`;
        if (done) g += t(x + MC / 2, y + MC / 2 + 7, sgn(v), { size: 18, math: true, fill: ink(v), weight: v > 0 ? 700 : null });
      }
      if (cur >= 0) g += `<rect x="${MX + (cur % M) * MC}" y="${MY + Math.floor(cur / M) * MC}" width="${MC}" height="${MC}" fill="none" stroke="${GOLD}" stroke-width="3.5"/>`;
      // pooling
      if (pool) {
        for (let a = 0; a < 3; a++) for (let b = 0; b < 3; b++)
          g += `<rect x="${MX + 2 * b * MC}" y="${MY + 2 * a * MC}" width="${2 * MC}" height="${2 * MC}" fill="none" stroke="${NAVY}" stroke-width="2.5"/>`;
        g += t(QX + 1.5 * QC, QY - 16, "after pooling: 3 × 3", { size: 18, fill: MUTED });
        for (let a = 0; a < 3; a++) for (let b = 0; b < 3; b++) {
          let m = 0;
          for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) m = Math.max(m, mp[2 * a + i][2 * b + j]);
          const x = QX + b * QC, y = QY + a * QC;
          g += `<rect x="${x}" y="${y}" width="${QC}" height="${QC}" fill="${cellFill(m)}" stroke="${NAVY}" stroke-width="1.5"/>`
            + t(x + QC / 2, y + QC / 2 + 8, sgn(m), { size: 22, math: true, fill: ink(m), weight: m > 0 ? 700 : null });
        }
        g += `<path d="M ${MX + 6 * MC + 10} ${MY + 3 * MC} L ${QX - 12} ${MY + 3 * MC}" stroke="${MUTED}" stroke-width="2.5"/><path d="M ${QX - 12} ${MY + 3 * MC - 6} L ${QX - 2} ${MY + 3 * MC} L ${QX - 12} ${MY + 3 * MC + 6} z" fill="${MUTED}"/>`;
        g += `<rect x="${MX}" y="${MY + 6 * MC + 26}" width="${QX + 3 * QC - MX}" height="78" rx="8" fill="${NAVY}"/>`
          + t(MX + (QX + 3 * QC - MX) / 2, MY + 6 * MC + 58, `9 numbers: where the ${FILTERS[fk].name} are,`, { size: 19, fill: "#fff", weight: 700 })
          + t(MX + (QX + 3 * QC - MX) / 2, MY + 6 * MC + 86, "roughly. The next layer reads these", { size: 19, fill: "#fff", weight: 700 });
      }
      svg.innerHTML = g;
      root.querySelectorAll("button[data-f]").forEach(b => b.classList.toggle("sel", b.dataset.f === fk));
      ep.textContent = step === 0 ? "one click, one step" : step <= 3 ? `window ${step} of 36` : sweep !== null ? `window ${sweepAt + 1} of 36`
        : step === 4 ? "all 36 windows" : step === 5 ? "the switch" : "pooling";
    }

    function stopSweep() { if (sweep !== null) { clearInterval(sweep); sweep = null; } }
    function go(n) {
      const from = step; step = n; stopSweep();
      if (from === 3 && n === 4) {                     // the sweep: the filter slides over the remaining windows
        sweepAt = 3; sweep = setInterval(() => { sweepAt++; if (sweepAt >= M * M) { stopSweep(); } draw(); }, 75);
      }
      draw();
    }
    svg.addEventListener("click", e => { const p = e.target.closest(".px"); if (!p) return;
      const r = +p.dataset.r, c = +p.dataset.c; img[r][c] = 1 - img[r][c]; draw(); });
    root.querySelectorAll("button[data-f]").forEach(b => b.addEventListener("click", () => { fk = b.dataset.f; draw(); }));

    const sync = () => { const n = root.querySelectorAll(".f19.visible").length; if (n !== step) go(n); };
    draw();
    const slide = root.closest("section");
    if (window.Reveal && Reveal.isReady && Reveal.isReady() && slide) Reveal.syncFragments(slide);
    if (window.Reveal) ["fragmentshown", "fragmenthidden", "slidechanged", "ready"].forEach(e => Reveal.on(e, () => requestAnimationFrame(sync)));
  }

  const go = () => document.querySelectorAll("#conv19").forEach(mount);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", go); else go();
})();
