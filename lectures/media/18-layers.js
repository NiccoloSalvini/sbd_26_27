// Lecture 18 · more neurons, or another layer?
// The network on the left, which you change with − and +; on the right the 200 patients
// it learnt from and the way it classifies every point of the plane. Asked for by
// Niccolò on 26 Nov 2026, after marimo. The 18 networks (1 to 3 hidden layers, 1 to 6
// neurons in each) are fitted by animations/layers_18.py, from 30 starts each; this
// page only looks them up in media/18-layers-data.js, so nothing is trained in class.
(function () {
  const NAVY = "#002f57", GOLD = "#b8860b", MUTED = "#5f6b75", SKY = "#5f8fb4", LIGHT = "#f3f5f7", GOLDL = "#fbf1d9", GREY = "#c9d1d9";
  const css = `
  .lay18 { display:grid; grid-template-columns:470px 640px; gap:0 30px; margin-top:2px; font-family:"Libre Franklin",sans-serif;
           user-select:none; -webkit-user-select:none; }
  .lay18 .left { display:flex; flex-direction:column; gap:10px; }
  .lay18 svg.net { width:470px; height:250px; }
  .lay18 .row { display:flex; align-items:center; gap:10px; font-size:19px; color:${MUTED}; }
  .lay18 .row .n { font-weight:700; color:${NAVY}; font-size:24px; min-width:22px; text-align:center; font-variant-numeric:tabular-nums; }
  .lay18 .row .name { width:210px; }
  .lay18 button { font:700 20px "Libre Franklin",sans-serif; width:34px; height:34px; border-radius:17px; border:1.5px solid ${NAVY};
                  background:#fff; color:${NAVY}; cursor:pointer; line-height:1; padding:0; }
  .lay18 button:disabled { opacity:.3; cursor:default; }
  .lay18 .stats { display:grid; grid-template-columns:1fr auto; gap:4px 12px; font-size:19px; color:${NAVY};
                  background:${LIGHT}; border-radius:8px; padding:10px 14px; margin-top:4px; }
  .lay18 .stats b { font-size:22px; text-align:right; font-variant-numeric:tabular-nums; }
  .lay18 .stats .gold { color:${GOLD}; }
  .lay18 .plot { position:relative; width:640px; height:460px; }
  .lay18 canvas { position:absolute; }
  .lay18 svg.pl { position:absolute; left:0; top:0; width:640px; height:460px; overflow:visible; }`;
  const style = document.createElement("style"); style.textContent = css; document.head.appendChild(style);

  const XR = [15, 40], YR = [80, 180], PX = [80, 620], PY = [16, 396];
  const sx = v => PX[0] + (v - XR[0]) / (XR[1] - XR[0]) * (PX[1] - PX[0]);
  const sy = v => PY[1] - (v - YR[0]) / (YR[1] - YR[0]) * (PY[1] - PY[0]);

  function mount(root) {
    const D = window.LAYERS18; if (!D) { root.textContent = "media/18-layers-data.js did not load"; return; }
    const nets = {};
    for (const [k, v] of Object.entries(D.nets)) { const s = atob(v.p), a = new Uint8Array(s.length);
      for (let i = 0; i < s.length; i++) a[i] = s.charCodeAt(i); nets[k] = Object.assign({}, v, { q: a }); }
    const [b0, b1, NB] = D.grid.bmi, [p0, p1, NP] = D.grid.bp;
    const s = { L: 1, n: 3 };
    root.className = "lay18";
    root.innerHTML = `
      <div class="left">
        <svg class="net" viewBox="0 0 470 250"></svg>
        <div class="row"><span class="name">hidden layers</span><button type="button" data-k="L" data-d="-1">−</button><span class="n" data-o="L"></span><button type="button" data-k="L" data-d="1">+</button></div>
        <div class="row"><span class="name">neurons in each layer</span><button type="button" data-k="n" data-d="-1">−</button><span class="n" data-o="n"></span><button type="button" data-k="n" data-d="1">+</button></div>
        <div class="stats"><span>weights to learn</span><b data-o="w"></b>
          <span>right, of the 200 it learnt from</span><b data-o="r"></b>
          <span>right, of 200 new patients</span><b class="gold" data-o="f"></b></div>
      </div>
      <div class="plot"><canvas width="${PX[1] - PX[0]}" height="${PY[1] - PY[0]}" style="left:${PX[0]}px;top:${PY[0]}px;width:${PX[1] - PX[0]}px;height:${PY[1] - PY[0]}px"></canvas><svg class="pl" viewBox="0 0 640 460"></svg></div>`;
    const $ = q => root.querySelector(q), o = k => $(`[data-o="${k}"]`);
    const netSvg = $("svg.net"), plSvg = $("svg.pl"), cv = $("canvas"), ctx = cv.getContext("2d");

    // what does not change on the plot: axes and labels
    let axes = `<line x1="${PX[0]}" y1="${PY[1]}" x2="${PX[1]}" y2="${PY[1]}" stroke="${MUTED}" stroke-width="1.5"/><line x1="${PX[0]}" y1="${PY[0]}" x2="${PX[0]}" y2="${PY[1]}" stroke="${MUTED}" stroke-width="1.5"/>`;
    for (let v = 15; v <= 40; v += 5) axes += `<text x="${sx(v)}" y="${PY[1] + 24}" font-size="17" fill="${MUTED}" text-anchor="middle">${v}</text>`;
    for (let v = 80; v <= 180; v += 20) axes += `<text x="${PX[0] - 10}" y="${sy(v) + 6}" font-size="17" fill="${MUTED}" text-anchor="end">${v}</text>`;
    axes += `<text x="${(PX[0] + PX[1]) / 2}" y="${PY[1] + 50}" font-size="18" fill="${MUTED}" text-anchor="middle">BMI</text>
      <text transform="translate(22 ${(PY[0] + PY[1]) / 2}) rotate(-90)" font-size="18" fill="${MUTED}" text-anchor="middle">systolic blood pressure</text>`;
    const dots = D.train.map(([b, p, y]) => `<circle cx="${sx(b).toFixed(1)}" cy="${sy(p).toFixed(1)}" r="4.5" fill="${y ? GOLD : SKY}" stroke="#fff" stroke-width="1"/>`).join("");
    const nRisk = D.train.filter(r => r[2]).length;
    const legend = `<rect x="${PX[1] - 238}" y="${PY[0] + 6}" width="232" height="58" rx="6" fill="#fff" fill-opacity=".85"/>
      <circle cx="${PX[1] - 222}" cy="${PY[0] + 24}" r="6" fill="${GOLD}"/><text x="${PX[1] - 208}" y="${PY[0] + 30}" font-size="16" fill="${NAVY}">at risk: ${nRisk}</text>
      <circle cx="${PX[1] - 222}" cy="${PY[0] + 48}" r="6" fill="${SKY}"/><text x="${PX[1] - 208}" y="${PY[0] + 54}" font-size="16" fill="${NAVY}">not at risk: ${D.train.length - nRisk}</text>`;

    function at(i, j) { return nets[key()].q[j * NB + i] / 255; }
    const key = () => `${s.L}x${s.n}`;

    function shade() {                 // every pixel of the plot, coloured by the probability the network gives it
      const W = cv.width, H = cv.height, img = ctx.createImageData(W, H), N = nets[key()].q;
      for (let y = 0; y < H; y++) {
        const fy = (1 - y / (H - 1)) * (NP - 1), j = Math.min(NP - 2, Math.floor(fy)), ty = fy - j;
        for (let x = 0; x < W; x++) {
          const fx = x / (W - 1) * (NB - 1), i = Math.min(NB - 2, Math.floor(fx)), tx = fx - i;
          const p = ((N[j * NB + i] * (1 - tx) + N[j * NB + i + 1] * tx) * (1 - ty) + (N[(j + 1) * NB + i] * (1 - tx) + N[(j + 1) * NB + i + 1] * tx) * ty) / 255;
          const k = 4 * (y * W + x), risk = p > 0.5, a = 0.10 + 0.22 * Math.abs(p - 0.5) * 2;
          const c = risk ? [184, 134, 11] : [95, 143, 180];
          img.data[k] = 255 - (255 - c[0]) * a; img.data[k + 1] = 255 - (255 - c[1]) * a; img.data[k + 2] = 255 - (255 - c[2]) * a; img.data[k + 3] = 255;
        }
      }
      ctx.putImageData(img, 0, 0);
    }

    function contour() {               // the p = 0.5 line, by marching squares on the network's grid
      const gx = i => sx(b0 + (b1 - b0) * i / (NB - 1)), gy = j => sy(p0 + (p1 - p0) * j / (NP - 1));
      let d = "";
      const lerp = (a, b) => (0.5 - a) / (b - a);
      for (let j = 0; j < NP - 1; j++) for (let i = 0; i < NB - 1; i++) {
        const v = [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)];
        const P = [[gx(i), gy(j)], [gx(i + 1), gy(j)], [gx(i + 1), gy(j + 1)], [gx(i), gy(j + 1)]];
        const pts = [];
        for (let e = 0; e < 4; e++) { const a = v[e], b = v[(e + 1) % 4];
          if ((a > 0.5) !== (b > 0.5)) { const t = lerp(a, b), A = P[e], B = P[(e + 1) % 4];
            pts.push([A[0] + t * (B[0] - A[0]), A[1] + t * (B[1] - A[1])]); } }
        for (let m = 0; m + 1 < pts.length; m += 2) d += `M${pts[m][0].toFixed(1)},${pts[m][1].toFixed(1)} L${pts[m + 1][0].toFixed(1)},${pts[m + 1][1].toFixed(1)} `;
      }
      return `<path d="${d}" fill="none" stroke="${GOLD}" stroke-width="4" stroke-linecap="round"/>`;
    }

    function hiddenLines() {           // the straight line each first-layer neuron draws
      const out = [];
      for (const [A, B, C] of nets[key()].lines) {
        const pts = [];
        const add = (x, y) => { if (x >= XR[0] - 1e-9 && x <= XR[1] + 1e-9 && y >= YR[0] - 1e-9 && y <= YR[1] + 1e-9) pts.push([x, y]); };
        if (Math.abs(B) > 1e-12) { add(XR[0], (C - A * XR[0]) / B); add(XR[1], (C - A * XR[1]) / B); }
        if (Math.abs(A) > 1e-12) { add((C - B * YR[0]) / A, YR[0]); add((C - B * YR[1]) / A, YR[1]); }
        if (pts.length >= 2) out.push(`<line x1="${sx(pts[0][0])}" y1="${sy(pts[0][1])}" x2="${sx(pts[1][0])}" y2="${sy(pts[1][1])}" stroke="${NAVY}" stroke-width="1.6" stroke-dasharray="7 6" opacity=".55"/>`);
      }
      return out.join("");
    }

    function drawNet() {
      const cols = [50], L = s.L, n = s.n;
      for (let l = 0; l < L; l++) cols.push(L === 1 ? 235 : 140 + 190 * l / (L - 1));
      cols.push(420);
      const ys = m => Array.from({ length: m }, (_, k) => m === 1 ? 115 : 22 + 186 * k / (m - 1));
      const layers = [[75, 155], ...Array.from({ length: L }, () => ys(n)), [115]];
      let g = "";
      for (let c = 0; c + 1 < layers.length; c++) for (const ya of layers[c]) for (const yb of layers[c + 1])
        g += `<line x1="${cols[c]}" y1="${ya}" x2="${cols[c + 1]}" y2="${yb}" stroke="${c === 0 ? NAVY : GREY}" stroke-width="${c === 0 ? 1.4 : 1.6}" opacity="${c === 0 ? 0.55 : 1}"/>`;
      g += `<circle cx="${cols[0]}" cy="75" r="25" fill="${LIGHT}" stroke="${NAVY}" stroke-width="2"/><text x="${cols[0]}" y="81" font-size="16" font-weight="700" fill="${NAVY}" text-anchor="middle">BMI</text>`;
      g += `<circle cx="${cols[0]}" cy="155" r="25" fill="${LIGHT}" stroke="${NAVY}" stroke-width="2"/><text x="${cols[0]}" y="161" font-size="16" font-weight="700" fill="${NAVY}" text-anchor="middle">BP</text>`;
      for (let l = 0; l < L; l++) {
        for (const y of layers[l + 1]) g += `<circle cx="${cols[l + 1]}" cy="${y}" r="15" fill="${NAVY}"/>`;
        g += `<text x="${cols[l + 1]}" y="242" font-size="16" fill="${MUTED}" text-anchor="middle">layer ${l + 1}</text>`;
      }
      g += `<circle cx="${cols[L + 1]}" cy="115" r="28" fill="${GOLDL}" stroke="${GOLD}" stroke-width="3"/><text x="${cols[L + 1]}" y="121" font-size="16" font-weight="700" fill="${NAVY}" text-anchor="middle">risk</text>`;
      netSvg.innerHTML = g;
    }

    function update() {
      const N = nets[key()];
      drawNet(); shade();
      const ring = N.wrong.map(i => { const [b, p] = D.train[i]; return `<circle cx="${sx(b).toFixed(1)}" cy="${sy(p).toFixed(1)}" r="10" fill="none" stroke="${NAVY}" stroke-width="2.2"/>`; }).join("");
      plSvg.innerHTML = axes + hiddenLines() + contour() + dots + ring + legend;
      o("L").textContent = s.L; o("n").textContent = s.n;
      o("w").textContent = N.weights; o("r").textContent = N.right; o("f").textContent = N.fresh;
      root.querySelectorAll("button").forEach(b => { const k = b.dataset.k, v = s[k] + +b.dataset.d;
        b.disabled = k === "L" ? v < 1 || v > 3 : v < 1 || v > 6; });
    }
    root.querySelectorAll("button").forEach(b => b.addEventListener("click", () => {
      const k = b.dataset.k, v = s[k] + +b.dataset.d; if (!b.disabled) { s[k] = v; update(); } }));
    update();
  }

  const go = () => document.querySelectorAll("#layers18").forEach(mount);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", go); else go();
})();
