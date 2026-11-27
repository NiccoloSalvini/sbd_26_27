// Lecture 18 · draw a digit, the network reads it.
// The weights are the 784-64-10 network trained by animations/mnist_18.py
// (media/18-mnist-net.js, int8). Everything runs in the page: no server, no Python.
(function () {
  const NAVY = "#002f57", GOLD = "#b8860b", MUTED = "#5f6b75";
  const css = `
  .draw18 { display:flex; gap:34px; align-items:flex-start; justify-content:center; margin-top:10px;
            font-family:"Libre Franklin",sans-serif; user-select:none; -webkit-user-select:none; }
  .draw18 .col { display:flex; flex-direction:column; align-items:center; gap:10px; }
  .draw18 .cap { font-size:18px; color:${MUTED}; text-align:center; line-height:1.25; }
  .draw18 canvas.pad { width:340px; height:340px; border:2px solid ${NAVY}; border-radius:6px;
            background:#fff; cursor:crosshair; touch-action:none; }
  .draw18 canvas.seen { width:168px; height:168px; border:1px solid #c9d1d9; image-rendering:pixelated; }
  .draw18 button { font:600 17px "Libre Franklin",sans-serif; color:#fff; background:${NAVY};
            border:0; border-radius:16px; padding:6px 18px; cursor:pointer; }
  .draw18 .bars { display:grid; grid-template-columns:22px 230px 62px; gap:5px 10px; align-items:center;
            font-size:20px; }
  .draw18 .bars .d { font-weight:700; color:${NAVY}; text-align:right; }
  .draw18 .bars .track { height:20px; background:#f3f5f7; border-radius:3px; overflow:hidden; }
  .draw18 .bars .fill { height:100%; width:0; background:#9fb3c8; transition:width .12s; }
  .draw18 .bars .p { color:${MUTED}; font-variant-numeric:tabular-nums; text-align:right; }
  .draw18 .bars .top .fill { background:${GOLD}; }
  .draw18 .bars .top.d, .draw18 .bars .top.p { color:${GOLD}; }
  .draw18 .arrow { font-size:34px; color:${MUTED}; margin-top:150px; }`;
  const style = document.createElement("style"); style.textContent = css; document.head.appendChild(style);

  function decode(b64) { const s = atob(b64), a = new Int8Array(s.length);
    for (let i = 0; i < s.length; i++) a[i] = (s.charCodeAt(i) << 24) >> 24; return a; }

  function mount(root) {
    const N = window.MNIST_NET; if (!N) { root.textContent = "media/18-mnist-net.js did not load"; return; }
    const H = N.hidden, W1 = decode(N.W1), b1 = decode(N.b1), W2 = decode(N.W2), b2 = decode(N.b2);

    root.className = "draw18";
    root.innerHTML = `
      <div class="col"><canvas class="pad" width="280" height="280" data-prevent-swipe></canvas>
        <button type="button">Clear</button>
        <div class="cap">draw one digit, 0 to 9, with the mouse</div></div>
      <div class="arrow">→</div>
      <div class="col"><canvas class="seen" width="28" height="28"></canvas>
        <div class="cap">what the network receives:<br>784 numbers, 28 × 28</div></div>
      <div class="arrow">→</div>
      <div class="col"><div class="bars"></div>
        <div class="cap">its 10 outputs: how sure it is of each digit</div></div>`;
    const pad = root.querySelector(".pad"), seen = root.querySelector(".seen"), bars = root.querySelector(".bars");
    const ctx = pad.getContext("2d"), sctx = seen.getContext("2d");
    const rows = [];
    for (let k = 0; k < 10; k++) {
      const d = document.createElement("div"); d.className = "d"; d.textContent = k;
      const t = document.createElement("div"); t.className = "track";
      const f = document.createElement("div"); f.className = "fill"; t.appendChild(f);
      const p = document.createElement("div"); p.className = "p"; p.textContent = "";
      bars.append(d, t, p); rows.push({ d, t, f, p });
    }

    // drawing
    ctx.lineWidth = 22; ctx.lineCap = "round"; ctx.lineJoin = "round"; ctx.strokeStyle = "#000";
    let down = false, last = null, queued = false;
    const at = e => { const r = pad.getBoundingClientRect();
      return [(e.clientX - r.left) * 280 / r.width, (e.clientY - r.top) * 280 / r.height]; };
    pad.addEventListener("pointerdown", e => { down = true; last = at(e); pad.setPointerCapture(e.pointerId);
      ctx.beginPath(); ctx.arc(last[0], last[1], 11, 0, 2 * Math.PI); ctx.fill(); schedule(); e.stopPropagation(); });
    pad.addEventListener("pointermove", e => { if (!down) return; const p = at(e);
      ctx.beginPath(); ctx.moveTo(last[0], last[1]); ctx.lineTo(p[0], p[1]); ctx.stroke(); last = p; schedule(); });
    const up = () => { down = false; schedule(); };
    pad.addEventListener("pointerup", up); pad.addEventListener("pointercancel", up);
    root.querySelector("button").addEventListener("click", () => { ctx.clearRect(0, 0, 280, 280); schedule(); });
    function schedule() { if (!queued) { queued = true; requestAnimationFrame(() => { queued = false; read(); }); } }

    // MNIST's own preparation: the digit fitted in a 20 x 20 box, centred by its centre of mass in 28 x 28
    function prepare() {
      const a = ctx.getImageData(0, 0, 280, 280).data;
      let x0 = 280, y0 = 280, x1 = -1, y1 = -1;
      for (let y = 0; y < 280; y++) for (let x = 0; x < 280; x++) if (a[(y * 280 + x) * 4 + 3] > 0) {
        if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
      if (x1 < 0) return null;
      const w = x1 - x0 + 1, h = y1 - y0 + 1, s = 20 / Math.max(w, h);
      const ox = (28 - w * s) / 2, oy = (28 - h * s) / 2, g = new Float32Array(784);
      for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
        const v = a[(y * 280 + x) * 4 + 3]; if (!v) continue;
        const tx = Math.floor(ox + (x - x0 + 0.5) * s), ty = Math.floor(oy + (y - y0 + 0.5) * s);
        if (tx >= 0 && tx < 28 && ty >= 0 && ty < 28) g[ty * 28 + tx] += v / 255 * s * s;
      }
      let m = 0, cx = 0, cy = 0;
      for (let i = 0; i < 784; i++) { g[i] = Math.min(1, g[i]); m += g[i]; cx += g[i] * (i % 28); cy += g[i] * Math.floor(i / 28); }
      const dx = Math.round(13.5 - cx / m), dy = Math.round(13.5 - cy / m), out = new Float32Array(784);
      for (let i = 0; i < 784; i++) { const x = i % 28 + dx, y = Math.floor(i / 28) + dy;
        if (x >= 0 && x < 28 && y >= 0 && y < 28) out[y * 28 + x] = g[i]; }
      return out;
    }

    function read() {
      const x = prepare();
      const img = sctx.createImageData(28, 28);
      for (let i = 0; i < 784; i++) { const v = x ? 255 - Math.round(255 * x[i]) : 255;
        img.data[i * 4] = img.data[i * 4 + 1] = img.data[i * 4 + 2] = v; img.data[i * 4 + 3] = 255; }
      sctx.putImageData(img, 0, 0);
      if (!x) { rows.forEach(r => { r.f.style.width = "0"; r.p.textContent = ""; r.d.className = "d"; r.p.className = "p"; r.t.className = "track"; }); return; }
      const h = new Float32Array(H);
      for (let j = 0; j < H; j++) h[j] = b1[j] * N.s_b1;
      for (let i = 0; i < 784; i++) { const v = x[i]; if (!v) continue;
        const row = i * H; for (let j = 0; j < H; j++) h[j] += v * W1[row + j] * N.s_W1; }
      const o = new Float32Array(10);
      for (let k = 0; k < 10; k++) o[k] = b2[k] * N.s_b2;
      for (let j = 0; j < H; j++) { const v = Math.max(0, h[j]); if (!v) continue;
        for (let k = 0; k < 10; k++) o[k] += v * W2[j * 10 + k] * N.s_W2; }
      const mx = Math.max(...o); let z = 0; const p = o.map(v => { const e = Math.exp(v - mx); z += e; return e; });
      let best = 0; for (let k = 0; k < 10; k++) { p[k] /= z; if (p[k] > p[best]) best = k; }
      rows.forEach((r, k) => { r.f.style.width = (100 * p[k]).toFixed(1) + "%";
        r.p.textContent = (100 * p[k]).toFixed(p[k] > 0.995 ? 0 : 1) + "%";
        const top = k === best ? " top" : ""; r.d.className = "d" + top; r.p.className = "p" + top; r.t.className = "track" + top; });
    }
    read();
  }

  const go = () => document.querySelectorAll("#draw18").forEach(mount);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", go); else go();
})();
