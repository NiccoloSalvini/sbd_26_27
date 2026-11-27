// Lecture 18 · walking downhill, with the learning rate in your hands.
// One slide in place of "Walking downhill" and "The learning rate", as Niccolò asked
// on 26 Nov 2026: drag η (or the number of steps, or where the walk starts) and the
// walk on L(W) = (W − 2)² is redrawn, its first steps written out, and its verdict given.
(function () {
  const NAVY = "#002f57", GOLD = "#b8860b", MUTED = "#5f6b75", GREY = "#c9d1d9";
  const css = `
  .gd18 { display:grid; grid-template-columns:590px 540px; gap:0 30px; margin-top:4px; font-family:"Libre Franklin",sans-serif;
          user-select:none; -webkit-user-select:none; }
  .gd18 svg { width:590px; height:400px; overflow:visible; }
  .gd18 .side { display:flex; flex-direction:column; gap:10px; padding-top:6px; }
  .gd18 .lab { font-size:18px; color:${MUTED}; }
  .gd18 .m { font-family:KaTeX_Main,"Times New Roman",serif; color:${NAVY}; }
  .gd18 .m i { font-family:KaTeX_Math,"Times New Roman",serif; }
  .gd18 .m sub { font-size:68%; font-style:normal; }
  .gd18 .rule { font-size:30px; }
  .gd18 .slope { font-size:21px; color:${MUTED}; }
  .gd18 .pills { display:flex; gap:8px; flex-wrap:wrap; align-items:center; }
  .gd18 .pill { display:inline-flex; align-items:baseline; gap:7px; border:1.5px solid ${GREY}; border-radius:18px;
                padding:3px 13px; font-size:18px; color:${MUTED}; background:#fff; }
  .gd18 .pill .sym { font-family:KaTeX_Math,serif; font-style:italic; color:#1b2a38; font-size:23px; }
  .gd18 .pill .val { font-weight:700; color:${NAVY}; border-bottom:2px dotted ${NAVY}; cursor:ew-resize; font-variant-numeric:tabular-nums; }
  .gd18 .pill.eta { border-color:${GOLD}; background:#fffaf0; }
  .gd18 button { font:600 16px "Libre Franklin",sans-serif; border:1.5px solid ${NAVY}; background:#fff; color:${NAVY};
                 border-radius:16px; padding:3px 12px; cursor:pointer; }
  .gd18 button.sel { background:${NAVY}; color:#fff; }
  .gd18 .steps { font-size:23px; color:${GOLD}; line-height:1.45; min-height:100px; }
  .gd18 .steps b { color:${GOLD}; }
  .gd18 .verdict { background:${NAVY}; color:#fff; border-radius:8px; padding:9px 14px; font-weight:700; font-size:19px; }`;
  const style = document.createElement("style"); style.textContent = css; document.head.appendChild(style);

  const START = { eta: 0.3, n: 8, w0: 4.0 };
  const LIM = { eta: [0.01, 1.2], n: [1, 40], w0: [-0.9, 4.9] }, STEP = { eta: 0.01, n: 1, w0: 0.1 }, DEC = { eta: 2, n: 0, w0: 1 };
  const XR = [-1, 5], YR = [0, 9], PX = [70, 570], PY = [20, 350];
  const L = w => (w - 2) ** 2, dL = w => 2 * (w - 2);
  const fmt = (v, d) => { const r = Math.abs(v) < Math.pow(10, -d) / 2 ? 0 : v; return (r < 0 ? "−" : "") + Math.abs(r).toFixed(d); };
  const par = v => (v < -0.005 ? "(" + fmt(v, 2) + ")" : fmt(v, 2));
  const sx = w => PX[0] + (w - XR[0]) / (XR[1] - XR[0]) * (PX[1] - PX[0]);
  const sy = l => PY[1] - (l - YR[0]) / (YR[1] - YR[0]) * (PY[1] - PY[0]);
  const inside = w => w >= XR[0] && w <= XR[1] && L(w) <= YR[1];

  function mount(root) {
    const s = Object.assign({}, START);
    root.className = "gd18";
    root.innerHTML = `
      <svg viewBox="0 0 590 400"></svg>
      <div class="side">
        <div class="lab">the rule, every step:</div>
        <div class="m rule"><i>W</i><sub>new</sub> = <i>W</i> − <i>η</i> × slope</div>
        <div class="m slope">slope of (<i>W</i> − 2)² at <i>W</i>: &nbsp;2 × (<i>W</i> − 2)</div>
        <div class="pills">
          <span class="pill eta"><span class="sym">η</span><span class="val" data-k="eta"></span></span>
          <span class="pill"><span>steps</span><span class="val" data-k="n"></span></span>
          <span class="pill"><span>start at</span><span class="sym">W</span><span class="val" data-k="w0"></span></span>
        </div>
        <div class="pills"><span class="lab" style="font-size:16px">try</span>
          <button type="button" data-eta="0.03">η = 0.03</button><button type="button" data-eta="0.3">η = 0.3</button>
          <button type="button" data-eta="0.8">η = 0.8</button><button type="button" data-eta="1.05">η = 1.05</button></div>
        <div class="m steps"></div>
        <div class="verdict"></div>
      </div>`;
    const svg = root.querySelector("svg"), steps = root.querySelector(".steps"), verdict = root.querySelector(".verdict");

    // what does not move: axes and the bowl
    let base = `<defs><marker id="ah18g" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="${GOLD}"/></marker></defs>`;
    base += `<line x1="${PX[0]}" y1="${PY[1]}" x2="${PX[1]}" y2="${PY[1]}" stroke="${MUTED}" stroke-width="1.5"/><line x1="${PX[0]}" y1="${PY[0]}" x2="${PX[0]}" y2="${PY[1]}" stroke="${MUTED}" stroke-width="1.5"/>`;
    for (let w = -1; w <= 5; w += 1) base += `<text x="${sx(w)}" y="${PY[1] + 24}" font-size="17" fill="${MUTED}" text-anchor="middle">${fmt(w, 0)}</text><line x1="${sx(w)}" y1="${PY[1]}" x2="${sx(w)}" y2="${PY[1] + 6}" stroke="${MUTED}"/>`;
    for (let l = 0; l <= 9; l += 3) base += `<text x="${PX[0] - 10}" y="${sy(l) + 6}" font-size="17" fill="${MUTED}" text-anchor="end">${l}</text>`;
    base += `<text x="${(PX[0] + PX[1]) / 2}" y="${PY[1] + 50}" font-size="18" fill="${MUTED}" text-anchor="middle">the weight W</text>
      <text transform="translate(18 ${(PY[0] + PY[1]) / 2}) rotate(-90)" font-size="18" fill="${MUTED}" text-anchor="middle">the error L(W)</text>`;
    let d = ""; for (let k = 0; k <= 160; k++) { const w = XR[0] + (XR[1] - XR[0]) * k / 160; d += (k ? " L" : "M") + sx(w).toFixed(1) + "," + sy(L(w)).toFixed(1); }
    base += `<path d="${d}" fill="none" stroke="${NAVY}" stroke-width="3.5"/>
      <text x="${sx(2)}" y="${sy(7.6)}" text-anchor="middle" font-size="20" fill="${NAVY}" font-family="KaTeX_Main,serif"><tspan font-family="KaTeX_Math,serif" font-style="italic">L</tspan>(<tspan font-family="KaTeX_Math,serif" font-style="italic">W</tspan>) = (<tspan font-family="KaTeX_Math,serif" font-style="italic">W</tspan> − 2)²</text>`;

    function update() {
      const ws = [s.w0];
      for (let k = 0; k < s.n; k++) ws.push(ws[k] - s.eta * dL(ws[k]));
      // the walk: arrows for the first three steps, a thin path and dots after; points off the chart stop the drawing
      let g = "", k = 0;
      for (; k < s.n; k++) {
        const a = ws[k], b = ws[k + 1];
        if (!inside(b)) break;
        g += `<line x1="${sx(a)}" y1="${sy(L(a))}" x2="${sx(b)}" y2="${sy(L(b))}" stroke="${GOLD}" stroke-width="${k < 3 ? 3 : 2}" ${k < 3 ? 'marker-end="url(#ah18g)"' : ""}/>`;
        g += `<circle cx="${sx(b)}" cy="${sy(L(b))}" r="${k < 3 ? 7 : 5}" fill="${GOLD}"/>`;
      }
      const off = k < s.n;
      g += `<circle cx="${sx(s.w0)}" cy="${sy(L(s.w0))}" r="10" fill="${GOLD}" stroke="#fff" stroke-width="2"/>`;
      if (off) g += `<text x="${(PX[0] + PX[1]) / 2}" y="${PY[0] + 6}" font-size="18" font-weight="700" fill="${GOLD}" text-anchor="middle">step ${k + 1} jumps off the chart</text>`;
      svg.innerHTML = base + g;

      let lines = "";
      for (let j = 0; j < Math.min(3, s.n); j++) lines += `${fmt(ws[j], 2)} − ${fmt(s.eta, 2)} × ${par(dL(ws[j]))} = <b>${fmt(ws[j + 1], 2)}</b><br>`;
      steps.innerHTML = lines;
      const e0 = Math.abs(s.w0 - 2), eN = Math.abs(ws[s.n] - 2), W = `W = ${fmt(ws[s.n], 2)}`;
      let v;
      if (e0 < 1e-9) v = "already at the bottom: the slope is 0, nothing moves";
      else if (eN < 0.005) v = `after ${s.n} steps: ${W}, the bottom`;
      else if (Math.abs(eN - e0) < 1e-9) v = `after ${s.n} steps: ${W}, bouncing from side to side for ever`;
      else if (eN > e0) v = `after ${s.n} steps: ${W}, further and further: η too big`;
      else if (s.eta > 0.5) v = `after ${s.n} steps: ${W}, zig-zagging in`;
      else v = `after ${s.n} steps: ${W}, still short: η too small`;
      verdict.textContent = v;
      root.querySelectorAll(".val").forEach(e => e.textContent = s[e.dataset.k].toFixed(DEC[e.dataset.k]).replace("-", "−"));
      root.querySelectorAll("button[data-eta]").forEach(b => b.classList.toggle("sel", Math.abs(+b.dataset.eta - s.eta) < 1e-9));
    }

    root.querySelectorAll(".val").forEach(el => {
      const k = el.dataset.k;
      el.addEventListener("pointerdown", e => { e.preventDefault(); e.stopPropagation(); el.setPointerCapture(e.pointerId);
        const x0 = e.clientX, v0 = s[k];
        const move = ev => { const n = Math.round((ev.clientX - x0) / 6);
          s[k] = Math.min(LIM[k][1], Math.max(LIM[k][0], +(v0 + n * STEP[k]).toFixed(DEC[k]))); update(); };
        const stop = () => { el.removeEventListener("pointermove", move); el.removeEventListener("pointerup", stop); };
        el.addEventListener("pointermove", move); el.addEventListener("pointerup", stop); });
    });
    root.querySelectorAll("button[data-eta]").forEach(b => b.addEventListener("click", () => { s.eta = +b.dataset.eta; update(); }));
    update();
  }

  const go = () => document.querySelectorAll("#gd18").forEach(mount);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", go); else go();
})();
