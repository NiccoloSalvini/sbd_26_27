// Lecture 18 · one neuron, in one picture, with numbers you can move.
// The picture of the neuron (inputs, weights, the sum, the switch, the output) with
// the marimo treatment Niccolò asked for on 26 Nov 2026: every number on it is a pill
// you drag, and everything downstream is recomputed. Two numeric inputs, temperature and
// heart rate, and a category, on oxygen or on air (the yes/no item of NEWS2, the score
// real wards use), coded 0/1, as Niccolò asked on 26 Nov 2026; invented weights. The
// switch can be a step (a perceptron), none (linear regression) or a sigmoid (logistic).
// Patient C has ordinary signs but is on oxygen: the category alone raises the alert.
(function () {
  const NAVY = "#002f57", GOLD = "#b8860b", MUTED = "#5f6b75", LIGHT = "#f3f5f7", GOLDL = "#fbf1d9", GREY = "#9aa5af";
  const css = `
  .nnum18 { position:relative; width:1150px; height:462px; margin:2px auto 0; font-family:"Libre Franklin",sans-serif;
            user-select:none; -webkit-user-select:none; }
  .nnum18 svg.bg { position:absolute; left:0; top:0; width:1150px; height:462px; overflow:visible; }
  .nnum18 .at { position:absolute; white-space:nowrap; }
  .nnum18 .lab { font-size:19px; color:${MUTED}; }
  .nnum18 .ana { font-size:16px; color:#8a96a1; }
  .nnum18 .m { font-family:KaTeX_Main,"Times New Roman",serif; color:${NAVY}; }
  .nnum18 .m i, .nnum18 i.mi { font-family:KaTeX_Math,"Times New Roman",serif; }
  .nnum18 .m sub { font-size:68%; font-style:normal; font-family:KaTeX_Main,serif; }
  .nnum18 .w { font-family:"Libre Franklin",sans-serif; font-size:18px; color:${MUTED}; }
  .nnum18 .f { font-size:30px; color:#1b2a38; }
  .nnum18 .num { font-size:23px; color:${MUTED}; }
  .nnum18 .num b, .nnum18 .out b { color:${NAVY}; }
  .nnum18 .out { font-size:23px; }
  .nnum18 .v.hl { background:${GOLDL}; border-radius:3px; }
  .nnum18 .pill { display:inline-flex; align-items:baseline; gap:6px; border:1.5px solid #c9d1d9; border-radius:18px;
                  padding:3px 12px; font-size:18px; color:${MUTED}; background:#fff; }
  .nnum18 .pill .sym { font-family:KaTeX_Math,serif; font-style:italic; color:#1b2a38; font-size:23px; }
  .nnum18 .pill .sym sub { font-family:KaTeX_Main,serif; font-style:normal; font-size:62%; }
  .nnum18 .pill .tog { font-weight:700; color:${NAVY}; border-bottom:2px dotted ${NAVY}; cursor:pointer; }
  .nnum18 .pill .val { font-weight:700; color:${NAVY}; border-bottom:2px dotted ${NAVY}; cursor:ew-resize; font-variant-numeric:tabular-nums; }
  .nnum18 .pill.in { border-color:#5f8fb4; }
  .nnum18 .pill.hl { border-color:${GOLD}; background:#fffaf0; }
  .nnum18 .ctl { position:absolute; left:0; right:0; top:424px; display:flex; justify-content:space-between; align-items:center; }
  .nnum18 .chips { display:flex; gap:8px; align-items:center; }
  .nnum18 .yh { position:relative; font-family:KaTeX_Math,"Times New Roman",serif; font-style:italic; }
  .nnum18 .yh::after { content:"ˆ"; position:absolute; left:.1em; top:-.3em; font-family:KaTeX_Main,serif; font-style:normal; }
  .nnum18 .chip { white-space:nowrap; font-size:17px; color:${NAVY}; border:1.5px solid #c9d1d9; border-radius:16px; padding:4px 12px; cursor:pointer; background:#fff; }
  .nnum18 .chip b { margin-right:5px; }
  .nnum18 .chip .r { color:${MUTED}; margin-left:6px; }
  .nnum18 .chip.on { background:${GOLDL}; border-color:${GOLD}; }
  .nnum18 .seg button { font:600 16px "Libre Franklin",sans-serif; border:1.5px solid ${NAVY}; background:#fff; color:${NAVY};
                        padding:4px 12px; cursor:pointer; border-radius:0; margin-left:-1.5px; }
  .nnum18 .seg button:first-child { border-radius:16px 0 0 16px; margin-left:0; }
  .nnum18 .seg button:last-child { border-radius:0 16px 16px 0; }
  .nnum18 .seg button.sel { background:${NAVY}; color:#fff; }
`;
  const style = document.createElement("style"); style.textContent = css; document.head.appendChild(style);

  const PATIENTS = [["A", 37.0, 80, 0], ["B", 38.9, 118, 0], ["C", 37.4, 92, 1]];   // °C, beats a minute, on oxygen
  const START = { X1: 37.0, X2: 80, X3: 0, W0: -35.0, W1: 0.8, W2: 0.05, W3: 2.0, mode: "step" };
  const DEC = { X1: 1, X2: 0, X3: 0, W0: 1, W1: 2, W2: 3, W3: 1 }, STEP = { X1: 0.1, X2: 1, W0: 0.5, W1: 0.05, W2: 0.005, W3: 0.1 };
  const LIM = { X1: [33, 42], X2: [30, 180], W0: [-60, 20], W1: [-2, 2], W2: [-0.2, 0.2], W3: [-5, 5] };
  const fmt = (v, d) => { const r = Math.abs(v) < Math.pow(10, -d) / 2 ? 0 : v; return (r < 0 ? "−" : "") + Math.abs(r).toFixed(d); };
  const par = (v, d) => (v < 0 ? "(" + fmt(v, d) + ")" : fmt(v, d));
  const V = (k, html) => `<span class="v" data-v="${k}">${html}</span>`;
  const W = t => `<span class="w">${t}</span>`;
  const YH = `<span class="yh">y</span>`;
  // positions on the 1150 x 462 stage
  const C1 = [215, 80], C2 = [215, 300], C3 = [215, 190], B = [485, 50], S = [485, 190], BOX = [760, 190], Y = [1020, 190];

  function at(x, y, html, cls, anchor, key) {
    const tx = anchor === "end" ? "-100%" : anchor === "start" ? "0" : "-50%";
    return `<div class="at ${cls || ""}"${key ? ` data-o="${key}"` : ""} style="left:${x}px;top:${y}px;transform:translate(${tx},-50%)">${html}</div>`;
  }
  function pill(k, sym, unit, input) {
    return `<span class="pill${input ? " in" : ""}" data-v="${k}">${sym ? `<span class="sym">${sym}</span>` : ""}<span class="val" data-k="${k}"></span>${unit ? `<span>${unit}</span>` : ""}</span>`;
  }
  function seg(a, b, ra, rb) {           // a line between two circles, stopping at both rims
    const dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy);
    return [a[0] + ra * dx / d, a[1] + ra * dy / d, b[0] - rb * dx / d, b[1] - rb * dy / d];
  }
  const arrowLine = p => `<line x1="${p[0]}" y1="${p[1]}" x2="${p[2]}" y2="${p[3]}" stroke="${GREY}" stroke-width="2.5" marker-end="url(#ah18n)"/>`;

  function mount(root) {
    const s = Object.assign({}, START);
    root.className = "nnum18";
    const e1 = seg(C1, S, 36, 54), e2 = seg(C2, S, 36, 54), e3 = seg(C3, S, 36, 54), eb = seg(B, S, 22, 54);
    root.innerHTML = `
      <svg class="bg" viewBox="0 0 1150 462">
        <defs><marker id="ah18n" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="${GREY}"/></marker></defs>
        ${arrowLine(e1)}${arrowLine(e2)}${arrowLine(e3)}${arrowLine(eb)}
        ${arrowLine([S[0] + 52, S[1], BOX[0] - 79, S[1]])}${arrowLine([BOX[0] + 79, S[1], Y[0] - 42, S[1]])}
        <circle cx="${C1[0]}" cy="${C1[1]}" r="34" fill="${LIGHT}" stroke="${NAVY}" stroke-width="2.5"/>
        <circle cx="${C2[0]}" cy="${C2[1]}" r="34" fill="${LIGHT}" stroke="${NAVY}" stroke-width="2.5"/>
        <circle cx="${C3[0]}" cy="${C3[1]}" r="34" fill="${LIGHT}" stroke="${NAVY}" stroke-width="2.5"/>
        <circle cx="${B[0]}" cy="${B[1]}" r="20" fill="#fff" stroke="${NAVY}" stroke-width="2"/>
        <circle cx="${S[0]}" cy="${S[1]}" r="48" fill="${NAVY}"/>
        <rect x="${BOX[0] - 75}" y="${BOX[1] - 46}" width="150" height="92" rx="8" fill="#fff" stroke="${NAVY}" stroke-width="2.5"/>
        <g class="icon"></g>
        <circle cx="${Y[0]}" cy="${Y[1]}" r="38" fill="${GOLDL}" stroke="${GOLD}" stroke-width="3"/>
      </svg>
      ${at(C1[0], C1[1], `<i>X</i><sub>1</sub>`, "m f")}${at(C2[0], C2[1], `<i>X</i><sub>2</sub>`, "m f")}${at(C3[0], C3[1], `<i>X</i><sub>3</sub>`, "m f")}
      ${at(B[0], B[1], "1", "m", "", "")}${at(S[0], S[1], `<span style="color:#fff;font-size:40px">Σ</span>`, "m")}
      ${at(Y[0], Y[1], `${YH}`, "m f")}
      ${at(C1[0], C1[1] - 56, "temperature", "lab")}${at(C2[0], C2[1] + 56, "heart rate", "lab")}
      ${at(B[0] - 32, B[1], "always 1", "lab", "end")}
      ${at(C1[0] - 48, C1[1], pill("X1", "", "°C", true), "", "end")}${at(C2[0] - 48, C2[1], pill("X2", "", "a minute", true), "", "end")}
      ${at(C3[0] - 48, C3[1], `<span class="pill in" data-v="X3"><span>on oxygen</span><span class="tog"></span><span class="m">= <b class="x3"></b></span></span>`, "", "end")}
      ${at(318, 92, pill("W1", "W<sub>1</sub>"))}${at(318, 290, pill("W2", "W<sub>2</sub>"))}${at(345, 190, pill("W3", "W<sub>3</sub>"))}${at(B[0] + 18, 108, pill("W0", "W<sub>0</sub>"), "", "start")}
      ${at(BOX[0], BOX[1] - 70, "", "lab", "", "boxlab")}
      ${at(Y[0], Y[1] - 60, "alert?", "lab")}
      ${at(610, 320, `${V("z", "<i>z</i>")} = ${V("W0", "<i>W</i><sub>0</sub>")} + ${V("W1", "<i>W</i><sub>1</sub>")}${V("X1", "<i>X</i><sub>1</sub>")} + ${V("W2", "<i>W</i><sub>2</sub>")}${V("X2", "<i>X</i><sub>2</sub>")} + ${V("W3", "<i>W</i><sub>3</sub>")}${V("X3", "<i>X</i><sub>3</sub>")}`, "m f")}
      ${at(610, 358, "", "m num", "", "sum")}
      ${at(BOX[0], BOX[1] + 72, "", "m out", "", "sw")}
      ${at(Y[0], Y[1] + 72, "", "m out", "", "y")}
      ${at(Y[0], Y[1] + 102, "", "ana", "", "kind")}
      ${at(330, 398, "dendrites: signals in, each with its weight", "ana")}${at(820, 398, "cell body adds them up; axon fires, or does not", "ana")}
      <div class="ctl"><div class="chips"><span class="lab" style="font-size:17px">patient</span></div>
        <div><span class="lab" style="font-size:17px;margin-right:8px">switch</span><span class="seg"><button type="button" data-m="step" class="sel">step</button><button type="button" data-m="none">none</button><button type="button" data-m="sigmoid">sigmoid</button></span>
</div></div>`;
    const $ = q => root.querySelector(q), $$ = q => [...root.querySelectorAll(q)], o = k => $(`[data-o="${k}"]`);
    const chips = $(".chips");
    PATIENTS.forEach(p => { const c = document.createElement("span"); c.className = "chip";
      c.innerHTML = `<b>${p[0]}</b>${p[1].toFixed(1)} °C, ${p[2]}, ${p[3] ? "oxygen" : "air"}<span class="r"></span>`;
      c.addEventListener("click", () => { s.X1 = p[1]; s.X2 = p[2]; s.X3 = p[3]; update(); }); chips.appendChild(c); });

    const score = (x1, x2, x3) => s.W0 + s.W1 * x1 + s.W2 * x2 + s.W3 * x3;
    const out = z => s.mode === "step" ? (z >= 0 ? 1 : 0) : s.mode === "none" ? z : 1 / (1 + Math.exp(-z));
    const show = y => s.mode === "step" ? String(y) : fmt(y, 2);

    function icon(z) {                  // the switch drawn in its box, the patient's z as a gold dot on it
      const x0 = BOX[0] - 55, x1 = BOX[0] + 55, lo = BOX[1] + 26, hi = BOX[1] - 26, R = 6;
      const X = t => x0 + (t + R) / (2 * R) * (x1 - x0);
      const f = t => s.mode === "step" ? (t >= 0 ? 1 : 0) : s.mode === "none" ? 0.5 + t / (2 * R) : 1 / (1 + Math.exp(-t));
      const Yv = v => lo + (hi - lo) * v;
      let d = "";
      if (s.mode === "step") d = `M${x0},${lo} L${X(0)},${lo} L${X(0)},${hi} L${x1},${hi}`;
      else for (let k = 0; k <= 40; k++) { const t = -R + 2 * R * k / 40; d += (k ? " L" : "M") + X(t).toFixed(1) + "," + Yv(f(t)).toFixed(1); }
      const zt = Math.max(-R, Math.min(R, z));
      $("g.icon").innerHTML = `<line x1="${X(0)}" y1="${hi - 8}" x2="${X(0)}" y2="${lo + 8}" stroke="#c9d1d9" stroke-width="1.5" stroke-dasharray="4 4"/>
        <path d="${d}" fill="none" stroke="${NAVY}" stroke-width="4" stroke-linejoin="round"/>
        <circle cx="${X(zt)}" cy="${Yv(Math.max(0, Math.min(1, f(zt))))}" r="7" fill="${GOLD}" stroke="#fff" stroke-width="2"/>`;
    }

    function update() {
      const z = score(s.X1, s.X2, s.X3), y = out(z);
      o("sum").innerHTML = `= ${fmt(s.W0, 1)} + ${fmt(s.W1, 2)} × ${fmt(s.X1, 1)} + ${par(s.W2, 3)} × ${fmt(s.X2, 0)} + ${par(s.W3, 1)} × ${s.X3} = <b>${fmt(z, 2)}</b>`;
      $(".tog").textContent = s.X3 ? "yes" : "no"; $(".x3").textContent = s.X3;
      if (s.mode === "step") {
        o("boxlab").innerHTML = `switch: is <i class="mi">z</i> ≥ 0 ?`;
        o("sw").innerHTML = `${fmt(z, 2)} ${z >= 0 ? "≥" : "<"} 0`;
        o("y").innerHTML = `${YH} = <b>${y}</b>${W(y ? " · alert" : " · no alert")}`;
        o("kind").textContent = "a perceptron";
      } else if (s.mode === "none") {
        o("boxlab").innerHTML = `no switch: <i class="mi">z</i> goes straight through`;
        o("sw").innerHTML = `${YH} = <i>z</i>`;
        o("y").innerHTML = `${YH} = <b>${fmt(y, 2)}</b>${W(" · a score")}`;
        o("kind").textContent = "linear regression";
      } else {
        o("boxlab").textContent = "a smooth switch: the sigmoid";
        o("sw").innerHTML = `sigmoid(${fmt(z, 2)})`;
        o("y").innerHTML = `${YH} = <b>${fmt(y, 2)}</b>${W(" · a probability")}`;
        o("kind").textContent = "logistic regression";
      }
      icon(z);
      $$(".val").forEach(e => e.textContent = fmt(s[e.dataset.k], DEC[e.dataset.k]));
      [...chips.querySelectorAll(".chip")].forEach((c, i) => { const p = PATIENTS[i];
        c.classList.toggle("on", s.X1 === p[1] && s.X2 === p[2] && s.X3 === p[3]);
        c.querySelector(".r").innerHTML = `→ <span class="m">${YH} = ${show(out(score(p[1], p[2], p[3])))}</span>`; });
    }

    $$(".val").forEach(el => {
      const k = el.dataset.k;
      el.addEventListener("pointerdown", e => { e.preventDefault(); e.stopPropagation(); el.setPointerCapture(e.pointerId);
        const x0 = e.clientX, v0 = s[k];
        const move = ev => { const n = Math.round((ev.clientX - x0) / 6);
          s[k] = Math.min(LIM[k][1], Math.max(LIM[k][0], +(v0 + n * STEP[k]).toFixed(DEC[k] + 1))); update(); };
        const stop = () => { el.removeEventListener("pointermove", move); el.removeEventListener("pointerup", stop); };
        el.addEventListener("pointermove", move); el.addEventListener("pointerup", stop); });
    });
    $(".tog").addEventListener("click", () => { s.X3 = 1 - s.X3; update(); });
    const hl = (k, on) => $$(`[data-v="${k}"]`).forEach(e => e.classList.toggle("hl", on));
    $$(".pill, .v").forEach(p => { p.addEventListener("pointerenter", () => hl(p.dataset.v, true)); p.addEventListener("pointerleave", () => hl(p.dataset.v, false)); });
    $$(".seg button").forEach(b => b.addEventListener("click", () => {
      s.mode = b.dataset.m; $$(".seg button").forEach(x => x.classList.toggle("sel", x === b)); update(); }));
    update();
  }

  const go = () => document.querySelectorAll("#neuronnum18").forEach(mount);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", go); else go();
})();
