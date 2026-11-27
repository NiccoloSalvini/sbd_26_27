// Lecture 18 · the perceptron learns AND, on one slide.
// Niccolò asked on 26 Nov 2026 for "By hand", "The same run, with numbers you can move"
// and "Four epochs, and the same run as a picture" to become one slide. Each click (a
// reveal fragment) is one patient: four patients an epoch, four epochs, sixteen clicks,
// each with its arithmetic written out (Niccolò wanted every step seen, not epochs 2-4
// collapsed). The table, the line on the right and the epoch strip follow. The starting weights, the threshold and η are
// pills to drag; the run is recomputed. Arithmetic in integer hundredths, so the page
// never prints 0.30000000000000004.
(function () {
  const NAVY = "#002f57", GOLD = "#b8860b", MUTED = "#5f6b75", LIGHT = "#f3f5f7", GOLDL = "#fbf1d9", GREY = "#c9d1d9", SKY = "#5f8fb4";
  const css = `
  .perc18 { position:relative; width:1150px; margin:0 auto; font-family:"Libre Franklin",sans-serif; color:${NAVY};
            user-select:none; -webkit-user-select:none; }
  .perc18 .hd { display:flex; align-items:center; gap:10px; flex-wrap:nowrap; font-size:20px; color:${MUTED}; white-space:nowrap; }
  .perc18 .m { font-family:KaTeX_Main,"Times New Roman",serif; }
  .perc18 .m i, .perc18 i { font-family:KaTeX_Math,"Times New Roman",serif; }
  .perc18 sub { font-size:68%; font-style:normal; font-family:KaTeX_Main,serif; }
  .perc18 .pill { display:inline-flex; align-items:baseline; gap:7px; border:1.5px solid ${GREY}; border-radius:18px;
                  padding:2px 12px; font-size:19px; color:${MUTED}; background:#fff; }
  .perc18 .pill .sym { font-family:KaTeX_Math,serif; font-style:italic; color:#1b2a38; font-size:23px; }
  .perc18 .pill .val { font-weight:700; color:${NAVY}; border-bottom:2px dotted ${NAVY}; cursor:ew-resize; font-variant-numeric:tabular-nums; }
  .perc18 .main { display:grid; grid-template-columns:650px 470px; gap:0 30px; margin-top:10px; }
  .perc18 .ep { font-size:18px; font-weight:700; color:${GOLD}; height:26px; }
  .perc18 table { border-collapse:collapse; width:640px; margin:0 !important; font-size:21px; }
  .reveal .perc18 table th { font-size:17px; color:${MUTED}; font-weight:700; padding:2px 4px 6px !important; text-align:center !important;
                             border:none !important; border-bottom:1.5px solid ${GREY} !important; vertical-align:bottom; }
  .reveal .perc18 table th i { font-weight:400; font-size:20px; }
  .reveal .perc18 table td { text-align:center !important; padding:0 4px !important; height:42px; border:none !important;
                             vertical-align:middle; font-variant-numeric:tabular-nums; }
  .reveal .perc18 table td.z, .reveal .perc18 table th.z { border-left:1.5px solid ${GREY} !important; }
  .perc18 tr.cur td { background:${LIGHT}; }
  .perc18 tr.cur.bad td { background:${GOLDL}; }
  .perc18 td.bad { color:${GOLD}; font-weight:700; }
  .perc18 td.ok { font-weight:700; }
  .perc18 td.st { color:${MUTED}; }
  .perc18 .calc { margin-top:12px; border-radius:8px; padding:7px 14px; min-height:96px; box-sizing:border-box; background:${LIGHT};
                  font-size:21px; line-height:1.42; color:${NAVY}; }
  .perc18 .calc.bad { background:${GOLDL}; }
  .perc18 .calc.done { background:${NAVY}; color:#fff; }
  .perc18 .calc .w { font-family:"Libre Franklin",sans-serif; font-size:19px; }
  .perc18 .calc .g { color:${GOLD}; }
  .perc18 .calc.done .g { color:#ffd27a; }
  .perc18 .calc .mu { color:${MUTED}; font-family:"Libre Franklin",sans-serif; font-size:19px; }
  .perc18 .yh { position:relative; font-family:KaTeX_Math,"Times New Roman",serif; font-style:italic; }
  .perc18 .yh::after { content:"ˆ"; position:absolute; left:.1em; top:-.3em; font-family:KaTeX_Main,serif; font-style:normal; }
  .perc18 svg.pic { width:470px; height:360px; display:block; overflow:visible; }
  .perc18 svg.tl { width:1150px; height:84px; display:block; overflow:visible; }
  .perc18 .cap { text-align:center; font-size:19px; font-weight:700; margin-top:4px; }
  .perc18 .cap .sub { display:block; font-size:16px; font-weight:400; color:${MUTED}; }
  .perc18 .hist { margin-top:8px; }
  .perc18 .f18 { position:absolute; width:0; height:0; overflow:hidden; visibility:hidden; }`;
  const style = document.createElement("style"); style.textContent = css; document.head.appendChild(style);

  const AND = [[0, 0, 0], [0, 1, 0], [1, 0, 0], [1, 1, 1]];          // fever, fast heart, alert
  const START = { w1: 30, w2: -10, th: 25, eta: 10 };                 // hundredths
  const LIM = { w1: [-100, 100], w2: [-100, 100], th: [-50, 100], eta: [5, 50] };
  const EPOCHS = 4, STEPS = 4 * EPOCHS;                               // every patient of every epoch, one click each
  const MINUS = "−";
  const h = v => (v < 0 ? MINUS : "") + (Math.abs(v) / 100).toFixed(v % 10 === 0 ? 1 : 2);
  const par = v => (v < 0 ? "(" + h(v) + ")" : h(v));
  const wt = w => `(${h(w[0])}, ${h(w[1])})`;
  const sg = v => (v > 0 ? "+" : MINUS) + Math.abs(v);
  const YH = `<span class="yh">y</span>`;

  function run(p) {
    let w = [p.w1, p.w2];
    const epochs = [];
    for (let e = 0; e < EPOCHS; e++) {
      const rows = AND.map(([x1, x2, y]) => {
        const before = w.slice(), z = w[0] * x1 + w[1] * x2, yh = z >= p.th ? 1 : 0, err = y - yh;
        if (err) w = [w[0] + p.eta * err * x1, w[1] + p.eta * err * x2];
        return { x1, x2, y, z, yh, err, before, after: w.slice() };
      });
      epochs.push({ rows, mistakes: rows.filter(r => r.err).length, w: w.slice() });
    }
    return epochs;
  }
  const wrongWith = (w, th) => AND.map(([x1, x2, y]) => ((w[0] * x1 + w[1] * x2 >= th ? 1 : 0) !== y));

  // the picture: fever across, fast heart up, both from -0.4 to 1.5
  const R = [-0.4, 1.5], PX = [100, 430], PY = [5, 335];
  const sx = x => PX[0] + (x - R[0]) / (R[1] - R[0]) * (PX[1] - PX[0]);
  const sy = y => PY[1] - (y - R[0]) / (R[1] - R[0]) * (PY[1] - PY[0]);
  function halfPlane(w, th) {                 // the part of the box where w1 x + w2 y >= th
    const box = [[R[0], R[0]], [R[1], R[0]], [R[1], R[1]], [R[0], R[1]]], f = q => w[0] * q[0] + w[1] * q[1] - th, out = [];
    for (let k = 0; k < 4; k++) {
      const a = box[k], b = box[(k + 1) % 4], fa = f(a), fb = f(b);
      if (fa >= 0) out.push(a);
      if ((fa >= 0) !== (fb >= 0)) { const t = fa / (fa - fb); out.push([a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])]); }
    }
    return out;
  }
  function edge(w, th) {                      // the line w1 x + w2 y = th, clipped to the box
    const pts = [];
    for (const x of R) if (Math.abs(w[1]) > 1e-9) { const y = (th - w[0] * x) / w[1]; if (y >= R[0] - 1e-9 && y <= R[1] + 1e-9) pts.push([x, y]); }
    for (const y of R) if (Math.abs(w[0]) > 1e-9) { const x = (th - w[1] * y) / w[0]; if (x >= R[0] - 1e-9 && x <= R[1] + 1e-9) pts.push([x, y]); }
    if (pts.length < 2) return null;
    let best = [pts[0], pts[1]], d = -1;
    for (const a of pts) for (const b of pts) { const dd = Math.hypot(a[0] - b[0], a[1] - b[1]); if (dd > d) { d = dd; best = [a, b]; } }
    return best;
  }

  function mount(root) {
    const s = Object.assign({}, START);
    let step = 0;
    root.className = "perc18";
    const pill = (k, sym) => `<span class="pill"><span class="sym">${sym}</span><span class="val" data-k="${k}"></span></span>`;
    root.innerHTML = `
      <div class="hd"><span class="m"><i>y</i> = 1</span> only when both are 1 · start ${pill("w1", "W<sub>1</sub>")}${pill("w2", "W<sub>2</sub>")}
        · threshold ${pill("th", "θ")} · ${pill("eta", "η")}</div>
      <div class="main">
        <div><div class="ep"></div>
          <table><thead><tr><th>patient</th><th><i>X</i><sub>1</sub> fever</th><th><i>X</i><sub>2</sub> fast heart</th><th><i>y</i></th>
            <th class="z"><i>z</i></th><th>${YH}</th><th>error</th><th><i>W</i> after</th></tr></thead><tbody></tbody></table>
          <div class="calc"></div></div>
        <div><svg class="pic" viewBox="0 0 470 360"></svg><div class="cap"></div></div>
      </div>
      <div class="hist"></div>
      ${Array.from({ length: STEPS }, (_, i) => `<span class="fragment f18" data-fragment-index="${i + 1}"></span>`).join("")}`;
    const $ = q => root.querySelector(q);
    const tbody = $("tbody"), calc = $(".calc"), svg = $("svg.pic"), cap = $(".cap"), hist = $(".hist"), ep = $(".ep");

    function picture(w, prev, cur) {
      const poly = halfPlane(w, s.th), e = edge(w, s.th), pe = prev ? edge(prev, s.th) : null, bad = wrongWith(w, s.th);
      let g = "";
      if (poly.length > 2) g += `<polygon points="${poly.map(q => sx(q[0]).toFixed(1) + "," + sy(q[1]).toFixed(1)).join(" ")}" fill="${GOLDL}"/>`;
      g += `<line x1="${sx(R[0])}" y1="${sy(0)}" x2="${sx(R[1])}" y2="${sy(0)}" stroke="${GREY}" stroke-width="1.2"/>
            <line x1="${sx(0)}" y1="${sy(R[0])}" x2="${sx(0)}" y2="${sy(R[1])}" stroke="${GREY}" stroke-width="1.2"/>`;
      if (pe) g += `<line x1="${sx(pe[0][0])}" y1="${sy(pe[0][1])}" x2="${sx(pe[1][0])}" y2="${sy(pe[1][1])}" stroke="${MUTED}" stroke-width="2" stroke-dasharray="6 6"/>`;
      if (e) g += `<line x1="${sx(e[0][0])}" y1="${sy(e[0][1])}" x2="${sx(e[1][0])}" y2="${sy(e[1][1])}" stroke="${NAVY}" stroke-width="4" stroke-linecap="round"/>`;
      AND.forEach(([x1, x2, y], i) => {
        g += `<circle cx="${sx(x1)}" cy="${sy(x2)}" r="13" fill="${y ? GOLD : SKY}"/>`;
        if (bad[i]) g += `<circle cx="${sx(x1)}" cy="${sy(x2)}" r="21" fill="none" stroke="${NAVY}" stroke-width="2.5"/>`;
        g += `<text x="${sx(x1) + 26}" y="${sy(x2) - 18}" font-size="${cur === i ? 19 : 16}" font-weight="${cur === i ? 700 : 400}" fill="${cur === i ? GOLD : MUTED}" text-anchor="middle">${i + 1}</text>`;
      });
      g += `<text x="${sx(1)}" y="${sy(0) + 42}" font-size="17" fill="${MUTED}" text-anchor="middle">1</text>
            <text x="${sx(0)}" y="${sy(0) + 42}" font-size="17" fill="${MUTED}" text-anchor="middle">0</text>
            <text x="${sx(0) - 36}" y="${sy(1) + 6}" font-size="17" fill="${MUTED}" text-anchor="middle">1</text>
            <text x="${(PX[0] + PX[1]) / 2}" y="${PY[1] + 21}" font-size="17" fill="${MUTED}" text-anchor="middle">fever →</text>
            <text transform="translate(${PX[0] - 30} ${sy(0.55)}) rotate(-90)" font-size="17" fill="${MUTED}" text-anchor="middle">fast heart →</text>`;
      svg.innerHTML = g;
      const n = bad.filter(Boolean).length;
      cap.innerHTML = `<span class="m"><i>W</i></span> = ${wt(w)}: ${n ? n + " on the wrong side" : "every patient on the right side"}<span class="sub">shaded side: the perceptron says alert${pe ? " · dashed: the line before" : ""}</span>`;
    }

    function timeline(E, finished, running) {   // finished: epochs complete; running: one under way
      const stopAt = E.findIndex(x => x.mistakes === 0);
      const nodes = [{ lab: "start", w: [s.w1, s.w2], m: null }]
        .concat(E.slice(0, stopAt >= 0 ? stopAt + 1 : E.length).map((x, k) => ({ lab: `after epoch ${k + 1}`, w: x.w, m: x.mistakes })));
      const X = k => 70 + k * 252, Y = 30;
      let g = `<defs><marker id="tl18" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="${NAVY}"/></marker></defs>`;
      for (let k = 0; k < nodes.length - 1; k++)
        g += k < finished
          ? `<line x1="${X(k) + 12}" y1="${Y}" x2="${X(k + 1) - 13}" y2="${Y}" stroke="${NAVY}" stroke-width="2.5" marker-end="url(#tl18)"/>`
          : running && k === finished
          ? `<line x1="${X(k) + 12}" y1="${Y}" x2="${X(k + 1) - 12}" y2="${Y}" stroke="${GOLD}" stroke-width="3" stroke-dasharray="7 6"/>`
          : `<line x1="${X(k) + 12}" y1="${Y}" x2="${X(k + 1) - 12}" y2="${Y}" stroke="${GREY}" stroke-width="2" stroke-dasharray="5 6"/>`;
      nodes.forEach((n, k) => {
        const on = k <= finished, col = n.m === null || n.m === 0 ? NAVY : GOLD;
        g += `<text x="${X(k)}" y="${Y - 15}" font-size="15" fill="${on ? MUTED : GREY}" text-anchor="middle">${n.lab}</text>
          <circle cx="${X(k)}" cy="${Y}" r="8" fill="${on ? col : "#fff"}" stroke="${on ? col : GREY}" stroke-width="2"/>`;
        if (on) g += `<text x="${X(k)}" y="${Y + 27}" font-size="18" font-weight="700" fill="${NAVY}" text-anchor="middle"><tspan font-family="KaTeX_Math,serif" font-style="italic" font-weight="400">W</tspan> = ${wt(n.w)}</text>`
          + (n.m === null ? `<text x="${X(k)}" y="${Y + 48}" font-size="15" fill="${MUTED}" text-anchor="middle">before any patient</text>`
            : `<text x="${X(k)}" y="${Y + 48}" font-size="15" fill="${col}" font-weight="${n.m ? 400 : 700}" text-anchor="middle">${n.m ? n.m + " wrong in this epoch" : "0 wrong: stop"}</text>`);
      });
      return `<svg class="tl" viewBox="0 0 1150 84">${g}</svg>`;
    }

    function update() {
      const E = run(s);
      const stop = E.findIndex(x => x.mistakes === 0);       // the first epoch without a mistake, or -1
      let e = step === 0 ? 0 : Math.floor((step - 1) / 4), i = step === 0 ? -1 : (step - 1) % 4;
      if (stop >= 0 && e > stop) { e = stop; i = 3; }         // it has already stopped: hold the last state
      const rows = E[e].rows, last = i === 3, finale = last && E[e].mistakes === 0;
      ep.textContent = step === 0 ? "start · one click, one patient"
        : `epoch ${e + 1} · patient ${i + 1}` + (!last ? "" : finale ? " · a whole epoch without a mistake"
          : step === STEPS ? ` · still wrong after ${EPOCHS} epochs: it needs more` : ` · end of epoch ${e + 1}: again, from patient 1`);
      tbody.innerHTML = rows.map((r, j) => {
        const done = j <= i, bad = r.err !== 0, cur = j === i;
        const cells = done ? `<td class="z">${h(r.z)}</td><td class="${bad ? "bad" : "ok"}">${r.yh}</td><td class="${bad ? "bad" : ""}">${bad ? sg(r.err) : "0"}</td>
          <td class="${bad ? "bad" : "st"}">${bad ? wt(r.after) : "stays"}</td>` : `<td class="z"></td><td></td><td></td><td></td>`;
        return `<tr class="${cur ? "cur" : ""}${cur && bad ? " bad" : ""}"><td>${j + 1}</td><td>${r.x1}</td><td>${r.x2}</td><td>${r.y}</td>${cells}</tr>`;
      }).join("");

      // the box under the table: this patient's arithmetic
      let w, prev = null, cur = -1;
      calc.className = "calc m";
      if (step === 0) {
        w = [s.w1, s.w2];
        calc.innerHTML = `<span class="w">Start from </span><i>W</i> = ${wt(w)}<span class="w">, threshold </span><i>θ</i> = ${h(s.th)}<span class="w">, step </span><i>η</i> = ${h(s.eta)}<br>
          <span class="mu">The rule: </span><i>W</i><sub>new</sub> = <i>W</i><sub>old</sub> + <i>η</i> × <span class="w">error</span> × <i>X</i><br>
          <span class="mu">One epoch = one pass over all four patients; repeat until an epoch has no mistakes</span>`;
      } else {
        const r = rows[i];
        w = r.after; prev = r.err ? r.before : null; cur = i;
        const zl = `<i>z</i> = ${h(r.before[0])} × ${r.x1} + ${par(r.before[1])} × ${r.x2} = ${h(r.z)} ${r.yh ? "≥" : "<"} <i>θ</i><span class="w">, so </span>${YH} = ${r.yh}`;
        if (finale) {
          const sep = E.findIndex(x => !wrongWith(x.w, s.th).some(Boolean));
          calc.classList.add("done");
          calc.innerHTML = `${zl}<span class="w">, and </span><i>y</i> = ${r.y}<span class="w"><b>: right</b></span><br>
            <span class="w"><b>epoch ${e + 1}: no mistakes</b>, so </span><i>W</i> <span class="w">stays at</span> ${wt(w)}<br>
            <span class="w">${sep >= 0 && sep < e ? `the line already separated after epoch ${sep + 1}; ` : ""}a whole epoch without a mistake proves it: <b class="g">stop</b></span>`;
        } else if (r.err) {
          calc.classList.add("bad");
          calc.innerHTML = `${zl}<br><span class="w">but </span><i>y</i> = ${r.y}<span class="w"><b>: wrong</b>, error </span>= ${sg(r.err)}<br>
            <i>W</i> = ${wt(r.before)} + ${h(s.eta)} × (${sg(r.err)}) × (${r.x1}, ${r.x2}) = <b class="g">${wt(r.after)}</b>`;
        } else {
          calc.innerHTML = `${zl}<br><span class="w">and </span><i>y</i> = ${r.y}<span class="w"><b>: right</b>, error </span>= 0<br>
            <span class="mu">nothing to correct: </span><i>W</i> <span class="mu">stays</span> ${wt(r.after)}`;
        }
      }
      picture(w, prev, cur);

      // the timeline: W at the start and after each finished epoch, arrows between
      hist.innerHTML = timeline(E, step === 0 ? 0 : last ? e + 1 : e, step > 0 && !last);
      root.querySelectorAll(".val").forEach(el => el.textContent = h(s[el.dataset.k]));
    }

    root.querySelectorAll(".val").forEach(el => {
      const k = el.dataset.k;
      el.addEventListener("pointerdown", ev => { ev.preventDefault(); ev.stopPropagation(); el.setPointerCapture(ev.pointerId);
        const x0 = ev.clientX, v0 = s[k];
        const move = m => { const n = Math.round((m.clientX - x0) / 6); s[k] = Math.min(LIM[k][1], Math.max(LIM[k][0], v0 + 5 * n)); update(); };
        const end = () => { el.removeEventListener("pointermove", move); el.removeEventListener("pointerup", end); };
        el.addEventListener("pointermove", move); el.addEventListener("pointerup", end); });
    });

    // the clicks: how many of this widget's fragments reveal has shown
    const sync = () => { const n = root.querySelectorAll(".f18.visible").length; if (n !== step) { step = n; update(); } };
    update();
    const slide = root.closest("section");
    if (window.Reveal && Reveal.isReady && Reveal.isReady() && slide) Reveal.syncFragments(slide);
    if (window.Reveal) ["fragmentshown", "fragmenthidden", "slidechanged", "ready"].forEach(t => Reveal.on(t, () => requestAnimationFrame(sync)));
  }

  const go = () => document.querySelectorAll("#perc18").forEach(mount);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", go); else go();
})();
