// Lecture 19 · the same 9 numbers, on a retina (29 Nov 2026).
// The photo of lecture 18 (Hao et al., CC BY 4.0), shrunk to 350 × 297 by
// animations/svg_19.py (media/19-retina-350.png), and the map one 3 × 3 filter makes of
// its green channel: below zero becomes 0, outside the eye is masked, and the brightest
// 0.5% sets white. The same filters and the same steps make the maps of the "stack"
// figure (_svg/19-cnn.svg).
(function () {
  const NAVY = "#002f57", GOLD = "#b8860b", MUTED = "#5f6b75", GOLDL = "#fbf1d9", GREY = "#c9d1d9";
  const css = `
  .ret19 { display:grid; grid-template-columns:470px 190px 470px; gap:0 10px; width:1150px; margin:4px auto 0;
           font-family:"Libre Franklin",sans-serif; color:${NAVY}; user-select:none; -webkit-user-select:none; }
  .ret19 canvas { width:470px; height:399px; display:block; border-radius:6px; background:#000; }
  .ret19 .lab { font-size:18px; color:${MUTED}; text-align:center; margin-bottom:6px; }
  .ret19 .mid { display:flex; flex-direction:column; align-items:center; gap:9px; padding-top:30px; }
  .ret19 button { font:600 17px "Libre Franklin",sans-serif; width:180px; border:1.5px solid ${NAVY}; background:#fff; color:${NAVY};
                  border-radius:16px; padding:4px 0; cursor:pointer; }
  .ret19 button.sel { background:${NAVY}; color:#fff; }
  .ret19 table { border-collapse:collapse; margin:8px 0 0 !important; }
  .reveal .ret19 table td { width:46px; height:46px; text-align:center !important; vertical-align:middle; padding:0 !important;
                            border:1.5px solid ${GOLD} !important; font:21px KaTeX_Main,serif; color:${NAVY}; }
  .ret19 td.pos { background:${GOLDL}; font-weight:700; }
  .ret19 td.neg { background:#e3ecf3; }
  .ret19 .n { font-size:17px; color:${MUTED}; text-align:center; line-height:1.35; }
  .ret19 .n b { color:${NAVY}; font-size:19px; }`;
  const style = document.createElement("style"); style.textContent = css; document.head.appendChild(style);

  const FILTERS = {
    v: { name: "vertical lines", k: [[1, -2, 1], [1, -2, 1], [1, -2, 1]] },
    h: { name: "horizontal lines", k: [[1, 1, 1], [-2, -2, -2], [1, 1, 1]] },
    s: { name: "bright spots", k: [[-1, -1, -1], [-1, 8, -1], [-1, -1, -1]] } };
  const MINUS = "−", sgn = v => (v < 0 ? MINUS + Math.abs(v) : "" + v);
  const th = n => n.toLocaleString("en-US").replace(/,/g, " ");

  function mount(root) {
    let fk = "v";
    root.className = "ret19";
    root.innerHTML = `
      <div><div class="lab">the photo: 350 × 297 pixels</div><canvas class="ph" width="350" height="297"></canvas></div>
      <div class="mid">${Object.entries(FILTERS).map(([k, f]) => `<button type="button" data-f="${k}">${f.name}</button>`).join("")}
        <table><tbody></tbody></table><div class="n"></div></div>
      <div><div class="lab">the map this filter makes</div><canvas class="mp" width="350" height="297"></canvas></div>`;
    const ph = root.querySelector(".ph"), mp = root.querySelector(".mp"), tb = root.querySelector("tbody"), note = root.querySelector(".n");
    const im = new Image();
    let G = null, mask = null, W = 350, H = 297;

    function prepare() {
      const cx = ph.getContext("2d"); cx.drawImage(im, 0, 0, W, H);
      const d = cx.getImageData(0, 0, W, H).data;
      G = new Float32Array(W * H); let m = new Uint8Array(W * H);
      for (let i = 0; i < W * H; i++) { G[i] = d[4 * i + 1] / 255; m[i] = d[4 * i] > 40 ? 1 : 0; }
      for (let it = 0; it < 3; it++) {                 // erode the eye's edge by 3 pixels, so its rim is not a "line"
        const n = new Uint8Array(W * H);
        for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) { const i = y * W + x;
          n[i] = m[i] & m[i - 1] & m[i + 1] & m[i - W] & m[i + W]; }
        m = n;
      }
      mask = m; draw();
    }

    function draw() {
      const k = FILTERS[fk].k;
      tb.innerHTML = k.map(r => `<tr>${r.map(v => `<td class="${v > 0 ? "pos" : v < 0 ? "neg" : ""}">${sgn(v)}</td>`).join("")}</tr>`).join("");
      root.querySelectorAll("button").forEach(b => b.classList.toggle("sel", b.dataset.f === fk));
      note.innerHTML = `the same 9 numbers,<br><b>${th((W - 2) * (H - 2))} times</b>`;
      if (!G) return;
      const R = new Float32Array(W * H), vals = [];
      for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) {
        const i = y * W + x; if (!mask[i]) continue;
        let s = 0;
        for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) s += k[a + 1][b + 1] * G[i + a * W + b];
        if (s > 0) R[i] = s;
        vals.push(R[i]);
      }
      vals.sort((a, b) => a - b);
      const top = vals[Math.floor(0.995 * (vals.length - 1))] || 1;
      const cx = mp.getContext("2d"), out = cx.createImageData(W, H);
      for (let i = 0; i < W * H; i++) {
        const v = Math.min(1, R[i] / top);
        out.data[4 * i] = 0 + 255 * v; out.data[4 * i + 1] = 47 + 208 * v; out.data[4 * i + 2] = 87 + 168 * v; out.data[4 * i + 3] = 255;
      }
      cx.putImageData(out, 0, 0);
    }

    root.querySelectorAll("button").forEach(b => b.addEventListener("click", () => { fk = b.dataset.f; draw(); }));
    im.onload = prepare;
    im.src = "media/19-retina-350.png";
    draw();
  }

  const go = () => document.querySelectorAll("#retina19").forEach(mount);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", go); else go();
})();
