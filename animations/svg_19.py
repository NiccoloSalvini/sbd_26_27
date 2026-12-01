"""Lecture 19 as click-through slides.

29 Nov 2026: the Python lab became theory plus one demo (Niccolò: no network code
in the exam). Network code, the thirty fits, the drills and the coin flips went;
two messages of the lab stay, compressed: the three sets (fig_split) and the
scoreboard where the network only ties a logistic regression (fig_race). New:
the family of architectures, why images need a filter, a convolutional network
as one photo shrinking through its layers, words as lists of numbers, and the
T in ChatGPT. The filter itself, attention and the network you grow are widgets
(lectures/media/19-conv.js, 19-retina.js, 19-attention.js, 19-grow.js).

The lab's scores are the constants of scenes_19.py (scikit-learn 1.9.1 on
materials/churn.csv, the old deck's own code; this venv has no scikit-learn).
The retina maps are computed here, with the 3 x 3 filters of 19-retina.js, from
lectures/media/18-retina-dr.jpg (Hao et al., CC BY 4.0), which this script also
shrinks to media/19-retina-350.png for the widget.

    cd animations && .venv/bin/python svg_19.py      # writes ../lectures/_svg/19-*.svg
"""
import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion

from svg_18 import (OUT, NAVY, GOLD, MUTED, LIGHT, GREY, SKY, GOLDL, MINUS,
                    svg, text, mtext, line, circle, path, frag, arrow)

MEDIA = OUT.parent / "media"
SKYT = "#3f6f94"                      # sky, dark enough for text
BONUS = "#2a7f62"                     # the bonus slide, same as .bonus-kicker in cattolica.scss

LAB_SPLIT = [("training", 4900, 1399), ("validation", 1050, 299), ("test", 1050, 300)]
LAB_TEST = [("Logistic", 0.761905, 0.789849, 0.483335), ("Pruned tree", 0.694286, 0.709093, 0.539291),
            ("Random forest", 0.738095, 0.753396, 0.515703), ("Gradient boosting", 0.752381, 0.763582, 0.507959),
            ("Neural network", 0.768571, 0.790293, 0.483814)]

# the words of the attention slides: two invented numbers per word, the same in 19-attention.js
WORDS = {"ward": (0.80, 0.80), "admitted": (0.66, 0.90), "home": (0.92, 0.90), "bed": (0.90, 0.68),
         "wound": (0.20, 0.24), "yellow": (0.08, 0.34), "fluid": (0.30, 0.12), "swollen": (0.10, 0.12),
         "invoice": (0.82, 0.16), "paid": (0.70, 0.08), "bill": (0.93, 0.27),
         "the": (0.10, 0.84), "from": (0.22, 0.94), "discharge": (0.50, 0.52)}
CLUSTERS = {"leaving hospital": ["ward", "admitted", "home", "bed"], "a body fluid": ["wound", "yellow", "fluid", "swollen"],
            "money": ["invoice", "paid", "bill"]}


def th(n):
    return f"{n:,}".replace(",", " ")


def save(name, s):
    (OUT / f"19-{name}.svg").write_text(s)
    print(f"  wrote _svg/19-{name}.svg ({len(s) // 1024} kB)")


def rect(x, y, w, h, fill, stroke=None, width=1.5, rx=0, extra=""):
    s = f' stroke="{stroke}" stroke-width="{width}"' if stroke else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"{s}{extra}/>'


def retina(x, y, w):
    """The retina photo, with the panel's letter "A" (bottom right) painted over."""
    h = w * 595 / 700
    k = w / 700
    return (f'<image href="media/18-retina-dr.jpg" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}"/>'
            + rect(x + 623 * k, y + 503 * k, 77 * k, 92 * k, "#000"))


# ================================================================ the retina, shrunk, and three maps
FILTERS = {"v": np.array([[1, -2, 1]] * 3), "h": np.array([[1, -2, 1]] * 3).T,
           "s": np.array([[-1, -1, -1], [-1, 8, -1], [-1, -1, -1]])}


def retina_maps():
    """media/19-retina-350.png for the widget, and the three filtered maps for the stack."""
    A = np.asarray(Image.open(MEDIA / "18-retina-dr.jpg").convert("RGB")).copy()
    A[503:, 623:] = 0                                            # the label "A"
    small = Image.fromarray(A).resize((350, 297), Image.LANCZOS)
    small.save(MEDIA / "19-retina-350.png")
    S = np.asarray(small).astype(float)
    G, (h, w) = S[..., 1] / 255, S.shape[:2]
    mask = binary_erosion(S[..., 0] > 40, iterations=3)
    out = {}
    for k, K in FILTERS.items():
        R = np.zeros_like(G)
        for i in range(3):
            for j in range(3):
                R[1:-1, 1:-1] += K[i, j] * G[i:h - 2 + i, j:w - 2 + j]
        R = np.maximum(R, 0) * mask
        R = np.clip(R / np.percentile(R[mask], 99.5), 0, 1)[..., None]
        rgb = (np.array([0, 47, 87]) * (1 - R) + np.array([255, 255, 255]) * R).astype(np.uint8)
        Image.fromarray(rgb).resize((240, 204), Image.LANCZOS).save(MEDIA / f"19-map-{k}.png")
        out[k] = f"media/19-map-{k}.png"
    print(f"  wrote media/19-retina-350.png and three maps; {(w - 2) * (h - 2)} filter positions")
    return out


# ================================================================ 0. the family
def fig_family():
    xs = [110, 330, 550, 770, 990]
    cols = [("Dense", "a row of a table", ("every input", "to every neuron"), "readmission risk", "1958 · lecture 18"),
            ("Convolutional", "an image", ("one small filter,", "slid everywhere"), "retina, X-ray, skin", "1989"),
            ("Recurrent", "a signal in time", ("one step at a time,", "with a memory"), "ICU monitor, ECG", "1997"),
            ("Transformer", "a sentence", ("every word looks", "at every other"), "clinical notes, ChatGPT", "2017"),
            ("Generative", "makes new images", ("learns to turn", "noise into a picture"), "synthetic scans", "2014")]
    rng = np.random.default_rng(5)

    def pict(k, x):
        g = []
        if k == 0:                                               # dense: everything wired to everything
            ins, hid = [(x - 62, y) for y in (60, 95, 130)], [(x, y) for y in (45, 78, 112, 145)]
            g += [line(*a, *b, GREY, 1.4) for a in ins for b in hid] + [line(*b, x + 62, 95, GREY, 1.4) for b in hid]
            g += [circle(*q, 9, LIGHT, NAVY, 2) for q in ins] + [circle(*q, 10, NAVY) for q in hid] + [circle(x + 62, 95, 11, GOLDL, GOLD, 2.5)]
        elif k == 1:                                             # a grid, a 3 x 3 window, a smaller map
            c, x0, y0 = 14, x - 95, 53
            g += [rect(x0 + j * c, y0 + i * c, c, c, NAVY if (i == 1 or (j == 4 and i > 1)) else "#fff", GREY, 1)
                  for i in range(6) for j in range(6)]
            g.append(rect(x0 + 2 * c, y0, 3 * c, 3 * c, "none", GOLD, 3))
            g.append(arrow(x0 + 92, y0 + 21, x + 30, y0 + 30, GOLD, 2.5, 10))
            g += [rect(x + 36 + j * c, y0 + 14 + i * c, c, c, GOLD if (i, j) == (0, 2) else "#fff", GREY, 1) for i in range(4) for j in range(4)]
        elif k == 2:                                             # cells in a row, a memory passed along
            xs_ = [x - 78 + 52 * i for i in range(4)]
            beat = [(x - 98, 150), (x - 70, 150), (x - 60, 128), (x - 50, 160), (x - 40, 150), (x + 6, 150), (x + 16, 126),
                    (x + 26, 162), (x + 36, 150), (x + 98, 150)]
            g.append(path(beat, MUTED, 2))
            for i, cx in enumerate(xs_):
                g += [arrow(cx, 140, cx, 108, MUTED, 2, 8), rect(cx - 17, 72, 34, 34, NAVY, rx=6)]
                if i < 3:
                    g.append(arrow(cx + 18, 89, xs_[i + 1] - 19, 89, GOLD, 3, 9))
            g.append(text(x, 58, "the same weights", 16, MUTED))
        elif k == 3:                                             # words, each looking at every other
            wx = [x - 78 + 52 * i for i in range(4)]
            for i in range(4):
                for j in range(i + 1, 4):
                    hi = (i, j) == (0, 3)
                    mid, top = (wx[i] + wx[j]) / 2, 128 - 22 * (j - i)
                    g.append(f'<path d="M {wx[i]:.1f} 128 Q {mid:.1f} {top - 22 * (j - i):.1f} {wx[j]:.1f} 128" fill="none" '
                             f'stroke="{GOLD if hi else GREY}" stroke-width="{4 if hi else 1.8}"/>')
            g += [rect(c - 22, 130, 44, 24, LIGHT, NAVY, 1.5, 5) for c in wx]
        else:                                                    # noise, then a picture
            c, x0, y0 = 10, x - 95, 60
            heart = ["01100110", "11111111", "11111111", "11111111", "01111110", "00111100", "00011000", "00000000"]
            for i in range(8):
                for j in range(8):
                    v = int(rng.integers(40, 230))
                    g.append(rect(x0 + j * c, y0 + i * c, c, c, f"rgb({v},{v},{v})"))
                    g.append(rect(x + 15 + j * c, y0 + i * c, c, c, GOLD if heart[i][j] == "1" else "#fff"))
            g.append(rect(x + 15, y0, 80, 80, "none", GREY, 1))
            g.append(arrow(x - 10, y0 + 40, x + 9, y0 + 40, GOLD, 2.5, 9))
        return g

    def column(k):
        name, reads, (t1, t2), ex, year = cols[k]
        x = xs[k]
        return pict(k, x) + [text(x, 200, name, 21, NAVY, weight="700"), text(x, 226, reads, 17, MUTED),
                             text(x, 260, t1, 18, NAVY), text(x, 284, t2, 18, NAVY),
                             text(x, 320, ex, 17, GOLD, weight="700"), text(x, 346, year, 17, MUTED)]

    b = []                                       # all five at once (Niccolò, 30 Nov: see them all, high level)
    for k in range(5):
        b += column(k)
    b.append(frag(rect(xs[1] - 108, 6, 216, 356, "none", GOLD, 3, 12), rect(xs[3] - 108, 6, 216, 356, "none", GOLD, 3, 12),
                  rect(xs[4] - 108, 6, 216, 356, "none", BONUS, 3, 12, ' stroke-dasharray="9 6"'),
                  text(xs[4] + 96, 30, "bonus", 16, BONUS, "end", "700"),
                  rect(40, 380, 1020, 46, NAVY, rx=8),
                  text(550, 410, "every one is Friday's neuron, wired differently · today, up close: the two in gold, and a bonus", 19, "#fff", weight="700")))
    save("family", svg(1100, 432, 440, b))


# ================================================================ 1. why an image needs a filter
def fig_whyconv():
    px, inputs, H1 = 224, 224 * 224 * 3, 1024
    dense, NF = inputs * H1, 64
    conv = NF * 3 * 3 * 3
    b = [retina(20, 40, 300), text(170, 330, "a retina photo, shrunk to 224 × 224", 17, MUTED),
         text(380, 52, "to a computer, a photo is a grid of numbers", 21, NAVY, "start", "700"),
         mtext(380, 84, f"224 × 224 {{pixels}} × 3 {{colours}} = {th(inputs)} {{numbers}}", 21, NAVY, "start")]
    BX, BW = 380, 680
    b.append(frag(text(380, 136, f"Friday's network wires every number to every neuron ({th(H1)} of them):", 19, NAVY, "start"),
                  rect(BX, 150, BW, 30, GOLD, rx=4),
                  text(1060, 210, f"{th(dense)} weights, first layer alone", 22, GOLD, "end", "700")))
    b.append(frag(text(380, 248, "and a vessel that moves 20 pixels is, to it, a new picture", 19, MUTED, "start")))
    b.append(frag(text(380, 300, "a filter: one small 3 × 3 stencil, slid over the whole photo", 19, NAVY, "start", "700"),
                  text(380, 328, f"{NF} stencils, a few numbers each:", 19, NAVY, "start"),
                  rect(BX, 340, max(2.0, BW * conv / dense), 30, NAVY, rx=1),
                  text(BX + 14, 362, f"{th(conv)} weights", 22, NAVY, "start", "700")))
    b.append(frag(rect(40, 384, 1020, 46, NAVY, rx=8),
                  text(550, 414, "the same stencil everywhere: few weights, and a vessel is a vessel wherever it is", 19,
                       "#fff", weight="700")))
    save("whyconv", svg(1100, 436, 440, b))
    print(f"  dense {dense}, conv {conv}, ratio {dense / conv:.0f}")


# ================================================================ 2. a convolutional network, one photo through it
def vgg16_weights(classes=1000):
    cfg = [64, 64, "M", 128, 128, "M", 256, 256, 256, "M", 512, 512, 512, "M", 512, 512, 512, "M"]
    w, c = 0, 3
    for v in cfg:
        if v != "M":
            w += 3 * 3 * c * v + v
            c = v
    for a, o in [(7 * 7 * 512, 4096), (4096, 4096), (4096, classes)]:
        w += a * o + o
    return w


def fig_cnn(maps):
    total = vgg16_weights()
    Y = 190                                                      # the centre line every slab sits on

    def slab(cx, w, h, n, label1, label2, fill=SKY):
        g, d = [], 7
        for i in range(n - 1, -1, -1):
            g.append(rect(cx - w / 2 + d * i, Y - h / 2 - d * i, w, h, fill, "#fff", 1, 2, ' opacity="0.9"'))
        g.append(rect(cx - w / 2, Y - h / 2, w, h, "none", NAVY, 1.5, 2))
        return g

    b = [retina(20, Y - 64, 150), text(95, 96, "the photo", 18, GOLD, weight="700")]
    m = []
    for i, k in enumerate(["s", "h", "v"]):                       # three real maps, the front one on top
        x, y = 208 + 14 * (2 - i), Y - 52 - 14 * (2 - i)
        m += [f'<image href="{maps[k]}" x="{x}" y="{y}" width="122" height="104"/>', rect(x, y, 122, 104, "none", "#fff", 1.5)]
    b.append(frag(arrow(178, Y, 202, Y, MUTED, 2.5, 9), *m,
                  text(298, 96, "edges, strokes", 18, GOLD, weight="700")))
    b.append(frag(arrow(370, Y, 398, Y, MUTED, 2.5, 9), *slab(440, 74, 66, 5, "112 × 112", "128 maps"),
                  arrow(498, Y, 520, Y, MUTED, 2.5, 9), *slab(548, 52, 46, 6, "56 × 56", "256 maps"),
                  text(500, 96, "curves, crossings", 18, GOLD, weight="700")))
    b.append(frag(arrow(600, Y, 618, Y, MUTED, 2.5, 9), *slab(640, 34, 30, 7, "28 × 28", "512 maps"),
                  arrow(704, Y, 730, Y, MUTED, 2.5, 9), *slab(746, 16, 14, 8, "7 × 7", "512 maps"),
                  text(700, 96, "parts", 18, GOLD, weight="700")))
    ins, hid = [(830, Y + d) for d in (-60, -30, 0, 30, 60)], [(900, Y + d) for d in (-45, -15, 15, 45)]
    b.append(frag(arrow(796, Y, 816, Y, MUTED, 2.5, 9),
                  *[line(*a, *c, GREY, 1.2) for a in ins for c in hid], *[line(*c, 975, Y, GREY, 1.2) for c in hid],
                  *[circle(*q, 8, LIGHT, NAVY, 1.8) for q in ins], *[circle(*q, 9, NAVY) for q in hid],
                  circle(975, Y, 14, GOLDL, GOLD, 3),
                  text(900, 300, "Friday's network", 17, NAVY, weight="700"), text(900, 322, "on what is left", 17, MUTED),
                  text(1000, Y - 30, "retinopathy?", 18, GOLD, "start", "700"), text(1000, Y + 6, "yes / no", 18, NAVY, "start"),
                  text(900, 96, "the answer", 18, GOLD, weight="700")))
    b.append(frag(arrow(60, 300, 800, 300, GREY, 2.5, 12),
                  text(430, 330, "each layer filters the maps of the layer before: the picture shrinks, the meaning grows", 18, NAVY),
                  rect(40, 360, 1020, 46, NAVY, rx=8),
                  text(550, 390, "the first filters find edges; the later ones, vessels and spots; the last neuron, the diagnosis", 19,
                       "#fff", weight="700")))
    b.append(text(550, 432, "nobody chooses a filter: all of them are learnt from photos labelled by doctors", 18, MUTED))
    save("cnn", svg(1100, 440, 440, b))
    print(f"  VGG-16 weights: {total}")


# ================================================================ 2b. how a network sees, step by step, with numbers
def fig_steps_cnn():
    Dk, Lt = 60, 200                                             # a dark vessel (60) on bright retina (200)
    img = np.array([[Lt, Lt, Dk, Lt, Lt, Lt]] * 6)
    K = np.array([[1, -2, 1]] * 3)
    M = np.array([[(img[i:i + 3, j:j + 3] * K).sum() for j in range(4)] for i in range(4)])
    R = np.maximum(M, 0)
    P = np.array([[R[2 * a:2 * a + 2, 2 * c:2 * c + 2].max() for c in range(2)] for a in range(2)])
    cap = lambda x, y, s: text(x, y, s, 18, GOLD, "start", "700")

    def grid(x, y, V, c, fs, colour):
        g = []
        for i in range(V.shape[0]):
            for j in range(V.shape[1]):
                fill, ink = colour(V[i, j])
                g += [rect(x + j * c, y + i * c, c, c, fill, "#fff", 1.5)]
                if fs:
                    g.append(text(x + j * c + c / 2, y + i * c + c / 2 + fs * 0.35, f"{V[i, j]}".replace("-", MINUS), fs, ink))
        return g

    pix = lambda v: (NAVY, "#fff") if v == Dk else (LIGHT, NAVY)
    score = lambda v: (GOLD, "#fff") if v > 0 else (SKY, "#fff") if v < 0 else ("#fff", MUTED)
    c = 30
    b = [cap(30, 24, "1 · the photo, as numbers")] + grid(30, 36, img, c, 0, pix) + [rect(30 + c, 36, 3 * c, 3 * c, "none", GOLD, 3.5)]
    b.append(frag(arrow(30 + 4 * c + 6, 36 + 1.5 * c, 252, 100, GOLD, 2.5, 9),
                  text(260, 24, "the window", 18, NAVY, "start", "700"), *grid(260, 36, img[:3, 1:4], 50, 20, pix),
                  cap(470, 24, "2 · the stencil"), *grid(470, 36, K, 50, 20, lambda v: (GOLDL, NAVY) if v > 0 else (SKY, "#fff")),
                  text(545, 210, "it looks for a dark line", 17, MUTED)))
    b.append(frag(cap(660, 24, "3 · multiply, then add: one score"),
                  text(660, 64, f"200 × 1 + 60 × ({MINUS}2) + 200 × 1 = 280", 19, NAVY, "start"),
                  text(660, 96, f"three rows: 280 + 280 + 280 = {M[0, 1]}", 19, NAVY, "start"),
                  text(660, 130, "a big score: a dark line is here", 19, NAVY, "start", "700"),
                  text(660, 172, f"a plain patch: 200 {MINUS} 400 + 200 = 0", 18, MUTED, "start"),
                  text(660, 198, "no line, no score", 18, MUTED, "start")))
    b.append(frag(cap(30, 252, "4 · slide it everywhere"), *grid(30, 264, M, 40, 16, score),
                  rect(30 + 40, 264, 40, 40, "none", NAVY, 3.5),           # the score of the window drawn above
                  arrow(200, 344, 250, 344, MUTED, 2.5, 9)))
    b.append(frag(cap(260, 252, "5 · below zero → 0"), *grid(260, 264, R, 40, 16, score),
                  arrow(430, 344, 490, 344, MUTED, 2.5, 9)))
    b.append(frag(cap(490, 252, "6 · keep the largest"), *grid(500, 304, P, 40, 16, score),
                  text(540, 412, "of each 2 × 2", 17, MUTED)))
    b.append(frag(cap(640, 282, "7 · again, on the maps: lines → vessels → spots"),
                  cap(640, 324, "8 · Friday's network on the last maps:"),
                  text(640, 350, "one number from 0 to 1, how likely retinopathy is", 18, NAVY, "start")))
    b.append(frag(cap(640, 392, "9 · learning: compare with the doctor,"),
                  text(640, 418, "nudge every stencil number a little, repeat", 18, NAVY, "start")))
    save("steps-cnn", svg(1100, 430, 440, b))
    print(f"  steps: map row {M[0].tolist()}, pooled {P.tolist()}")


# ================================================================ 3. words as lists of numbers
def word_map(ax, highlight=None, size=19):
    """Every word of WORDS as a dot and its label, inside the plot box ax = (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = ax
    P = lambda v: (x0 + v[0] * (x1 - x0), y1 - v[1] * (y1 - y0))
    g = []
    for wname, v in WORDS.items():
        X, Yp = P(v)
        col = GOLD if wname == highlight else MUTED if wname in ("the", "from") else NAVY
        g += [circle(X, Yp, 6, col), text(X, Yp - 12, wname, size, col, weight="700" if wname == highlight else None)]
    return g, P


def fig_words():
    ax = (90, 20, 640, 390)
    x0, y0, x1, y1 = ax
    b = [line(x0, y1, x1, y1, MUTED, 1.5), line(x0, y0, x0, y1, MUTED, 1.5),
         text((x0 + x1) / 2, y1 + 32, "number 1", 18, MUTED),
         text(x0 - 22, (y0 + y1) / 2, "number 2", 18, MUTED, extra=f' transform="rotate(-90 {x0 - 22} {(y0 + y1) / 2:.1f})"')]
    _, P = word_map(ax)
    PX = 690
    dots = []
    for wname, v in WORDS.items():
        if wname == "discharge":
            continue
        X, Yp = P(v)
        col = MUTED if wname in ("the", "from") else NAVY
        dots += [circle(X, Yp, 6, col), text(X, Yp - 12, wname, 19, col)]
    b.append(frag(*dots, text(PX, 50, "each word: a point,", 20, NAVY, "start", "700"),
                  text(PX, 76, "that is, a list of numbers", 20, NAVY, "start", "700"), idx=1))
    X, Yp = P(WORDS["ward"])
    b.append(frag(line(X, Yp, X, y1, NAVY, 1.5, "5 5"), line(X, Yp, x0, Yp, NAVY, 1.5, "5 5"),
                  circle(X, Yp, 9, "none", NAVY, 2.5),
                  text(PX, 130, f"ward = ({WORDS['ward'][0]:.2f}, {WORDS['ward'][1]:.2f})", 20, NAVY, "start"),
                  text(PX, 158, "here 2 numbers per word;", 19, MUTED, "start"),
                  text(PX, 182, f"in GPT-3, {th(12288)}", 19, MUTED, "start"), idx=2))
    halos = []
    for name, ws in CLUSTERS.items():
        pts = np.array([P(WORDS[w]) for w in ws])
        cx, cy = pts.mean(0)
        r = np.max(np.hypot(*(pts - (cx, cy)).T)) + 34
        at = {"leaving hospital": "left", "a body fluid": "above", "money": "left"}[name]
        lx, ly = (cx - r - 8, cy) if at == "left" else (cx, cy - 6 + r + 22 if at == "below" else cy - 6 - r - 8)
        halos += [circle(cx, cy - 6, r, GOLDL, extra=' opacity="0.7"'),
                  text(lx, ly, name, 17, GOLD, "end" if at == "left" else "middle", "700")]
    b.insert(4, frag(*halos, idx=3))
    b.append(frag(text(PX, 236, "close together = used alike:", 20, NAVY, "start", "700"),
                  text(PX, 262, "the numbers are learnt from", 19, NAVY, "start"),
                  text(PX, 286, "billions of sentences", 19, NAVY, "start"), idx=3))
    X, Yp = P(WORDS["discharge"])
    b.append(frag(circle(X, Yp, 8, GOLD), text(X, Yp - 14, "discharge", 21, GOLD, weight="700"),
                  text(PX, 340, "discharge: two meanings,", 20, GOLD, "start", "700"),
                  text(PX, 366, "so it sits between them", 20, GOLD, "start", "700"), idx=4))
    save("words", svg(1100, 430, 440, b))


# ================================================================ 4. the T in ChatGPT
def fig_gpt():
    words = ["discharge", "from", "the", "wound", "was"]
    nxt = [("yellow", 0.34), ("green", 0.21), ("clear", 0.12), ("minimal", 0.08), ("…", None)]
    b, x = [], 40
    chips = []
    for w in words:
        wd = 22 + 11 * len(w)
        chips.append((x, wd))
        b += [rect(x, 30, wd, 38, LIGHT, NAVY, 1.5, 6), text(x + wd / 2, 56, w, 20, NAVY)]
        x += wd + 10
    b += [rect(x, 30, 90, 38, "#fff", GOLD, 2.5, 6, ' stroke-dasharray="6 5"'), text(x + 45, 57, "?", 22, GOLD, weight="700")]
    qx = x
    BX = 40
    b.append(frag(arrow(200, 76, 200, 112, MUTED, 2.5, 9),
                  rect(BX, 116, 320, 46, SKY, rx=8), text(BX + 160, 146, "attention: each word looks", 19, "#fff", weight="700"),
                  rect(BX, 172, 320, 46, NAVY, rx=8), text(BX + 160, 202, "Friday's neurons, on each word", 19, "#fff", weight="700"),
                  text(BX + 340, 180, "× 96", 30, GOLD, "start", "700"), text(BX + 340, 206, "in GPT-3", 17, MUTED, "start")))
    PX, BW = 560, 380
    bars = [text(PX + 44, 122, "a probability for every piece of word it knows:", 19, NAVY, "start", "700")]
    for k, (w, p) in enumerate(nxt):
        y = 140 + 36 * k
        bars.append(text(PX + 90, y + 20, w, 20, GOLD if k == 0 else NAVY, "end", "700" if k == 0 else None))
        if p is not None:
            bars += [rect(PX + 100, y + 4, BW * p / 0.34, 24, GOLD if k == 0 else SKY, rx=3),
                     text(PX + 108 + BW * p / 0.34, y + 22, f"{p:.2f}", 19, NAVY, "start")]
        else:
            bars.append(text(PX + 100, y + 22, f"{th(50257)} in all, adding up to 1", 17, MUTED, "start"))
    b.append(frag(arrow(452, 176, 548, 158, MUTED, 2.5, 10), *bars))
    b.append(frag(rect(qx, 30, 90, 38, GOLDL, GOLD, 2.5, 6), text(qx + 45, 56, "yellow", 20, GOLD, weight="700"),
                  f'<path d="M {PX + 26} 152 C {PX - 14} 132, {qx + 62} 112, {qx + 58} 74" fill="none" stroke="{GOLD}" stroke-width="2.5" stroke-dasharray="7 6"/>',
                  text(40, 268, "pick one, add it, guess again: that is ChatGPT writing", 20, NAVY, "start", "700"),
                  text(40, 296, "GPT: Generative Pre-trained Transformer", 18, MUTED, "start")))
    b.append(frag(rect(40, 330, 1020, 72, NAVY, rx=8),
                  text(550, 360, f"GPT-3 (2020): 175 billion weights · {th(12288)} numbers per word · 96 layers", 19, "#fff", weight="700"),
                  text(550, 388, "learnt by guessing the next word, 300 billion times, on text from the web and books", 19, "#fff")))
    b.append(text(1060, 428, "probabilities invented for the example", 16, MUTED, "end"))
    save("gpt", svg(1100, 434, 440, b))


# ================================================================ 4b. temperature (after 3Blue1Brown's GPT video, simplified)
TEMP_WORDS = [("hospital", 2.2), ("ward", 1.9), ("clinic", 1.0), ("unit", 0.6), ("kitchen", -1.0)]   # invented scores


def fig_temp():
    b, x = [], 40
    for w in ["The", "patient", "was", "discharged", "from", "the"]:
        wd = 22 + 11 * len(w)
        b += [rect(x, 20, wd, 38, LIGHT, NAVY, 1.5, 6), text(x + wd / 2, 46, w, 20, NAVY)]
        x += wd + 10
    b += [rect(x, 20, 90, 38, "#fff", GOLD, 2.5, 6, ' stroke-dasharray="6 5"'), text(x + 45, 47, "?", 22, GOLD, weight="700")]
    z = np.array([s for _, s in TEMP_WORDS])
    for c, (T, name, idx) in enumerate([(0.2, "cold", 1), (1.0, "as learnt", None), (2.0, "hot", 2)]):
        p = np.exp(z / T) / np.exp(z / T).sum()
        X = 40 + 360 * c
        g = [text(X + 165, 104, f"temperature {T:g}: {name}", 20, NAVY, weight="700")]
        for k, (w, _) in enumerate(TEMP_WORDS):
            y = 122 + 40 * k
            g += [text(X + 100, y + 20, w, 19, GOLD if k == 0 else NAVY, "end", "700" if k == 0 else None),
                  rect(X + 110, y + 4, max(170 * p[k], 1.5), 24, GOLD if k == 0 else SKY, rx=3),
                  text(X + 118 + 170 * p[k], y + 22, f"{p[k]:.2f}", 18, NAVY, "start")]
        b.append(frag(*g, idx=idx) if idx else "".join(g))
    b.append(frag(rect(40, 336, 1020, 72, NAVY, rx=8),
                  text(550, 366, "cold: always the likeliest word, the same answer every time · hot: variety, and sometimes the kitchen", 18, "#fff", weight="700"),
                  text(550, 394, "a chatbot draws at random among the likely words: ask twice, get two different answers", 18, "#fff"), idx=3))
    b.append(text(1060, 428, "scores invented; 5 of the 50 257 pieces of word shown", 16, MUTED, "end"))
    save("temp", svg(1100, 434, 440, b))


# ================================================================ 4c. bonus: a network that makes pictures
def fig_gen():
    n, c = 16, 6                                                 # a 16 x 16 heart, 6 px a cell
    u = np.linspace(-1.35, 1.35, n)
    X, Yh = np.meshgrid(u, -np.linspace(-1.2, 1.5, n))
    img = (((X ** 2 + Yh ** 2 - 1) ** 3 - X ** 2 * Yh ** 3) <= 0).astype(float)
    noise = np.random.default_rng(19).random((n, n))
    keep = [1.0, 0.75, 0.5, 0.25, 0.0]                           # how much of the picture is left at each step
    B = np.array([42, 127, 98])

    def panel(x, y, a):
        v = a * img + (1 - a) * noise
        g = [rect(x + j * c, y + i * c, c, c, "rgb({},{},{})".format(*(255 * (1 - v[i, j]) + B * v[i, j]).astype(int)))
             for i in range(n) for j in range(n)]
        return g + [rect(x, y, n * c, n * c, "none", GREY, 1)]

    def row(y, order, label, sub):
        g = [text(40, y - 14, label, 19, BONUS, "start", "700"), text(1060, y - 14, sub, 17, MUTED, "end")]
        for k, a in enumerate(order):
            x = 120 + 190 * k
            g += panel(x, y, a)
            if k < 4:
                g.append(arrow(x + n * c + 12, y + n * c / 2, x + 178, y + n * c / 2, BONUS, 2.5, 9))
        return g

    b = row(46, keep, "learning: take real pictures, add noise, step by step", "a few million pictures")
    b.append(frag(rect(120, 168, 860, 40, "#fff", BONUS, 2, 8),
                  text(550, 194, "the network learns one thing: look at a noisy picture, guess the noise", 19, BONUS, weight="700")))
    b.append(frag(*row(252, keep[::-1], "making: start from pure noise, take the guessed noise away, step by step", "about 50 steps")))
    b.append(frag(rect(40, 372, 1020, 52, BONUS, rx=8),
                  text(550, 404, "in a hospital: synthetic scans to train models without real patients · but it can draw a lesion that is not there", 18,
                       "#fff", weight="700")))
    save("gen", svg(1100, 430, 440, b))


# ================================================================ 4d. how ChatGPT reads, step by step
ATT_WOUND = [0.20, 0.05, 0.05, 0.70]      # discharge's row for "discharge from the wound", the same as 19-attention.js


def fig_read():
    words = ["discharge", "from", "the", "wound"]
    xs = [110, 260, 410, 560]
    V = {w: WORDS[w] for w in words}
    mix = tuple(sum(a * V[w][k] for a, w in zip(ATT_WOUND, words)) for k in (0, 1))
    cap = lambda y, s: text(680, y, s, 19, GOLD, "start", "700")
    say = lambda y, s, w=None, col=NAVY: text(680, y, s, 18, col, "start", w)

    def column(x, y, v, edge=NAVY, ink=NAVY, fill="#fff"):
        return [rect(x - 34, y, 68, 58, fill, edge, 2, 6), text(x, y + 24, f"{v[0]:.2f}", 19, ink), text(x, y + 49, f"{v[1]:.2f}", 19, ink)]

    b = [cap(48, "1 · cut the text into pieces"), say(72, "a common word is one piece, a rare one two or three", None, MUTED)]
    for w, x in zip(words, xs):
        wd = 22 + 11 * len(w)
        b += [rect(x - wd / 2, 30, wd, 36, LIGHT, NAVY, 1.5, 6), text(x, 55, w, 20, NAVY)]
    g = [cap(122, "2 · each piece becomes a column of numbers"), say(146, f"here 2 per piece; in GPT-3, {th(12288)}", None, MUTED)]
    for w, x in zip(words, xs):
        g += [arrow(x, 68, x, 92, MUTED, 2, 8)] + column(x, 96, V[w])
    b.append(frag(*g))
    arcs = []
    for a, w, x in zip(ATT_WOUND, words, xs):
        if w == "discharge":
            arcs.append(text(xs[0], 198, f"itself {a:.2f}", 17, MUTED))
            continue
        hi = w == "wound"
        h = 18 + 0.11 * (x - xs[0])                              # peak height: flat enough to stay below row 2
        arcs += [f'<path d="M {xs[0]:.1f} 250 Q {(xs[0] + x) / 2:.1f} {250 - 2 * h:.1f} {x:.1f} 250" fill="none" '
                 f'stroke="{GOLD if hi else GREY}" stroke-width="{4.5 if hi else 1.8}"/>',
                 text((xs[0] + x) / 2, 250 - h - 6, f"{a:.2f}", 18, GOLD if hi else MUTED, weight="700" if hi else None)]
    b.append(frag(*arcs, *[q for w, x in zip(words[1:], xs[1:]) for q in column(x, 254, V[w], GREY, MUTED)],
                  cap(206, "3 · the words look at each other (attention)"),
                  say(230, "discharge looks 70% at wound, 20% at itself")))
    b.append(frag(*column(xs[0], 254, mix, GOLD, GOLD, GOLDL),
                  say(258, f"its column becomes the mix: ({mix[0]:.2f}, {mix[1]:.2f}),", "700"),
                  say(282, f"near wound ({V['wound'][0]:.2f}, {V['wound'][1]:.2f}): now it means a body fluid", "700")))
    b.append(frag(rect(60, 332, 550, 30, NAVY, rx=6), text(335, 353, "Friday's neurons, on every column", 18, "#fff", weight="700"),
                  cap(332, "4 · every column through Friday's neurons"), say(356, "the same small network on every word")))
    b.append(frag(f'<path d="M 620 347 C 662 347, 662 229, 620 229" fill="none" stroke="{GOLD}" stroke-width="2.5"/>',
                  f'<polygon points="614,229 626,223 626,235" fill="{GOLD}"/>',
                  text(335, 402, "× 96 in GPT-3", 26, GOLD, weight="700"),
                  cap(392, "5 · repeat: attention, neurons, 96 times"), say(416, "every round, each word takes in more of the sentence")))
    b.append(text(40, 424, "numbers invented, the same as on the word map", 15, MUTED, "start"))
    save("read", svg(1100, 432, 440, b))
    print(f"  read: discharge mixed to ({mix[0]:.3f}, {mix[1]:.3f})")


# ================================================================ 4e. how ChatGPT writes, step by step
def fig_write():
    rounds = [("discharge from the wound was", [("yellow", 0.34), ("green", 0.21), ("clear", 0.12)]),
              ("discharge from the wound was yellow", [("and", 0.41), (",", 0.18), ("with", 0.09)]),
              ("discharge from the wound was yellow and", [("thick", 0.25), ("warm", 0.12), ("smelly", 0.10)])]
    heads = [f"6 · the last word's column → a probability for each of the {th(50257)} pieces",
             "7 · pick one, add it to the text, and read it all again (steps 1 to 5)",
             "… and again: a whole answer is hundreds of rounds"]
    b = []
    for r, ((sent, cands), head) in enumerate(zip(rounds, heads)):
        y0 = 22 + 112 * r
        g = [text(40, y0, head, 19, GOLD, "start", "700")]
        prev, new = (sent.rsplit(" ", 1) if r else (sent, ""))
        g.append(f'<text x="40" y="{y0 + 56}" font-size="21" fill="{NAVY}" text-anchor="start">{prev}'
                 + (f' <tspan fill="{GOLD}" font-weight="700">{new}</tspan>' if new else "") + "</text>")
        g.append(arrow(470, y0 + 50, 520, y0 + 50, MUTED, 2.5, 9))
        for k, (w, p) in enumerate(cands):
            y = y0 + 14 + 28 * k
            g += [text(610, y + 18, w, 18, GOLD if k == 0 else NAVY, "end", "700" if k == 0 else None),
                  rect(620, y + 3, 230 * p / 0.41, 21, GOLD if k == 0 else SKY, rx=3),
                  text(628 + 230 * p / 0.41, y + 19, f"{p:.2f}", 17, NAVY, "start")]
        g += [text(1060, y0 + 56, f"pick: {cands[0][0]}", 20, GOLD, "end", "700")]
        b.append("".join(g) if r == 0 else frag(*g))
    b.append(frag(rect(40, 360, 1020, 64, NAVY, rx=8),
                  text(550, 386, "8 · learning: take a real sentence, hide the next word, let the model guess,", 19, "#fff", weight="700"),
                  text(550, 412, "and nudge every number a little so the real word gets more probability · billions of times", 19, "#fff")))
    b.append(text(1060, 350, "probabilities invented", 15, MUTED, "end"))
    save("write", svg(1100, 430, 440, b))


# ================================================================ 5. three sets (kept from the lab)
def fig_split():
    total = sum(n for _, n, _ in LAB_SPLIT)
    churned = sum(c for _, _, c in LAB_SPLIT)
    X0, W, Y, H = 40, 1020, 70, 70
    b = [text(550, 34, f"churn.csv, last week's lab: {th(total)} customers, {100 * churned / total:.1f}% of them left", 20, MUTED),
         rect(X0, Y, W, H, LIGHT, MUTED, 1.5, 6)]
    cols = [NAVY, SKY, GOLD]
    heads = [(397, "training", "fits the weights", "gradient descent, as on Friday"),
             (770, "validation", "chooses the size", "neurons and brake"),
             (990, "test", "used once, at the end", "the number you report")]
    x = X0
    for (name, n, c), col, (cx, head, job, sub) in zip(LAB_SPLIT, cols, heads):
        w = W * n / total
        tc = SKYT if col == SKY else col
        b.append(frag(rect(x, Y, w, H, col, rx=6),
                      text(x + w / 2, Y + 44, th(n), 22, "#fff", weight="700"),
                      text(cx, Y + 104, head, 21, tc, weight="700"),
                      text(cx, Y + 130, f"{100 * c / n:.1f}% left", 18, MUTED),
                      text(cx, Y + 164, job, 19, NAVY, weight="700"),
                      text(cx, Y + 190, sub, 17, MUTED)))
        x += w
    b.append(frag(rect(X0, 282, W, 50, NAVY, rx=8),
                  text(550, 314, "choose on the test set and the number you report is luck, not skill", 20, "#fff", weight="700")))
    save("split", svg(1100, 340, 340, b))


# ================================================================ 6. the scoreboard (kept from the lab)
def fig_race():
    order = sorted(LAB_TEST, key=lambda r: r[2])          # worst first: the suspense goes upwards
    X0, SC = 300, 1800
    b = [text(X0 + 160, 30, "AUC on the 1 050 test customers", 18, MUTED),
         text(1010, 30, "log-loss", 18, MUTED),
         line(X0, 44, X0, 44 + 64 * len(order), MUTED, 1.5),
         text(X0, 44 + 64 * len(order) + 24, "0.50, a coin", 17, MUTED)]
    for k, (name, acc, a, ll) in enumerate(order):
        y = 44 + 64 * (len(order) - 1 - k) + 32          # worst at the bottom, revealed first
        col = GOLD if name in ("Neural network", "Logistic") else SKY if name in ("Gradient boosting", "Random forest") else MUTED
        w = (a - 0.5) * SC
        b.append(frag(text(X0 - 16, y + 7, name, 21, NAVY, "end", "700" if col == GOLD else None),
                      rect(X0, y - 18, w, 36, col, rx=4),
                      text(X0 + w + 12, y + 7, f"{a:.3f}", 21, NAVY, "start", "700"),
                      text(1010, y + 7, f"{ll:.3f}", 20, NAVY)))
    b.append(frag(rect(40, 400, 1020, 46, NAVY, rx=8),
                  text(550, 430, "network and logistic regression tie: churn.csv was built by adding pushes to the log-odds", 19, "#fff", weight="700")))
    save("race", svg(1100, 452, 440, b))


if __name__ == "__main__":
    print("lecture 19 figures")
    maps = retina_maps()
    fig_family()
    fig_whyconv()
    fig_cnn(maps)
    fig_steps_cnn()
    fig_words()
    fig_gpt()
    fig_temp()
    fig_gen()
    fig_read()
    fig_write()
    fig_split()
    fig_race()
