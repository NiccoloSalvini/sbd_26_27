"""Lecture 18 as click-through slides (26 Nov 2026). Niccolò asked for the seven
manim clips of lecture 18 to become slides the lecturer advances click by click
(see deck 17). This script draws them as inline SVG, one file per figure, with
<g class="fragment"> groups for the clicks, from the same data, seeds and fits
as scenes_18a.py / scenes_18b.py, so every number on a slide is computed here.

    cd animations && .venv/bin/python svg_18.py      # writes ../lectures/_svg/18-*.svg

The deck pulls each file in with {{< include _svg/18-name.svg >}}. Files under
an underscore folder are not rendered or copied by Quarto.
"""
import re
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

OUT = Path(__file__).resolve().parent.parent / "lectures" / "_svg"
OUT.mkdir(exist_ok=True)

NAVY, GOLD, MUTED, LIGHT, GREY, SKY, GOLDL = (
    "#002f57", "#b8860b", "#5f6b75", "#f3f5f7", "#c9d1d9", "#5f8fb4", "#fbf1d9")
MINUS = "−"


# ---------------------------------------------------------------- svg helpers
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def num(v, nd=2):
    s = f"{v:.{nd}f}"
    if s.startswith("-"):
        s = MINUS + s[1:]
    return s


def svg(w, h, maxh, body):
    head = (f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" '
            f'font-family="Libre Franklin, sans-serif" font-size="19" text-anchor="middle" '
            f'style="width:100%;max-height:{maxh}px;display:block;margin:0 auto">')
    return head + "\n" + "\n".join(b for b in body if b) + "\n</svg>\n"


SUBS = dict(zip("₀₁₂₃₄₅₆₇₈₉", "0123456789"))


def subscripts(s, size):
    """Libre Franklin has no subscript digits: draw X₁ as X with a lowered small 1."""
    dy, out, low = max(3, round(size * 0.28)), "", False
    for ch in s:
        if ch in SUBS:
            out += f'<tspan font-size="{round(size * 0.68)}" dy="{dy if not low else 0}">{SUBS[ch]}</tspan>'
            low = True
        else:
            if low:
                out += f'<tspan dy="{-dy}">{ch}</tspan>'
                low = False
            else:
                out += ch
    return out


def text(x, y, s, size=19, fill=NAVY, anchor="middle", weight=None, raw=False, extra=""):
    w = f' font-weight="{weight}"' if weight else ""
    a = "" if anchor == "middle" else f' text-anchor="{anchor}"'
    body = s if raw else subscripts(esc(s), size)
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}"{a}{w}{extra}>'
            f'{body}</text>')


MATH_V = 'font-family="KaTeX_Math, Times New Roman, serif" font-style="italic"'
MATH_N = 'font-family="KaTeX_Main, Times New Roman, serif"'
WORD = 'font-family="Libre Franklin, sans-serif"'
TOK = re.compile(r"\{\*?[^}]*\}|[A-Za-zŷθη](?:_\{[^}]*\}|[₀-₉])?|[^{A-Za-zŷθη]+")


def mtext(x, y, s, size=21, fill=NAVY, anchor="middle", extra=""):
    """A line of math as the slides' KaTeX sets it: one-letter symbols italic (KaTeX_Math),
    numbers and signs upright (KaTeX_Main), {words} in Libre Franklin, {*words} bold.
    X₁ and W_{new} get a lowered small index."""
    out, back, dy = [], 0, max(3, round(size * 0.25))

    def span(attrs, t, shift=0):
        nonlocal back
        d = shift + back
        back = 0
        return f'<tspan {attrs}{f" dy=\"{d}\"" if d else ""}>{esc(t)}</tspan>'

    for t in TOK.findall(s):
        if t.startswith("{"):
            bold = t.startswith("{*")
            out.append(span(WORD + (' font-weight="700"' if bold else ""), t[2 if bold else 1:-1]))
        elif re.fullmatch(r"[A-Za-zŷθη](?:_\{[^}]*\}|[₀-₉])?", t):
            out.append(span(MATH_V, t[0]))
            if len(t) > 1:
                sub = SUBS.get(t[1], t[3:-1])
                out.append(span(f'{MATH_N} font-size="{round(size * 0.7)}"', sub, dy))
                back = -dy
        else:
            out.append(span(MATH_N, t))
    a = "" if anchor == "middle" else f' text-anchor="{anchor}"'
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}"{a}{extra}>' + "".join(out) + "</text>"


def line(x1, y1, x2, y2, stroke=NAVY, width=2, dash=None, extra=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" '
            f'stroke-width="{width}"{d} stroke-linecap="round"{extra}/>')


def circle(x, y, r, fill=NAVY, stroke=None, width=2, extra=""):
    s = f' stroke="{stroke}" stroke-width="{width}"' if stroke else ""
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}"{s}{extra}/>'


def path(points, stroke=NAVY, width=3, fill="none", close=False, dash=None, extra=""):
    if not len(points):
        return ""
    d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in points) + (" Z" if close else "")
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"{da} '
            f'stroke-linejoin="round" stroke-linecap="round"{extra}/>')


def frag(*content, idx=None, cls="fragment"):
    i = f' data-fragment-index="{idx}"' if idx is not None else ""
    return f'<g class="{cls}"{i}>' + "".join(c for c in content if c) + "</g>"


def arrow(x1, y1, x2, y2, stroke=MUTED, width=2.5, head=11):
    ang = np.arctan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * np.cos(ang), y2 - head * np.sin(ang)
    px, py = -np.sin(ang) * head * 0.5, np.cos(ang) * head * 0.5
    return (line(x1, y1, bx, by, stroke, width) +
            f'<polygon points="{x2:.1f},{y2:.1f} {bx + px:.1f},{by + py:.1f} {bx - px:.1f},{by - py:.1f}" fill="{stroke}"/>')


class Ax:
    """Data coordinates to SVG pixels, with a left and a bottom axis."""

    def __init__(self, xr, yr, px, py):
        self.xr, self.yr, self.px, self.py = xr, yr, px, py

    def p(self, x, y):
        X = self.px[0] + (x - self.xr[0]) / (self.xr[1] - self.xr[0]) * (self.px[1] - self.px[0])
        Y = self.py[1] - (y - self.yr[0]) / (self.yr[1] - self.yr[0]) * (self.py[1] - self.py[0])
        return X, Y

    def frame(self, xt, yt, xlab, ylab, xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:g}", size=17):
        x0, x1 = self.px
        y0, y1 = self.py
        out = [line(x0, y1, x1, y1, MUTED, 1.5), line(x0, y0, x0, y1, MUTED, 1.5)]
        for v in xt:
            X, _ = self.p(v, self.yr[0])
            out += [line(X, y1, X, y1 + 6, MUTED, 1.5), text(X, y1 + 26, xfmt(v), size, MUTED)]
        for v in yt:
            _, Y = self.p(self.xr[0], v)
            out += [line(x0 - 6, Y, x0, Y, MUTED, 1.5), text(x0 - 12, Y + 6, yfmt(v), size, MUTED, "end")]
        out.append(text((x0 + x1) / 2, y1 + 56, xlab, 18, MUTED))
        cy = (y0 + y1) / 2
        out.append(text(x0 - 62, cy, ylab, 18, MUTED, extra=f' transform="rotate(-90 {x0 - 62:.1f} {cy:.1f})"'))
        return "\n".join(out)

    def cline(self, a, b, c, **kw):
        """The line a*x + b*y = c, clipped to the plot box."""
        pts = []
        for x in self.xr:
            if abs(b) > 1e-12:
                yv = (c - a * x) / b
                if self.yr[0] - 1e-9 <= yv <= self.yr[1] + 1e-9:
                    pts.append((x, yv))
        for yv in self.yr:
            if abs(a) > 1e-12:
                x = (c - b * yv) / a
                if self.xr[0] - 1e-9 <= x <= self.xr[1] + 1e-9:
                    pts.append((x, yv))
        if len(pts) < 2:
            return ""
        p, q = max(((p, q) for p in pts for q in pts), key=lambda pq: np.hypot(pq[0][0] - pq[1][0], pq[0][1] - pq[1][1]))
        return line(*self.p(*p), *self.p(*q), **kw)

    def contour(self, f, nx=140, ny=110, **kw):
        """The zero line of f(x, y) (vectorised), by marching squares, as joined polylines."""
        xs = np.linspace(*self.xr, nx)
        ys = np.linspace(*self.yr, ny)
        XX, YY = np.meshgrid(xs, ys)
        F = f(np.c_[XX.ravel(), YY.ravel()]).reshape(ny, nx)
        segs = []

        def cross(i0, j0, i1, j1):
            a, b = F[i0, j0], F[i1, j1]
            t = a / (a - b)
            return (xs[j0] + t * (xs[j1] - xs[j0]), ys[i0] + t * (ys[i1] - ys[i0]))
        for i in range(ny - 1):
            for j in range(nx - 1):
                corners = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
                pts = []
                for k in range(4):
                    (a0, b0), (a1, b1) = corners[k], corners[(k + 1) % 4]
                    if (F[a0, b0] > 0) != (F[a1, b1] > 0):
                        pts.append(cross(a0, b0, a1, b1))
                if len(pts) == 2:
                    segs.append((pts[0], pts[1]))
                elif len(pts) == 4:
                    segs += [(pts[0], pts[1]), (pts[2], pts[3])]
        # join segments that share an end point into polylines
        key = lambda p: (round(p[0], 9), round(p[1], 9))
        ends = {}
        for n, (a, b) in enumerate(segs):
            ends.setdefault(key(a), []).append(n)
            ends.setdefault(key(b), []).append(n)
        used, lines_ = set(), []
        for n in range(len(segs)):
            if n in used:
                continue
            used.add(n)
            chain = [segs[n][0], segs[n][1]]
            for direction in (1, 0):
                while True:
                    tip = chain[-1] if direction else chain[0]
                    nxt = [m for m in ends.get(key(tip), []) if m not in used]
                    if not nxt:
                        break
                    m = nxt[0]
                    used.add(m)
                    a, b = segs[m]
                    new = b if key(a) == key(tip) else a
                    chain.append(new) if direction else chain.insert(0, new)
            lines_.append(chain)
        return "".join(path([self.p(*q) for q in ch], **kw) for ch in lines_ if len(ch) > 2)


def save(name, s):
    (OUT / f"18-{name}.svg").write_text(s)
    print(f"  wrote _svg/18-{name}.svg ({len(s) // 1024} kB)")


def sig(z):
    return 1 / (1 + np.exp(-z))


# ================================================================ 1. a network's parts
# "One straight line is not enough" and "A hidden layer, in one picture" were cut on
# 26 Nov 2026 (the layers widget, media/18-layers.js, says both); scenes_18a.py keeps
# the ward patients and the line search they used.


# ================================================================ 3. the AND gate
# The perceptron's run on AND (by hand, the moving weights, the four epochs) is one
# slide drawn live by lectures/media/18-perceptron.js, from the same start
# W = (0.3, -0.1), threshold 0.25, eta 0.1.


# Gradient descent (L(W) = (W - 2)^2) is drawn live by lectures/media/18-gd.js,
# the neuron by media/18-neuron-num.js: one slide each, with numbers to drag.


# ================================================================ 2b. a network, part by part
def fig_parts():
    """The digit reader's anatomy before one neuron is opened up (Niccolò, 26 Nov 2026):
    the data (one test digit, the 7 of the pixel slide) going in pixel by pixel, the
    input, hidden and output layers, the lines as weights, then a zoom on one circle.
    Drawn small: 7 of the 784 inputs, 5 of the 64 hidden neurons, all 10 outputs."""
    from mnist_18 import images
    img = images("t10k-images-idx3-ubyte.gz")[0]          # the first test digit, a 7
    DX, DY, CS = 15, 112, 5                                 # the digit: 28 x 28 squares of 5 px
    IN, HID, OUT, PX = 275, 500, 725, 815
    ins = [(IN, y) for y in (48, 86, 124, 162, 242, 280, 318)]
    hid = [(HID, y) for y in (66, 122, 178, 262, 318)]
    outs = [(OUT, 36 + 32 * k) for k in range(10)]
    b = [f'<rect x="{DX + c * CS}" y="{DY + r * CS}" width="{CS}" height="{CS}" fill="rgb({255 - v},{255 - v},{255 - v})"/>'
         for r in range(28) for c in range(28) for v in [int(img[r, c])]]
    b.append(f'<rect x="{DX}" y="{DY}" width="{28 * CS}" height="{28 * CS}" fill="none" stroke="{GREY}" stroke-width="1.5"/>')
    picked = [(3, 6), (7, 20), (8, 14), (12, 17), (17, 12), (22, 10), (25, 22)]   # one pixel for each input drawn
    for (r, c), q in zip(picked, ins):
        x, y = DX + c * CS + CS / 2, DY + r * CS + CS / 2
        b += [line(x, y, q[0] - 13, q[1], GOLD, 1.3, extra=' opacity="0.8"'),
              f'<rect x="{DX + c * CS - 1}" y="{DY + r * CS - 1}" width="{CS + 2}" height="{CS + 2}" fill="none" stroke="{GOLD}" stroke-width="1.8"/>']
    b += [line(*a, *c, GREY, 1) for a in ins for c in hid] + [line(*a, *c, GREY, 1) for a in hid for c in outs]
    b.append(frag(*[line(*a, *c, NAVY, 1.4, extra=' opacity="0.55"') for a in ins for c in hid],
                  *[line(*a, *c, NAVY, 1.4, extra=' opacity="0.55"') for a in hid for c in outs],
                  text(PX, 48, "each line is a weight:", 20, NAVY, "start", "700"),
                  text(PX, 74, "50 890 of them, learnt from", 19, NAVY, "start"),
                  text(PX, 98, "60 000 digits like this one,", 19, NAVY, "start"),
                  text(PX, 122, "each with its right answer", 19, NAVY, "start"), idx=1))
    b += [circle(*q, 12, LIGHT, NAVY, 2) for q in ins]
    b += [circle(*q, 17, "#fff", NAVY, 2.5) for q in hid]
    b += [circle(*q, 12, GOLD if k == 7 else "#fff", GOLD if k == 7 else NAVY, 2) for k, q in enumerate(outs)]
    b += [text(OUT + 22, q[1] + 6, k, 17, GOLD if k == 7 else MUTED, "start", "700" if k == 7 else None) for k, q in enumerate(outs)]
    b.append(text(OUT + 40, outs[7][1] + 6, "← its answer", 16, GOLD, "start", "700"))
    b += [text(IN, 210, "⋮", 26, MUTED), text(HID, 228, "⋮", 26, MUTED)]
    b += [text(DX + 70, 384, "the data", 20, GOLD, weight="700"), text(DX + 70, 410, "one digit, 784 numbers", 18, MUTED),
          text(IN, 384, "input layer", 20, NAVY, weight="700"), text(IN, 410, "784: one per pixel", 18, MUTED),
          text(HID, 384, "hidden layer", 20, NAVY, weight="700"), text(HID, 410, "64 neurons", 18, MUTED),
          text(OUT, 384, "output layer", 20, NAVY, weight="700"), text(OUT, 410, "10: one per digit", 18, MUTED)]
    b.append(frag(text(PX, 166, "hidden:", 20, NAVY, "start", "700"),
                  text(PX, 192, "not in the data, not in the", 19, NAVY, "start"),
                  text(PX, 216, "answer: the network's own", 19, NAVY, "start"),
                  text(PX, 240, "in-between features", 19, NAVY, "start"), idx=2))
    b.append(frag(text(PX, 300, "this shape: a multilayer", 20, NAVY, "start", "700"),
                  text(PX, 326, "perceptron (MLP). Many", 19, NAVY, "start"),
                  text(PX, 350, "hidden layers: deep learning", 19, NAVY, "start"), idx=3))
    b.append(frag(circle(*hid[1], 27, "none", GOLD, 3.5),
                  text(PX, 402, "next: one circle, up close", 20, GOLD, "start", "700"), idx=4))
    save("parts", svg(1100, 420, 430, b))


# ================================================================ 7. patients by BMI and pressure
# Used by the overfitting figure here and by layers_18.py (the layers widget).
def patients(rng, n):
    out = []
    while len(out) < n:
        bmi, s = rng.normal(26, 5.5), rng.normal(128, 24)
        if 15.5 < bmi < 39.5 and 82 < s < 178:
            out.append((bmi, s))
    X = np.array(out)
    risk = ((X[:, 0] - 25.5) / 7.0) ** 2 + ((X[:, 1] - 126) / 30) ** 2 > 1
    return X, risk.astype(float)


MU, SD = np.array([26.0, 128.0]), np.array([5.5, 24.0])


# ================================================================ 8. overfitting
def fig_overfit():
    H, T, LR = 40, 600, 0.01
    rng = np.random.default_rng(8)
    Xtr, ytr = patients(rng, 50)
    Xte, yte = patients(rng, 100)
    flipped = rng.choice(len(ytr), 6, replace=False)
    ytr[flipped] = 1 - ytr[flipped]
    Ztr, Zte = (Xtr - MU) / SD, (Xte - MU) / SD
    r = np.random.default_rng(7)
    params = [r.normal(0, 1, (2, H)), r.normal(0, 1, H), r.normal(0, 0.1, H), np.zeros(1)]
    m = [np.zeros_like(p) for p in params]
    v = [np.zeros_like(p) for p in params]

    def fwd(Zs, P):
        A = np.tanh(Zs @ P[0] + P[1])
        return A, sig(A @ P[2] + P[3][0])

    def ce(p, yy):
        p = np.clip(p, 1e-9, 1 - 1e-9)
        return -np.mean(yy * np.log(p) + (1 - yy) * np.log(1 - p))
    tr, te, wtr, wte = [], [], [], []
    for t in range(T + 1):
        _, ptr = fwd(Ztr, params)
        _, pte = fwd(Zte, params)
        tr.append(ce(ptr, ytr)); te.append(ce(pte, yte))
        wtr.append(int(((ptr > 0.5) != (ytr > 0.5)).sum())); wte.append(int(((pte > 0.5) != (yte > 0.5)).sum()))
        if t == T:
            break
        A, p = fwd(Ztr, params)
        g = (p - ytr) / len(ytr)
        dA = np.outer(g, params[2]) * (1 - A ** 2)
        grads = [Ztr.T @ dA, dA.sum(0), A.T @ g, np.array([g.sum()])]
        for i in range(4):
            m[i] = 0.9 * m[i] + 0.1 * grads[i]
            v[i] = 0.999 * v[i] + 0.001 * grads[i] ** 2
            params[i] = params[i] - LR * (m[i] / (1 - 0.9 ** (t + 1))) / (np.sqrt(v[i] / (1 - 0.999 ** (t + 1))) + 1e-8)
    t_star = int(np.argmin(te))
    t_zero = next(t for t in range(T + 1) if wtr[t] == 0)
    ymax = float(np.ceil(max(te) * 2) / 2)
    ax = Ax((0, T), (0, ymax), (95, 640), (16, 360))
    b = [ax.frame([0, 100, 200, 300, 400, 500, 600], list(np.arange(0, ymax + 0.01, 0.5)), "iterations of gradient descent",
                  "error (cross-entropy)", yfmt=lambda v: f"{v:.1f}")]
    PX = 690
    w = 3 * H + (H + 1)
    b += [text(PX, 40, f"{H} hidden neurons: {w} weights", 20, NAVY, "start", "700"),
          text(PX, 68, "for 50 training patients,", 19, NAVY, "start"),
          text(PX, 94, "6 of them with the wrong label", 19, NAVY, "start"),
          text(PX, 120, "100 more held out to test", 19, NAVY, "start")]
    trp = [ax.p(t, min(tr[t], ymax)) for t in range(T + 1)]
    tep = [ax.p(t, min(te[t], ymax)) for t in range(T + 1)]
    b.append(frag(path(trp, NAVY, 4), text(*np.add(ax.p(520, tr[520]), (0, -14)), "training", 19, NAVY, weight="700"),
                  text(PX, 170, "training error: down, down, down", 19, NAVY, "start", "700")))
    b.append(frag(path(tep, GOLD, 4), text(*np.add(ax.p(520, te[520]), (0, -14)), "test", 19, GOLD, weight="700"),
                  text(PX, 204, "test error: down, then up again", 19, GOLD, "start", "700")))
    b.append(frag(line(*ax.p(t_star, 0), *ax.p(t_star, ymax), NAVY, 2.5, "8 6"),
                  text(ax.p(t_star, ymax)[0] + 8, ax.p(t_star, ymax)[1] + 20, "stop here", 19, NAVY, "start", "700"),
                  text(PX, 256, f"iteration {t_star}: test error at its lowest", 19, NAVY, "start"),
                  text(PX, 282, f"{wte[t_star]} of 100 test patients wrong", 19, NAVY, "start", "700")))
    b.append(frag(circle(*ax.p(t_zero, tr[t_zero]), 8, NAVY), circle(*ax.p(t_zero, min(te[t_zero], ymax)), 8, GOLD),
                  f'<rect x="{PX - 8}" y="304" width="410" height="80" rx="8" fill="{NAVY}"/>',
                  text(PX + 197, 336, f"iteration {t_zero}: 0 of 50 training wrong,", 19, "#fff", weight="700"),
                  text(PX + 197, 364, f"{wte[t_zero]} of 100 test wrong: it learned the noise", 19, "#fff", weight="700")))
    save("overfit", svg(1100, 420, 430, b))
    print(f"  overfitting: t*={t_star} (test wrong {wte[t_star]}), t0={t_zero} (test wrong {wte[t_zero]}), weights {w}")
    return t_star, t_zero, wte[t_star], wte[t_zero]


if __name__ == "__main__":
    print("lecture 18 figures")
    fig_parts()
    fig_overfit()
