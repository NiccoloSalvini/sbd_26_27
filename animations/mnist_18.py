"""Lecture 18: a small network trained on MNIST, for the slides (26 Nov 2026).

Niccolò wanted the lecture to open on what a network *does* before the maths:
it reads pictures. This script trains a 784-64-10 network in plain numpy on the
60 000 MNIST training digits, then writes what the deck needs, so every number
on those slides is computed here:

    lectures/media/18-mnist-grid.png   the first 90 test digits, navy on white
    lectures/_svg/18-pixels.svg        one test digit and a 6 x 6 patch of its numbers
    lectures/media/18-mnist-net.js     the weights, int8, for the draw-a-digit slide

    cd animations && .venv/bin/python mnist_18.py

The four MNIST files come from PyTorch's mirror and are checked against their
sha256 before use. Training is seeded; the accuracy it prints is on the 10 000
test digits, with the int8 weights the browser uses.
"""
import base64
import gzip
import hashlib
import json
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
DATA = HERE / ".mnist"
LECT = HERE.parent / "lectures"
MIRROR = "https://ossci-datasets.s3.amazonaws.com/mnist/"
FILES = {
    "train-images-idx3-ubyte.gz": "440fcabf73cc546fa21475e81ea370265605f56be210a4024d2ca8f203523609",
    "train-labels-idx1-ubyte.gz": "3552534a0a558bbed6aed32b30c495cca23d567ec52cac8be1a0730e8010255c",
    "t10k-images-idx3-ubyte.gz": "8d422c7b0a1c1c79245a5bcf07fe86e33eeafee792b84584aec276f5a2dbc4e6",
    "t10k-labels-idx1-ubyte.gz": "f7ae60f92e00ec6debd23a6088c31dbd2371eca3ffa0defaefb259924204aec6",
}
NAVY, GOLD = (0, 47, 87), "#b8860b"


def fetch():
    DATA.mkdir(exist_ok=True)
    for name, sha in FILES.items():
        f = DATA / name
        if not f.exists():
            urllib.request.urlretrieve(MIRROR + name, f)
        assert hashlib.sha256(f.read_bytes()).hexdigest() == sha, name


def images(name):
    raw = gzip.decompress((DATA / name).read_bytes())
    n = int.from_bytes(raw[4:8], "big")
    return np.frombuffer(raw, np.uint8, offset=16).reshape(n, 28, 28)


def labels(name):
    return np.frombuffer(gzip.decompress((DATA / name).read_bytes()), np.uint8, offset=8)


def shift(batch, rng):
    """Move each digit up to 2 pixels in each direction: drawings are never centred like MNIST."""
    out = np.zeros_like(batch)
    for i, img in enumerate(batch):
        dy, dx = rng.integers(-2, 3, 2)
        out[i] = np.roll(np.roll(img, dy, 0), dx, 1)
    return out


def forward(X, W1, b1, W2, b2):
    h = np.maximum(X @ W1 + b1, 0)
    o = h @ W2 + b2
    o = np.exp(o - o.max(1, keepdims=True))
    return h, o / o.sum(1, keepdims=True)


def train(Xtr, ytr, hidden=64, epochs=12, lr=0.1, batch=100, seed=18):
    rng = np.random.default_rng(seed)
    W1 = rng.normal(0, np.sqrt(2 / 784), (784, hidden)); b1 = np.zeros(hidden)
    W2 = rng.normal(0, np.sqrt(2 / hidden), (hidden, 10)); b2 = np.zeros(10)
    Y = np.eye(10)[ytr]
    for ep in range(epochs):
        order = rng.permutation(len(Xtr))
        for k in range(0, len(order), batch):
            idx = order[k:k + batch]
            X = shift(Xtr[idx], rng).reshape(len(idx), 784) / 255
            h, p = forward(X, W1, b1, W2, b2)
            g = (p - Y[idx]) / len(idx)                 # softmax + cross-entropy
            gh = (g @ W2.T) * (h > 0)
            W2 -= lr * h.T @ g; b2 -= lr * g.sum(0)
            W1 -= lr * X.T @ gh; b1 -= lr * gh.sum(0)
        if ep == epochs // 2:
            lr /= 2
    return W1, b1, W2, b2


def q8(a):
    s = float(np.abs(a).max()) / 127
    return np.round(a / s).astype(np.int8), s


def grid_png(X, path, cols=15, rows=6, scale=3, gap=8):
    cell = 28 * scale
    W, H = cols * cell + (cols - 1) * gap, rows * cell + (rows - 1) * gap
    img = np.full((H, W, 3), 255, np.uint8)
    for i in range(cols * rows):
        r, c = divmod(i, cols)
        d = np.kron(X[i], np.ones((scale, scale))) / 255
        y0, x0 = r * (cell + gap), c * (cell + gap)
        for ch in range(3):
            img[y0:y0 + cell, x0:x0 + cell, ch] = (255 - d * (255 - NAVY[ch])).astype(np.uint8)
    Image.fromarray(img).save(path, optimize=True)


def pixels_svg(img, path, r0, c0, n=6):
    """Left: the digit as 784 grey squares. Right, on a click: one n x n patch as numbers."""
    cs, ox, oy = 15, 20, 20
    out = [f'<svg viewBox="0 0 1140 470" width="1140" height="470" xmlns="http://www.w3.org/2000/svg" '
           'font-family="Libre Franklin, sans-serif" style="display:block;margin:0 auto">']
    for r in range(28):
        for c in range(28):
            v = int(img[r, c]); g = 255 - v
            out.append(f'<rect x="{ox + c * cs}" y="{oy + r * cs}" width="{cs}" height="{cs}" '
                       f'fill="rgb({g},{g},{g})" stroke="#e3e7ea" stroke-width="0.5"/>')
    out.append(f'<text x="{ox}" y="{oy + 28 * cs + 30}" font-size="18" '
               'fill="#5f6b75">784 squares, 28 × 28: each a number, 0 white to 255 black</text>')
    out.append('<g class="fragment">')
    out.append(f'<rect x="{ox + c0 * cs}" y="{oy + r0 * cs}" width="{n * cs}" height="{n * cs}" fill="none" '
               f'stroke="{GOLD}" stroke-width="3"/>')
    bx, by, bs = 580, 40, 58
    out.append(f'<line x1="{ox + (c0 + n) * cs}" y1="{oy + r0 * cs}" x2="{bx}" y2="{by}" stroke="{GOLD}" stroke-width="1.5"/>')
    out.append(f'<line x1="{ox + (c0 + n) * cs}" y1="{oy + (r0 + n) * cs}" x2="{bx}" y2="{by + n * bs}" stroke="{GOLD}" stroke-width="1.5"/>')
    for r in range(n):
        for c in range(n):
            v = int(img[r0 + r, c0 + c]); g = 255 - v
            fg = "#ffffff" if v > 120 else "#002f57"
            out.append(f'<rect x="{bx + c * bs}" y="{by + r * bs}" width="{bs}" height="{bs}" fill="rgb({g},{g},{g})" '
                       'stroke="#c9d1d9" stroke-width="1"/>')
            out.append(f'<text x="{bx + c * bs + bs / 2}" y="{by + r * bs + bs / 2 + 7}" text-anchor="middle" '
                       f'font-size="19" font-weight="600" fill="{fg}">{v}</text>')
    out.append(f'<text x="{bx + n * bs / 2}" y="{by + n * bs + 34}" text-anchor="middle" font-size="18" fill="#5f6b75">'
               'the gold square, as the network receives it</text>')
    out.append('</g></svg>')
    Path(path).write_text("\n".join(out) + "\n")


def main():
    fetch()
    Xtr, ytr = images("train-images-idx3-ubyte.gz"), labels("train-labels-idx1-ubyte.gz")
    Xte, yte = images("t10k-images-idx3-ubyte.gz"), labels("t10k-labels-idx1-ubyte.gz")
    W1, b1, W2, b2 = train(Xtr, ytr)
    q = {k: q8(v) for k, v in dict(W1=W1, b1=b1, W2=W2, b2=b2).items()}
    deq = [q[k][0].astype(float) * q[k][1] for k in ("W1", "b1", "W2", "b2")]
    _, p = forward(Xte.reshape(-1, 784) / 255, *deq)
    pred = p.argmax(1)
    acc = (pred == yte).mean()
    nweights = W1.size + b1.size + W2.size + b2.size
    print(f"weights: {nweights}   test accuracy (int8 weights): {acc:.4f}   wrong: {(pred != yte).sum()} of {len(yte)}")

    LECT.joinpath("media").mkdir(exist_ok=True)
    grid_png(Xte, LECT / "media" / "18-mnist-grid.png")
    i = 0                                           # the first test digit, a 7
    print(f"test digit {i}: label {yte[i]}, probabilities", np.round(p[i], 3))
    pixels_svg(Xte[i], LECT / "_svg" / "18-pixels.svg", r0=6, c0=12)

    net = {k: base64.b64encode(q[k][0].tobytes()).decode() for k in q}
    net.update({f"s_{k}": q[k][1] for k in q}, hidden=W1.shape[1], accuracy=round(float(acc), 4),
               weights=int(nweights))
    (LECT / "media" / "18-mnist-net.js").write_text("window.MNIST_NET = " + json.dumps(net) + ";\n")


if __name__ == "__main__":
    main()
