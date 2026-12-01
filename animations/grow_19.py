"""Lecture 19 · build a network, neuron by neuron (29 Nov 2026).

Niccolò asked for a demo that is deliberately silly and very simple but has to
impress: a tiny network on 2D points, with neurons and layers added by clicking,
and the boundary bending as it learns. Training in the page could land in a bad
valley in front of the class (the project rule since lecture 18), so every network
is trained here, from many starts, and the page only replays the best run: the
weights at 48 moments of its training, which the page interpolates.

Three pictures to draw, each 500 points to learn from and 500 new ones:
    heart   inside the heart curve (x² + y² − 1)³ − x² y³ < 0
    smiley  a face: inside the disc, outside the two eyes and the mouth
    spiral  two bands that wind round the centre

Networks: 1 to 3 hidden layers of 1 to 8 tanh neurons, a sigmoid output,
cross-entropy, full-batch Adam with a cosine-decaying step, from STARTS starts.

    cd animations && .venv/bin/python grow_19.py      # writes ../lectures/media/19-grow-data.js
"""
import base64
import json
import sys
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent.parent / "lectures" / "media" / "19-grow-data.js"
XR, YR = (-1.5, 1.5), (-1.35, 1.65)
N = 500
LAYERS, NEURONS = (1, 2, 3), tuple(range(1, 9))
STARTS, STEPS, SNAPS = 16, 3000, 48
LR0, LR1, WD = 0.03, 0.002, 1e-4
TWIST = 5.0                     # radians of extra turn per unit of radius


def heart(P):
    x, y = P[:, 0] / 1.15, P[:, 1] / 1.15
    return ((x * x + y * y - 1) ** 3 - x * x * y ** 3) < 0


def smiley(P):
    x, y = P[:, 0], P[:, 1] - 0.15
    face = x * x + y * y < 1.25 ** 2
    eyes = ((x - 0.45) ** 2 + (y - 0.4) ** 2 < 0.25 ** 2) | ((x + 0.45) ** 2 + (y - 0.4) ** 2 < 0.25 ** 2)
    r = np.hypot(x, y + 0.05)
    mouth = (np.abs(r - 0.68) < 0.15) & (y < -0.05)
    return face & ~eyes & ~mouth


def spiral(P):
    x, y = P[:, 0], P[:, 1] - 0.15
    r, th = np.hypot(x, y), np.arctan2(y, x)
    return (np.floor((th - TWIST * r) / np.pi) % 2) == 0


SHAPES = {"heart": heart, "smiley": smiley, "spiral": spiral}


def points(rng, n, f):
    P = np.c_[rng.uniform(*XR, n), rng.uniform(*YR, n)]
    return P, f(P).astype(float)


def sizes(L, n):
    return [2] + [n] * L + [1]


def init(L, n, S, rng):
    sz = sizes(L, n)
    return [(rng.normal(0, 1 / np.sqrt(a), (S, a, b)), np.zeros((S, 1, b))) for a, b in zip(sz[:-1], sz[1:])]


def forward(params, X):
    A, acts = np.broadcast_to(X, (params[0][0].shape[0],) + X.shape), []
    for k, (W, B) in enumerate(params):
        Z = A @ W + B
        if k < len(params) - 1:
            A = np.tanh(Z)
            acts.append(A)
        else:
            return acts, 1 / (1 + np.exp(-Z[..., 0]))


def train(L, n, X, y, seed):
    rng = np.random.default_rng(seed)
    params = init(L, n, STARTS, rng)
    m = [[np.zeros_like(W), np.zeros_like(B)] for W, B in params]
    v = [[np.zeros_like(W), np.zeros_like(B)] for W, B in params]
    keep = sorted(set(int(round(STEPS * (k / (SNAPS - 1)) ** 2)) for k in range(SNAPS)))
    snaps = []
    Xb = np.broadcast_to(X, (STARTS,) + X.shape)
    for t in range(STEPS + 1):
        acts, p = forward(params, X)
        if t in keep:
            snaps.append((t, [(W.copy(), B.copy()) for W, B in params]))
        if t == STEPS:
            break
        lr = LR1 + 0.5 * (LR0 - LR1) * (1 + np.cos(np.pi * t / STEPS))
        dZ = ((p - y) / len(y))[..., None]                       # (S, N, 1)
        ins = [Xb] + acts
        for k in range(len(params) - 1, -1, -1):
            W, B = params[k]
            gW = ins[k].transpose(0, 2, 1) @ dZ + 2 * WD * W
            gB = dZ.sum(1, keepdims=True)
            if k:
                dZ = (dZ @ W.transpose(0, 2, 1)) * (1 - acts[k - 1] ** 2)
            for j, g in enumerate((gW, gB)):
                m[k][j] = 0.9 * m[k][j] + 0.1 * g
                v[k][j] = 0.999 * v[k][j] + 0.001 * g * g
                mh, vh = m[k][j] / (1 - 0.9 ** (t + 1)), v[k][j] / (1 - 0.999 ** (t + 1))
                upd = lr * mh / (np.sqrt(vh) + 1e-8)
                if j == 0:
                    params[k] = (params[k][0] - upd, params[k][1])
                else:
                    params[k] = (params[k][0], params[k][1] - upd)
    _, p = forward(params, X)
    pc = np.clip(p, 1e-9, 1 - 1e-9)
    loss = -np.mean(y * np.log(pc) + (1 - y) * np.log(1 - pc), axis=1)
    best = int(np.argmin(loss))
    return best, loss, snaps


def flat(params, s):
    """One start's weights as one vector: per layer, W row by row (inputs × outputs), then b."""
    return np.concatenate([np.r_[W[s].ravel(), B[s].ravel()] for W, B in params])


def main():
    only = sys.argv[1:]
    data = dict(xr=XR, yr=YR, shapes={})
    for name, f in SHAPES.items():
        if only and name not in only:
            continue
        X, y = points(np.random.default_rng(19), N, f)
        Xn, yn = points(np.random.default_rng(1900), N, f)
        sh = dict(train=[[round(a, 3), round(b, 3), int(c)] for (a, b), c in zip(X, y)],
                  fresh=[[round(a, 3), round(b, 3), int(c)] for (a, b), c in zip(Xn, yn)], nets={})
        print(f"{name}: {int(y.sum())} of {N} inside")
        print(f"  layers neurons weights  right/{N}  new/{N}  loss   (worst start)")
        for L in LAYERS:
            for n in NEURONS:
                best, loss, snaps = train(L, n, X, y, seed=1000 * L + n)
                steps, right, fresh, Q, scale = [], [], [], [], []
                for t, params in snaps:
                    w = flat(params, best)
                    one = [(W[best:best + 1], B[best:best + 1]) for W, B in params]
                    right.append(int(((forward(one, X)[1][0] > 0.5) == (y > 0.5)).sum()))
                    fresh.append(int(((forward(one, Xn)[1][0] > 0.5) == (yn > 0.5)).sum()))
                    sc = float(np.abs(w).max()) / 32767 or 1e-9
                    Q.append(np.round(w / sc).astype("<i2"))
                    scale.append(float(f"{sc:.4e}"))
                    steps.append(t)
                nw = len(Q[0])
                sh["nets"][f"{L}x{n}"] = dict(weights=nw, steps=steps, right=right, fresh=fresh, scale=scale,
                                              q=base64.b64encode(np.concatenate(Q).tobytes()).decode())
                print(f"  {L:>6} {n:>7} {nw:>7}  {right[-1]:>9}  {fresh[-1]:>7}  {loss[best]:.3f}  ({loss.max():.3f})")
        data["shapes"][name] = sh
    if only:
        print("partial run: nothing written")
        return
    OUT.write_text("// Generated by animations/grow_19.py: do not edit by hand.\nwindow.GROW19 = "
                   + json.dumps(data, separators=(",", ":")) + ";\n")
    print(f"wrote {OUT.name} ({OUT.stat().st_size // 1024} kB)")


if __name__ == "__main__":
    main()
