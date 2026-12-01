// Lecture 19 · which words does this word look at? (29 Nov 2026)
// Two sentences that differ by one word, "discharge from the ward" and "discharge from
// the wound". Each word shares out its attention over the sentence (a row of the table,
// adding up to 1), and its new meaning is the mix of the words it looks at: the same
// multiply-and-add as the filter. On the right, the word map of the previous slide
// (_svg/19-words.svg, the same invented numbers): the chosen word moves from where it
// was to where the mix puts it. The weight on the last word is a pill to drag; the rest
// of the row rescales so it still adds up to 1. Weights invented; a real model learns them.
(function () {
  const NAVY = "#002f57", GOLD = "#b8860b", MUTED = "#5f6b75", LIGHT = "#f3f5f7", GOLDL = "#fbf1d9", GREY = "#c9d1d9", SKY = "#5f8fb4";
  const css = `
  .att19 { display:grid; grid-template-columns:540px 580px; gap:0 30px; width:1150px; margin:0 auto; font-family:"Libre Franklin",sans-serif;
           color:${NAVY}; user-select:none; -webkit-user-select:none; }
  .att19 .hd { display:flex; gap:8px; align-items:center; font-size:18px; color:${MUTED}; }
  .att19 button { font:600 17px "Libre Franklin",sans-serif; border:1.5px solid ${NAVY}; background:#fff; color:${NAVY};
                  border-radius:16px; padding:3px 12px; cursor:pointer; }
  .att19 button.sel { background:${NAVY}; color:#fff; }
  .att19 svg.arcs { width:540px; height:132px; display:block; overflow:visible; }
  .att19 table { border-collapse:collapse; width:540px; margin:0 !important; font-size:19px; }
  .reveal .att19 table th { font-size:17px; color:${MUTED}; font-weight:600; padding:2px 4px 5px !important; border:none !important;
                            border-bottom:1.5px solid ${GREY} !important; text-align:center !important; }
  .reveal .att19 table th.rh { text-align:right !important; }
  .reveal .att19 table td { padding:0 6px !important; height:36px; border:none !important; text-align:center !important; vertical-align:middle;
                            font-family:KaTeX_Main,serif; font-variant-numeric:tabular-nums; cursor:pointer; }
  .reveal .att19 table td.w { text-align:right !important; font-family:"Libre Franklin",sans-serif; font-size:18px; color:${MUTED}; }
  .att19 tr.sel td { background:${GOLDL}; }
  .att19 tr.sel td.w { color:${NAVY}; font-weight:700; }
  .att19 td.sum { color:${MUTED}; border-left:1.5px solid ${GREY} !important; }
  .att19 .pillrow { margin-top:10px; font-size:18px; color:${MUTED}; }
  .att19 .pill { display:inline-flex; align-items:baseline; gap:7px; border:1.5px solid ${GOLD}; border-radius:18px;
                 padding:2px 12px; background:#fffaf0; }
  .att19 .pill .val { font:700 21px KaTeX_Main,serif; color:${NAVY}; border-bottom:2px dotted ${NAVY}; cursor:ew-resize; }
  .att19 .mix { margin-top:10px; background:${LIGHT}; border-radius:8px; padding:8px 14px; font-size:19px; line-height:1.5; }
  .att19 .mix .m { font-family:KaTeX_Main,serif; }
  .att19 .mix .g { color:${GOLD}; font-weight:700; }
  .att19 svg.map { width:580px; height:450px; display:block; overflow:visible; }`;
  const style = document.createElement("style"); style.textContent = css; document.head.appendChild(style);

  // the word map: the same two invented numbers per word as WORDS in animations/svg_19.py
  const V = { ward: [0.80, 0.80], admitted: [0.66, 0.90], home: [0.92, 0.90], bed: [0.90, 0.68],
    wound: [0.20, 0.24], yellow: [0.08, 0.34], fluid: [0.30, 0.12], swollen: [0.10, 0.12],
    invoice: [0.82, 0.16], paid: [0.70, 0.08], bill: [0.93, 0.27], the: [0.10, 0.84], from: [0.22, 0.94], discharge: [0.50, 0.52] };
  const CL = { "leaving hospital": ["ward", "admitted", "home", "bed"], "a body fluid": ["wound", "yellow", "fluid", "swollen"], money: ["invoice", "paid", "bill"] };
  const LAB = { "leaving hospital": "below", "a body fluid": "above", money: "left" };          // where each halo's name goes
  // attention, row by row (who looks) over columns (at whom); each row adds up to 1
  const SENT = {
    ward: { words: ["discharge", "from", "the", "ward"],
      A: [[0.25, 0.05, 0.05, 0.65], [0.30, 0.40, 0.10, 0.20], [0.10, 0.10, 0.30, 0.50], [0.40, 0.10, 0.10, 0.40]] },
    wound: { words: ["discharge", "from", "the", "wound"],
      A: [[0.20, 0.05, 0.05, 0.70], [0.30, 0.40, 0.10, 0.20], [0.10, 0.10, 0.30, 0.50], [0.45, 0.10, 0.05, 0.40]] } };
  const MX = [60, 560], MY = [14, 400];
  const px = v => [MX[0] + v[0] * (MX[1] - MX[0]), MY[1] - v[1] * (MY[1] - MY[0])];
  const f2 = v => v.toFixed(2);
  // a text's box, roughly: Libre Franklin is about 0.56 em a letter
  const box = (x, y, t, fs, anchor) => { const w = 0.56 * fs * t.length, x0 = anchor === "end" ? x - w : anchor === "start" ? x : x - w / 2;
    return [x0, y - 0.8 * fs, x0 + w, y + 0.25 * fs]; };
  const overlap = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]));

  function mount(root) {
    let sk = "ward", sel = 0;
    const A = { ward: SENT.ward.A.map(r => r.slice()), wound: SENT.wound.A.map(r => r.slice()) };
    root.className = "att19";
    root.innerHTML = `
      <div>
        <div class="hd">change one word: discharge from the <button type="button" data-s="ward">ward</button><button type="button" data-s="wound">wound</button></div>
        <svg class="arcs" viewBox="0 0 540 132"></svg>
        <table><thead></thead><tbody></tbody></table>
        <div class="pillrow"></div>
        <div class="mix"></div>
      </div>
      <svg class="map" viewBox="0 0 580 450"></svg>`;
    const $ = q => root.querySelector(q);
    const arcs = $("svg.arcs"), thead = $("thead"), tbody = $("tbody"), pillrow = $(".pillrow"), mix = $(".mix"), map = $("svg.map");

    let base = "";
    const HALO = [];
    for (const [name, ws] of Object.entries(CL)) {
      const P = ws.map(w => px(V[w])), cx = P.reduce((s, p) => s + p[0], 0) / P.length, cy = P.reduce((s, p) => s + p[1], 0) / P.length;
      const r = Math.max(...P.map(p => Math.hypot(p[0] - cx, p[1] - cy))) + 30;
      const at = LAB[name], lx = at === "left" ? cx - r - 6 : cx, ly = at === "below" ? cy - 6 + r + 20 : at === "above" ? cy - 6 - r - 6 : cy;
      HALO.push(box(lx, ly, name, 17, at === "left" ? "end" : "middle"));
      base += `<circle cx="${cx}" cy="${cy - 6}" r="${r}" fill="${GOLDL}" opacity=".7"/>
        <text x="${lx}" y="${ly}" font-size="17" font-weight="700" fill="${GOLD}" text-anchor="${at === "left" ? "end" : "middle"}">${name}</text>`;
    }
    base += `<line x1="${MX[0]}" y1="${MY[1]}" x2="${MX[1]}" y2="${MY[1]}" stroke="${MUTED}" stroke-width="1.5"/><line x1="${MX[0]}" y1="${MY[0]}" x2="${MX[0]}" y2="${MY[1]}" stroke="${MUTED}" stroke-width="1.5"/>
      <text x="${(MX[0] + MX[1]) / 2}" y="${MY[1] + 30}" font-size="17" fill="${MUTED}" text-anchor="middle">number 1</text>
      <text transform="translate(${MX[0] - 20} ${(MY[0] + MY[1]) / 2}) rotate(-90)" font-size="17" fill="${MUTED}" text-anchor="middle">number 2</text>
      <defs><marker id="ah19a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="${GOLD}"/></marker></defs>`;

    function update() {
      const S = SENT[sk], a = A[sk], words = S.words, row = a[sel], who = words[sel], last = words[3];
      // arcs from the chosen word to every word, as thick as its weight
      const cx = [70, 200, 310, 440];
      let g = "";
      words.forEach((w, j) => {
        if (j !== sel) { const mid = (cx[sel] + cx[j]) / 2, hgt = 12 + 22 * Math.abs(j - sel);
          g += `<path d="M ${cx[sel]} 92 Q ${mid} ${92 - 2 * hgt} ${cx[j]} 92" fill="none" stroke="${GOLD}" stroke-width="${(1 + 14 * row[j]).toFixed(1)}" stroke-linecap="round" opacity="${(0.35 + 0.65 * row[j]).toFixed(2)}"/>
            <text x="${mid}" y="${92 - hgt + 6}" font-size="18" fill="${NAVY}" text-anchor="middle" font-family="KaTeX_Main,serif" font-weight="700" stroke="#fff" stroke-width="5" paint-order="stroke">${f2(row[j])}</text>`; }
      });
      words.forEach((w, j) => {
        const wd = 20 + 10.5 * w.length;
        g += `<rect x="${cx[j] - wd / 2}" y="96" width="${wd}" height="34" rx="6" fill="${j === sel ? GOLD : LIGHT}" stroke="${j === sel ? GOLD : NAVY}" stroke-width="1.5" style="cursor:pointer" data-j="${j}"/>
          <text x="${cx[j]}" y="119" font-size="19" fill="${j === sel ? "#fff" : NAVY}" text-anchor="middle" font-weight="${j === sel ? 700 : 400}" pointer-events="none">${w}</text>`;
      });
      arcs.innerHTML = g;
      thead.innerHTML = `<tr><th class="rh">looks at →</th>${words.map(w => `<th>${w}</th>`).join("")}<th>total</th></tr>`;
      tbody.innerHTML = a.map((r, i) => `<tr class="${i === sel ? "sel" : ""}" data-i="${i}"><td class="w">${words[i]}</td>${r.map(v => `<td>${f2(v)}</td>`).join("")}<td class="sum">${f2(r.reduce((s, v) => s + v, 0))}</td></tr>`).join("");
      pillrow.querySelector(".who").textContent = who; pillrow.querySelector(".last").textContent = last;
      pillrow.querySelector(".val").textContent = f2(row[3]);
      // the mix
      const nv = [0, 0]; words.forEach((w, j) => { nv[0] += row[j] * V[w][0]; nv[1] += row[j] * V[w][1]; });
      const near = Object.entries(CL).map(([n, ws]) => { const c = ws.reduce((s, w) => [s[0] + V[w][0] / ws.length, s[1] + V[w][1] / ws.length], [0, 0]);
        return [n, Math.hypot(nv[0] - c[0], nv[1] - c[1])]; }).sort((p, q) => p[1] - q[1])[0];
      const terms = words.map((w, j) => `<span class="m">${f2(row[j])} ×</span> ${w}`);
      mix.innerHTML = `<b>${who}</b>, now <span class="m">=</span> ${terms.slice(0, 2).join(' <span class="m">+</span> ')}<br><span class="m">+</span> ${terms.slice(2).join(' <span class="m">+</span> ')}<br><span class="m">= <span class="g">(${f2(nv[0])}, ${f2(nv[1])})</span></span>
        <span style="color:${MUTED}"> · ${near[1] < 0.2 ? `among <b style="color:${GOLD}">${near[0]}</b>` : "still between meanings"}</span>`;
      // the map
      let m = base;
      for (const [w, v] of Object.entries(V)) {
        const [x, y] = px(v), inS = words.includes(w), me = w === who;
        m += `<circle cx="${x}" cy="${y}" r="${me ? 7 : 5.5}" fill="${me ? GOLD : w === "the" || w === "from" ? MUTED : NAVY}" opacity="${inS || me ? 1 : 0.55}"/>
          <text x="${x}" y="${y - 11}" font-size="17" fill="${me ? GOLD : NAVY}" text-anchor="middle" font-weight="${inS ? 700 : 400}" opacity="${inS || me ? 1 : 0.6}">${w}</text>`;
      }
      const [x0, y0] = px(V[who]), [x1, y1] = px(nv);
      if (Math.hypot(x1 - x0, y1 - y0) > 12) m += `<line x1="${x0}" y1="${y0}" x2="${x1 + (x0 - x1) * 12 / Math.hypot(x1 - x0, y1 - y0)}" y2="${y1 + (y0 - y1) * 12 / Math.hypot(x1 - x0, y1 - y0)}" stroke="${GOLD}" stroke-width="3.5" marker-end="url(#ah19a)"/>`;
      // the label goes where it covers nothing: no word, no halo name, not the arrow
      const obst = HALO.slice();
      for (const [w, v] of Object.entries(V)) { const [x, y] = px(v); obst.push([x - 7, y - 7, x + 7, y + 7]); obst.push(box(x, y - 11, w, 17, "middle")); }
      for (let t = 0; t <= 1; t += 0.1) { const x = x0 + t * (x1 - x0), y = y0 + t * (y1 - y0); obst.push([x - 4, y - 4, x + 4, y + 4]); }
      const txt = `${who}, now`;
      let best = null;
      [[0, 32, "middle"], [0, -18, "middle"], [16, 6, "start"], [-16, 6, "end"], [14, -12, "start"], [-14, -12, "end"], [14, 24, "start"], [-14, 24, "end"]]
        .forEach(([dx, dy, an], k) => {
          const b = box(x1 + dx, y1 + dy, txt, 18, an);
          let sc = k * 2 + obst.reduce((s, o) => s + overlap(b, o), 0);
          if (b[0] < 0 || b[2] > 580 || b[1] < 0 || b[3] > 450) sc += 1e5;
          if (!best || sc < best[0]) best = [sc, x1 + dx, y1 + dy, an];
        });
      const [, lx, ly, la] = best;
      m += `<circle cx="${x1}" cy="${y1}" r="10" fill="${GOLD}" stroke="#fff" stroke-width="2"/>
        <text x="${lx}" y="${ly}" font-size="18" font-weight="700" fill="${GOLD}" text-anchor="${la}" stroke="#fff" stroke-width="4" paint-order="stroke">${who}, now</text>`;
      map.innerHTML = m;
      root.querySelectorAll("button[data-s]").forEach(b => b.classList.toggle("sel", b.dataset.s === sk));
    }

    pillrow.innerHTML = `how much <b class="who" style="color:${NAVY}"></b> looks at <b class="last" style="color:${NAVY}"></b>: <span class="pill"><span class="val"></span></span>`;
    {
      const el = pillrow.querySelector(".val");
      el.addEventListener("pointerdown", ev => { ev.preventDefault(); ev.stopPropagation(); el.setPointerCapture(ev.pointerId);
        const x0 = ev.clientX, row = A[sk][sel], v0 = row[3], rest = row.slice(0, 3), rs = rest.reduce((s, v) => s + v, 0);
        const move = mv => {
          const v = Math.min(0.97, Math.max(0, Math.round((v0 + (mv.clientX - x0) / 400) * 100) / 100));
          const scale = (1 - v) / (rs || 1);
          const nr = rest.map(r => Math.round(r * scale * 100) / 100);
          nr[0] = Math.max(0, Math.round((1 - v - nr[1] - nr[2]) * 100) / 100);   // round so the row still adds up to 1.00
          A[sk][sel] = [...nr, Math.round((1 - nr[0] - nr[1] - nr[2]) * 100) / 100]; update(); };
        const end = () => { el.removeEventListener("pointermove", move); el.removeEventListener("pointerup", end); };
        el.addEventListener("pointermove", move); el.addEventListener("pointerup", end); });
    }

    root.querySelectorAll("button[data-s]").forEach(b => b.addEventListener("click", () => { sk = b.dataset.s; update(); }));
    tbody.addEventListener("click", e => { const tr = e.target.closest("tr"); if (tr) { sel = +tr.dataset.i; update(); } });
    arcs.addEventListener("click", e => { const r = e.target.closest("[data-j]"); if (r) { sel = +r.dataset.j; update(); } });
    update();
  }

  const go = () => document.querySelectorAll("#attention19").forEach(mount);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", go); else go();
})();
