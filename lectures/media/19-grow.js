// Lecture 19 · can a network draw a heart? (29 Nov 2026)
// Niccolò asked for a demo that is silly and simple but impresses: a tiny network on 2D
// points, neurons and layers added by clicking, and the boundary bending as it learns.
// Every network (a heart, a smiley, a spiral; 1 to 3 layers of 1 to 8 neurons) is trained
// beforehand by animations/grow_19.py from 16 starts; this page replays the best run from
// media/19-grow-data.js, interpolating between 48 saved moments of its training, so the
// class watches a real training run and never a bad one. Lines in the network: gold for a
// positive weight, blue for a negative one, as thick as the weight is large.
(function () {
  const NAVY = "#002f57", GOLD = "#b8860b", MUTED = "#5f6b75", SKY = "#5f8fb4", LIGHT = "#f3f5f7", GOLDL = "#fbf1d9", GREY = "#c9d1d9";
  const css = `
  .grow19 { display:grid; grid-template-columns:640px 460px; gap:0 34px; width:1134px; margin:2px auto 0; font-family:"Libre Franklin",sans-serif;
            color:${NAVY}; user-select:none; -webkit-user-select:none; }
  .grow19 .left { display:flex; flex-direction:column; gap:8px; }
  .grow19 .bar { display:flex; align-items:center; gap:8px; font-size:18px; color:${MUTED}; }
  .grow19 button { font:600 17px "Libre Franklin",sans-serif; border:1.5px solid ${NAVY}; background:#fff; color:${NAVY};
                   border-radius:16px; padding:3px 13px; cursor:pointer; }
  .grow19 button.sel { background:${NAVY}; color:#fff; }
  .grow19 button.play { margin-left:auto; border-color:${GOLD}; color:${GOLD}; }
  .grow19 button.pm { font:700 20px "Libre Franklin",sans-serif; width:34px; height:34px; border-radius:17px; padding:0; line-height:1; }
  .grow19 button:disabled { opacity:.3; cursor:default; }
  .grow19 svg.net { width:640px; height:196px; display:block; }
  .grow19 .n { font-weight:700; color:${NAVY}; font-size:24px; min-width:20px; text-align:center; font-variant-numeric:tabular-nums; }
  .grow19 .stats { display:grid; grid-template-columns:1fr auto; gap:3px 12px; font-size:19px; background:${LIGHT}; border-radius:8px; padding:8px 14px; }
  .grow19 .stats b { font-size:21px; text-align:right; font-variant-numeric:tabular-nums; }
  .grow19 .stats .gold { color:${GOLD}; }
  .grow19 .plot { position:relative; width:460px; height:460px; }
  .grow19 canvas { position:absolute; left:10px; top:10px; width:440px; height:440px; }
  .grow19 svg.pl { position:absolute; left:0; top:0; width:460px; height:460px; overflow:visible; }`;
  const style = document.createElement("style"); style.textContent = css; document.head.appendChild(style);

  const SHAPES = [["heart", "a heart"], ["smiley", "a smiley"], ["spiral", "a spiral"]];
  const GN = 110, P0 = 10, P1 = 450, DUR = 4500;
  const th = n => n.toLocaleString("en-US").replace(/,/g, " ");

  function mount(root) {
    const D = window.GROW19; if (!D) { root.textContent = "media/19-grow-data.js did not load"; return; }
    const [x0, x1] = D.xr, [y0, y1] = D.yr;
    const sx = x => P0 + (x - x0) / (x1 - x0) * (P1 - P0), sy = y => P1 - (y - y0) / (y1 - y0) * (P1 - P0);
    const s = { shape: "heart", L: 1, n: 1 };
    let anim = null, tNow = 0;
    const cache = {};
    root.className = "grow19";
    root.innerHTML = `
      <div class="left">
        <div class="bar">draw ${SHAPES.map(([k, l]) => `<button type="button" data-s="${k}">${l}</button>`).join("")}<button type="button" class="play">▶ train again</button></div>
        <svg class="net" viewBox="0 0 640 196"></svg>
        <div class="bar"><span>hidden layers</span><button type="button" class="pm" data-k="L" data-d="-1">−</button><span class="n" data-o="L"></span><button type="button" class="pm" data-k="L" data-d="1">+</button>
          <span style="margin-left:26px">neurons in each</span><button type="button" class="pm" data-k="n" data-d="-1">−</button><span class="n" data-o="n"></span><button type="button" class="pm" data-k="n" data-d="1">+</button></div>
        <div class="stats"><span>weights to learn</span><b data-o="w"></b>
          <span>training step</span><b data-o="t"></b>
          <span>right, of the 500 points it learns from</span><b data-o="r"></b>
          <span>right, of 500 points it never saw</span><b class="gold" data-o="f"></b></div>
      </div>
      <div class="plot"><canvas width="${GN}" height="${GN}"></canvas><svg class="pl" viewBox="0 0 460 460"><g class="ct"></g><g class="pts"></g><g class="ring"></g></svg></div>`;
    const $ = q => root.querySelector(q), o = k => $(`[data-o="${k}"]`);
    const netSvg = $("svg.net"), cv = $("canvas"), ctx = cv.getContext("2d"), gCt = $("g.ct"), gPts = $("g.pts"), gRing = $("g.ring");
    $("svg.pl").insertAdjacentHTML("afterbegin", `<rect x="${P0}" y="${P0}" width="${P1 - P0}" height="${P1 - P0}" fill="none" stroke="${MUTED}" stroke-width="1.5"/>`);

    // the grid every frame is evaluated on, row by row from the top
    const GX = new Float32Array(GN * GN), GY = new Float32Array(GN * GN);
    for (let j = 0; j < GN; j++) for (let i = 0; i < GN; i++) { GX[j * GN + i] = x0 + (x1 - x0) * (i + 0.5) / GN; GY[j * GN + i] = y1 - (y1 - y0) * (j + 0.5) / GN; }

    function net() {
      const key = `${s.shape}/${s.L}x${s.n}`;
      if (!cache[key]) {
        const N = D.shapes[s.shape].nets[`${s.L}x${s.n}`], b = atob(N.q), u8 = new Uint8Array(b.length);
        for (let i = 0; i < b.length; i++) u8[i] = b.charCodeAt(i);
        cache[key] = Object.assign({}, N, { q: new Int16Array(u8.buffer) });
      }
      return cache[key];
    }
    const sizes = () => [2, ...Array(s.L).fill(s.n), 1];

    function weightsAt(N, t) {                                     // t in [0, snapshots - 1], linear in between
      const K = N.steps.length, k = Math.min(K - 2, Math.floor(t)), f = Math.min(1, t - k), nw = N.weights, w = new Float32Array(nw);
      for (let i = 0; i < nw; i++) w[i] = N.q[k * nw + i] * N.scale[k] * (1 - f) + N.q[(k + 1) * nw + i] * N.scale[k + 1] * f;
      return { w, step: Math.round(N.steps[k] * (1 - f) + N.steps[k + 1] * f) };
    }

    function forward(w, X, Y, out) {                               // probability of "inside" for every point
      const sz = sizes(), n = X.length;
      let A = [X, Y], off = 0;
      for (let l = 0; l + 1 < sz.length; l++) {
        const a = sz[l], b = sz[l + 1], Z = [];
        for (let j = 0; j < b; j++) Z.push(new Float32Array(n));
        for (let j = 0; j < b; j++) { const bias = w[off + a * b + j], z = Z[j];
          for (let p = 0; p < n; p++) z[p] = bias;
          for (let i = 0; i < a; i++) { const wij = w[off + i * b + j], ai = A[i]; for (let p = 0; p < n; p++) z[p] += ai[p] * wij; } }
        off += a * b + b;
        if (l + 2 < sz.length) { for (const z of Z) for (let p = 0; p < n; p++) z[p] = Math.tanh(z[p]); A = Z; }
        else { const z = Z[0]; for (let p = 0; p < n; p++) out[p] = 1 / (1 + Math.exp(-z[p])); }
      }
      return out;
    }

    const pts = {};
    function points() {
      if (!pts[s.shape]) {
        const T = D.shapes[s.shape].train, F = D.shapes[s.shape].fresh;
        pts[s.shape] = { tx: Float32Array.from(T, r => r[0]), ty: Float32Array.from(T, r => r[1]), tl: T.map(r => r[2]),
                         fx: Float32Array.from(F, r => r[0]), fy: Float32Array.from(F, r => r[1]), fl: F.map(r => r[2]) };
      }
      return pts[s.shape];
    }

    const pg = new Float32Array(GN * GN), img = ctx.createImageData(GN, GN);
    function frame(t, final) {
      const N = net(), { w, step } = weightsAt(N, t), P = points();
      forward(w, GX, GY, pg);
      for (let i = 0; i < GN * GN; i++) {
        const p = pg[i], a = 0.12 + 0.28 * Math.abs(p - 0.5) * 2, c = p > 0.5 ? [184, 134, 11] : [95, 143, 180];
        img.data[4 * i] = 255 - (255 - c[0]) * a; img.data[4 * i + 1] = 255 - (255 - c[1]) * a; img.data[4 * i + 2] = 255 - (255 - c[2]) * a; img.data[4 * i + 3] = 255;
      }
      ctx.putImageData(img, 0, 0);
      // the p = 0.5 line, marching squares on the cell centres
      const cxp = i => P0 + (i + 0.5) * (P1 - P0) / GN; let d = "";
      for (let j = 0; j < GN - 1; j++) for (let i = 0; i < GN - 1; i++) {
        const v = [pg[j * GN + i], pg[j * GN + i + 1], pg[(j + 1) * GN + i + 1], pg[(j + 1) * GN + i]];
        const Q = [[cxp(i), cxp(j)], [cxp(i + 1), cxp(j)], [cxp(i + 1), cxp(j + 1)], [cxp(i), cxp(j + 1)]], e = [];
        for (let k = 0; k < 4; k++) { const a = v[k], b = v[(k + 1) % 4];
          if ((a > 0.5) !== (b > 0.5)) { const u = (0.5 - a) / (b - a), A = Q[k], B = Q[(k + 1) % 4]; e.push([A[0] + u * (B[0] - A[0]), A[1] + u * (B[1] - A[1])]); } }
        for (let m = 0; m + 1 < e.length; m += 2) d += `M${e[m][0].toFixed(1)},${e[m][1].toFixed(1)}L${e[m + 1][0].toFixed(1)},${e[m + 1][1].toFixed(1)}`;
      }
      gCt.innerHTML = `<path d="${d}" fill="none" stroke="${GOLD}" stroke-width="3.5" stroke-linecap="round"/>`;
      const pt = forward(w, P.tx, P.ty, new Float32Array(P.tx.length)), pf = forward(w, P.fx, P.fy, new Float32Array(P.fx.length));
      let right = 0, fresh = 0, ring = "";
      pt.forEach((p, i) => { if ((p > 0.5) === (P.tl[i] === 1)) right++; else if (final) ring += `<circle cx="${sx(P.tx[i]).toFixed(1)}" cy="${sy(P.ty[i]).toFixed(1)}" r="7" fill="none" stroke="${NAVY}" stroke-width="1.8"/>`; });
      pf.forEach((p, i) => { if ((p > 0.5) === (P.fl[i] === 1)) fresh++; });
      gRing.innerHTML = P.tl.length - right <= 60 ? ring : "";          // rings only where they can be counted
      o("w").textContent = N.weights; o("t").textContent = `${th(step)} of ${th(N.steps[N.steps.length - 1])}`;
      o("r").textContent = right; o("f").textContent = fresh;
      drawNet(w);
    }

    function drawNet(w) {
      const sz = sizes(), L = s.L, cols = [60];
      for (let l = 0; l < L; l++) cols.push(L === 1 ? 320 : 190 + 260 * l / (L - 1));
      cols.push(580);
      const ys = m => Array.from({ length: m }, (_, k) => m === 1 ? 92 : 14 + 156 * k / (m - 1));
      const lay = [[58, 126], ...Array.from({ length: L }, () => ys(s.n)), [92]];
      let g = "", off = 0;
      for (let c = 0; c + 1 < lay.length; c++) {
        const a = sz[c], b = sz[c + 1];
        lay[c].forEach((ya, i) => lay[c + 1].forEach((yb, j) => { const v = w[off + i * b + j];
          g += `<line x1="${cols[c]}" y1="${ya}" x2="${cols[c + 1]}" y2="${yb}" stroke="${v > 0 ? GOLD : SKY}" stroke-width="${(0.5 + 3.5 * Math.min(1, Math.abs(v) / 4)).toFixed(2)}" opacity="${(0.35 + 0.65 * Math.min(1, Math.abs(v) / 2)).toFixed(2)}"/>`; }));
        off += a * b + b;
      }
      g += `<circle cx="${cols[0]}" cy="58" r="22" fill="${LIGHT}" stroke="${NAVY}" stroke-width="2"/><text x="${cols[0]}" y="65" font-size="21" fill="${NAVY}" text-anchor="middle" font-family="KaTeX_Math,serif" font-style="italic">x</text>
        <circle cx="${cols[0]}" cy="126" r="22" fill="${LIGHT}" stroke="${NAVY}" stroke-width="2"/><text x="${cols[0]}" y="132" font-size="21" fill="${NAVY}" text-anchor="middle" font-family="KaTeX_Math,serif" font-style="italic">y</text>`;
      const r = s.n > 6 ? 9 : 12;
      for (let l = 0; l < L; l++) lay[l + 1].forEach(y => { g += `<circle cx="${cols[l + 1]}" cy="${y}" r="${r}" fill="${NAVY}"/>`; });
      g += `<circle cx="${cols[L + 1]}" cy="92" r="22" fill="${GOLDL}" stroke="${GOLD}" stroke-width="3"/><text x="${cols[L + 1]}" y="138" font-size="17" font-weight="700" fill="${NAVY}" text-anchor="middle">inside?</text>`;
      netSvg.innerHTML = g;
    }

    function showPoints() {
      const T = D.shapes[s.shape].train;
      gPts.innerHTML = T.map(([x, y, l]) => `<circle cx="${sx(x).toFixed(1)}" cy="${sy(y).toFixed(1)}" r="3.4" fill="${l ? GOLD : NAVY}" stroke="#fff" stroke-width=".8"/>`).join("");
    }

    function play() {
      if (anim) cancelAnimationFrame(anim);
      const K = net().steps.length - 1, t0 = performance.now();
      const tick = now => { const u = Math.min(1, (now - t0) / DUR); tNow = u * K; frame(tNow, u === 1); anim = u < 1 ? requestAnimationFrame(tick) : null; };
      anim = requestAnimationFrame(tick);
    }
    function controls() {
      o("L").textContent = s.L; o("n").textContent = s.n;
      root.querySelectorAll("button.pm").forEach(b => { const v = s[b.dataset.k] + +b.dataset.d; b.disabled = b.dataset.k === "L" ? v < 1 || v > 3 : v < 1 || v > 8; });
      root.querySelectorAll("button[data-s]").forEach(b => b.classList.toggle("sel", b.dataset.s === s.shape));
    }
    root.querySelectorAll("button.pm").forEach(b => b.addEventListener("click", () => {
      if (b.disabled) return; s[b.dataset.k] += +b.dataset.d; controls(); play(); }));
    root.querySelectorAll("button[data-s]").forEach(b => b.addEventListener("click", () => { s.shape = b.dataset.s; showPoints(); controls(); play(); }));
    $("button.play").addEventListener("click", play);

    controls(); showPoints(); frame(net().steps.length - 1, true);
    const slide = root.closest("section");
    if (window.Reveal) Reveal.on("slidechanged", e => { if (e.currentSlide === slide) play(); });
  }

  const go = () => document.querySelectorAll("#grow19").forEach(mount);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", go); else go();
})();
