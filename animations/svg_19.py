"""Lecture 19 (lab, neural networks) as click-through slides, 26 Nov 2026: the
clips DataSplit, ValidationCurve, ModelRace and DeepScale redrawn as inline
SVG with <g class="fragment"> clicks. AutoencoderPCA is dropped with its slide:
PCA was never taught (lecture 14 was cut on 13 Nov 2026).

The lab's scores are the constants of scenes_19.py (scikit-learn 1.9.1 on
materials/churn.csv, the deck's own code; this venv has no scikit-learn); the
coin-flip AUCs and the weight counts are computed here.

    cd animations && .venv/bin/python svg_19.py      # writes ../lectures/_svg/19-*.svg
"""
import numpy as np

from svg_18 import (OUT, NAVY, GOLD, MUTED, LIGHT, GREY, SKY, GOLDL, MINUS,
                    svg, text, line, circle, path, frag, arrow, Ax)

LAB_SPLIT = [("training", 4900, 1399), ("validation", 1050, 299), ("test", 1050, 300)]
LAB_SIZES = [1, 3, 5, 10, 20, 50]
LAB_VAL = {
    0.0:   [0.488987, 0.490624, 0.486720, 0.506289, 0.523066, 0.609976],
    0.001: [0.488989, 0.490569, 0.486746, 0.506211, 0.526452, 0.613834],
    0.01:  [0.489016, 0.490566, 0.486809, 0.509580, 0.517291, 0.593985],
    0.1:   [0.488598, 0.490505, 0.486516, 0.497313, 0.510328, 0.538506],
    1.0:   [0.489924, 0.490664, 0.486435, 0.486253, 0.486105, 0.486287],
}
LAB_TRAIN0 = [0.496370, 0.493677, 0.485916, 0.459344, 0.440004, 0.331063]
LAB_TEST = [("Logistic", 0.761905, 0.789849, 0.483335), ("Pruned tree", 0.694286, 0.709093, 0.539291),
            ("Random forest", 0.738095, 0.753396, 0.515703), ("Gradient boosting", 0.752381, 0.763582, 0.507959),
            ("Neural network", 0.768571, 0.790293, 0.483814)]


def th(n):
    return f"{n:,}".replace(",", " ")


def save(name, s):
    (OUT / f"19-{name}.svg").write_text(s)
    print(f"  wrote _svg/19-{name}.svg ({len(s) // 1024} kB)")


def auc(s, y):
    r = np.argsort(np.argsort(s)) + 1.0
    n1 = y.sum(); n0 = len(y) - n1
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


# ================================================================ 1. three sets
def fig_split():
    total = sum(n for _, n, _ in LAB_SPLIT)
    churned = sum(c for _, _, c in LAB_SPLIT)
    X0, W, Y, H = 40, 1020, 70, 70
    b = [text(550, 34, f"materials/churn.csv: {th(total)} customers, {100 * churned / total:.1f}% of them left", 20, MUTED),
         f'<rect x="{X0}" y="{Y}" width="{W}" height="{H}" rx="6" fill="{LIGHT}" stroke="{MUTED}" stroke-width="1.5"/>']
    cols = [NAVY, SKY, GOLD]
    heads = [(397, "training", "fits the weights", "gradient descent, as on Friday"),
             (770, "validation", "picks size and α", "30 settings, one winner"),
             (990, "test", "used once, at the end", "the number you report")]
    x = X0
    for (name, n, c), col, (cx, head, job, sub) in zip(LAB_SPLIT, cols, heads):
        w = W * n / total
        tc = "#3f6f94" if col == SKY else col
        b.append(frag(f'<rect x="{x:.1f}" y="{Y}" width="{w:.1f}" height="{H}" rx="6" fill="{col}"/>',
                      text(x + w / 2, Y + 44, th(n), 22, "#fff", weight="700"),
                      text(cx, Y + 104, head, 21, tc, weight="700"),
                      text(cx, Y + 130, f"{100 * c / n:.1f}% left", 18, MUTED),
                      text(cx, Y + 164, job, 19, NAVY, weight="700"),
                      text(cx, Y + 190, sub, 17, MUTED)))
        x += w
    b.append(frag(f'<rect x="{X0}" y="282" width="{W}" height="50" rx="8" fill="{GOLDL}"/>',
                  text(550, 314, "split once, at random, with the same share of leavers in each: stratified", 20, NAVY, weight="700")))
    save("split", svg(1100, 340, 340, b))


def fig_mistake():
    n_te, c_te = LAB_SPLIT[2][1], LAB_SPLIT[2][2]
    y = np.r_[np.ones(c_te), np.zeros(n_te - c_te)].astype(int)
    rng = np.random.default_rng(4)
    A = np.array([auc(rng.normal(size=n_te), y) for _ in range(30)])
    best = int(A.argmax())
    fresh = auc(np.random.default_rng(1004).normal(size=n_te), y)
    ax = Ax((0.44, 0.56), (0, 1), (80, 1020), (40, 250))
    b = [line(80, 250, 1020, 250, MUTED, 1.5)]
    for v in (0.45, 0.50, 0.55):
        X, _ = ax.p(v, 0)
        b += [line(X, 250, X, 256, MUTED, 1.5), text(X, 280, f"{v:.2f}", 18, MUTED)]
    b += [text(550, 312, f"AUC on the {th(n_te)} test customers", 18, MUTED),
          line(*ax.p(0.5, 0), ax.p(0.5, 0)[0], 90, MUTED, 1.5, "6 5")]
    stack, dots = {}, []
    for k, a in enumerate(A):
        key = int(round(a / 0.004)); h = stack.get(key, 0); stack[key] = h + 1
        X, _ = ax.p(a, 0)
        dots.append((X, 236 - 22 * h, k))
    b.append(frag(*[circle(X, Y, 9, SKY) for X, Y, _ in dots],
                  text(80, 380 - 30, f"30 models that are pure coin flips: AUC from {A.min():.3f} to {A.max():.3f}", 20, NAVY, "start")))
    Xb, Yb, _ = dots[best]
    b.append(frag(circle(Xb, Yb, 12, GOLD), circle(Xb, Yb, 18, "none", GOLD, 3),
                  text(1060, 172, f"best on the test set: {A[best]:.3f}", 20, GOLD, "end", "700")))
    Xf, _ = ax.p(fresh, 0)
    b.append(frag(arrow(Xb - 12, Yb - 12, Xf + 14, 116, NAVY, 2.5), circle(Xf, 110, 11, NAVY),
                  text(Xf - 20, 117, f"the same model on new customers: {fresh:.3f}", 20, NAVY, "end", "700"),
                  f'<rect x="80" y="364" width="940" height="46" rx="8" fill="{NAVY}"/>',
                  text(550, 394, "chosen on the test set, its score was luck: the test set must decide nothing", 20, "#fff", weight="700")))
    save("mistake", svg(1100, 416, 420, b))
    print(f"  coin flips: {A.min():.3f}–{A.max():.3f}, best {A[best]:.3f}, fresh {fresh:.3f}")
    return A[best], fresh


# ================================================================ 2. the validation curve
def fig_valcurve():
    lx = np.log10
    ax = Ax((lx(1), lx(50)), (0.32, 0.63), (95, 640), (16, 330))
    b = [ax.frame([], [0.35, 0.40, 0.45, 0.50, 0.55, 0.60], "hidden neurons (size)", "log-loss",
                  yfmt=lambda v: f"{v:.2f}")]
    for s in LAB_SIZES:
        X, _ = ax.p(lx(s), 0.32)
        b += [line(X, 330, X, 336, MUTED, 1.5), text(X, 356, s, 17, MUTED)]
    pts = lambda vals: [ax.p(lx(s), v) for s, v in zip(LAB_SIZES, vals)]
    PX = 690
    lines_ = [(LAB_VAL[0.0], NAVY, None, "α = 0, validation", "climbs as the network grows: 0.487 → 0.610"),
              (LAB_TRAIN0, NAVY, "8 6", "α = 0, training rows", "keeps falling, to 0.331: memorising"),
              (LAB_VAL[0.1], SKY, None, "α = 0.1, validation", "climbs less, to 0.539"),
              (LAB_VAL[1.0], GOLD, None, "α = 1, validation", "flat at 0.486 from 5 neurons to 50")]
    for k, (vals, col, dash, name, say) in enumerate(lines_):
        p = pts(vals)
        b.append(frag(path(p, col, 4, dash=dash), *[circle(x, y, 5.5, col) for x, y in p],
                      text(PX, 40 + 66 * k, name, 20, col if col != SKY else "#3f6f94", "start", "700"),
                      text(PX, 66 + 66 * k, say, 18, NAVY, "start")))
    X5, Y5 = ax.p(lx(5), LAB_VAL[1.0][2])
    b.append(frag(circle(X5, Y5, 14, "none", GOLD, 3.5),
                  f'<rect x="{PX - 8}" y="300" width="410" height="76" rx="8" fill="{NAVY}"/>',
                  text(PX + 197, 332, "5 neurons, α = 1: as good as the best,", 19, "#fff", weight="700"),
                  text(PX + 197, 360, "with the fewest weights", 19, "#fff", weight="700")))
    save("valcurve", svg(1100, 400, 420, b))


# ================================================================ 3. the scoreboard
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
                      f'<rect x="{X0}" y="{y - 18}" width="{w:.1f}" height="36" rx="4" fill="{col}"/>',
                      text(X0 + w + 12, y + 7, f"{a:.3f}", 21, NAVY, "start", "700"),
                      text(1010, y + 7, f"{ll:.3f}", 20, NAVY)))
    b.append(frag(f'<rect x="40" y="400" width="1020" height="46" rx="8" fill="{NAVY}"/>',
                  text(550, 430, "network and logistic regression tie: churn.csv was built by adding pushes to the log-odds", 19, "#fff", weight="700")))
    save("race", svg(1100, 452, 440, b))


# ================================================================ 4. what deep costs
def fig_deep():
    layers = [("input", 784), ("hidden", 1024), ("hidden", 1024), ("hidden", 2048), ("output", 10)]
    xs = [90, 300, 510, 720, 930]
    b = [text(550, 26, "MNIST: 28 × 28 = 784 pixels in, one of 10 digits out", 19, MUTED)]
    for (name, n), x in zip(layers, xs):
        hgt = float(np.clip(0.07 * n, 18, 140))
        b += [f'<rect x="{x - 24}" y="{120 - hgt / 2:.1f}" width="48" height="{hgt:.1f}" rx="4" fill="{SKY}" opacity="0.85"/>',
              text(x, 216, th(n), 20, NAVY, weight="700"), text(x, 240, name, 17, MUTED)]
    total = 0
    for k in range(4):
        a, c = layers[k][1], layers[k + 1][1]
        total += a * c
        xm = (xs[k] + xs[k + 1]) / 2
        b.append(frag(arrow(xs[k] + 30, 120, xs[k + 1] - 30, 120, GOLD, 3, 12),
                      text(xm, 96, f"{th(a)} × {th(c)}", 17, NAVY), text(xm, 160, f"= {th(a * c)}", 18, GOLD, weight="700")))
    n_img = 60000
    b.append(frag(f'<rect x="40" y="262" width="1020" height="46" rx="8" fill="{GOLDL}"/>',
                  text(550, 292, f"{th(total)} weights for {th(n_img)} images: {total / n_img:.0f} weights per image, room to memorise each one", 19, NAVY, weight="700")))
    XR, H1, K, NF = 224, 1024, 3, 64
    b.append(frag(text(40, 350, f"A chest X-ray, {XR} × {XR} = {th(XR * XR)} pixels. Fully connected to {th(H1)} neurons:", 19, NAVY, "start"),
                  text(1060, 350, f"{th(XR * XR * H1)} weights", 20, NAVY, "end", "700")))
    b.append(frag(text(40, 386, f"A convolution: {NF} filters of {K} × {K}, each slid across the whole image:", 19, NAVY, "start"),
                  text(1060, 386, f"{NF * K * K} weights", 20, GOLD, "end", "700")))
    save("deep", svg(1100, 400, 400, b))
    print(f"  deep: {total} weights, {total / n_img:.1f} per image; X-ray dense {XR * XR * H1}, conv {NF * K * K}")


if __name__ == "__main__":
    print("lecture 19 figures")
    fig_split()
    fig_mistake()
    fig_valcurve()
    fig_race()
    fig_deep()
