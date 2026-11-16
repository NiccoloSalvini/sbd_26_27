"""Lecture 17 clip: ForestVote.

One woman of MASS::Pima.te goes through a random forest and the trees vote.
The first trees disagree; the share of "yes" settles as the trees pile up.

The votes are real: row 177 of Pima.te (glucose 193, BMI 34.9, age 25,
diabetic), the 500 trees of ranger(type ~ ., Pima.tr, num.trees = 500,
mtry = 2, seed = 17), ranger 0.18.0, read with predict(..., predict.all = TRUE)
on 16 Nov 2026. VOTES is that row, tree by tree, 1 = "Yes". The animations venv
has no forest library, so the string is a constant; every count on screen is
computed from it.
"""
from scenes import *

SLOT = np.array([0, -3.3, 0])
VOTES = [int(c) for c in (
    "1011011110000011001111111101000011111101011110111101111010011101111111010011110100101110"
    "1110101100011111000101101010111111001101110000011010101011111111111110000101111111010011"
    "1110001111010111000101111010110101001111110000011101011011010011011000010110011110111100"
    "0011111010011111101010111001110001111111111101100100011101111000010100010110000100111010"
    "1110001110110111100101011111111110110100011100011111100110100011001001111111011111011010"
    "111100011011011001010001101101110110111101101001011001111111")]
assert len(VOTES) == 500


def cap(scene, s, size=26):
    return scene.caption(label(s, size).move_to(SLOT))


def tree_icon(color=CREAM):
    pts = {"r": (0, 0.55), "a": (-0.4, 0.05), "b": (0.4, 0.05), "c": (-0.65, -0.45), "d": (-0.15, -0.45)}
    P = {k: np.array([x, y, 0]) for k, (x, y) in pts.items()}
    lines = VGroup(*[Line(P[u], P[v], color=color, stroke_width=3) for u, v in ("ra", "rb", "ac", "ad")])
    nodes = VGroup(*[Dot(p, radius=0.07, color=color) for p in P.values()])
    return VGroup(lines, nodes)


class ForestVote(Stage):
    WAIT_SCALE = 1.0
    PLAY_SCALE = 1.0

    def construct(self):
        # the patient, left
        card = RoundedRectangle(width=2.9, height=2.5, corner_radius=0.15, stroke_width=2.5, color=CREAM)
        card.move_to([-5.3, 1.3, 0])
        lines = VGroup(label("a new woman", 24, GOLD), label("glucose 193", 22), label("BMI 34.9", 22), label("age 25", 22))
        lines.arrange(DOWN, buff=0.22).move_to(card)
        arrow = Arrow([-3.75, 1.3, 0], [-2.85, 1.3, 0], color=MUTED, stroke_width=4, buff=0)
        self.play(FadeIn(card), FadeIn(lines), run_time=1.0)
        cap(self, "A new woman, not one of the 200. Is she diabetic?")
        self.wait(2.8)

        # five trees
        xs = [-2.0 + 1.75 * k for k in range(5)]
        trees = [tree_icon().move_to([x, 1.5, 0]) for x in xs]
        said = [label("yes" if v else "no", 26, GOLD if v else SKY).move_to([x, 0.55, 0]) for x, v in zip(xs, VOTES[:5])]

        def show(k, t=0.8):
            self.play(FadeIn(trees[k], shift=RIGHT * 0.2), run_time=t)
            self.play(trees[k].animate.set_color(GOLD if VOTES[k] else SKY), FadeIn(said[k]), run_time=0.6)

        self.play(GrowArrow(arrow), run_time=0.5)
        show(0)
        cap(self, "One tree says yes.")
        self.wait(2.4)
        show(1)
        cap(self, "A tree grown on another sample of the 200 says no.")
        self.wait(3.2)
        for k in (2, 3, 4):
            show(k, 0.5)

        # the tally: a bar and its number
        W, XL, YB = 6.4, -2.6, -1.35
        frame = Rectangle(width=W, height=0.34, stroke_width=1.5, color=MUTED).move_to([XL + W / 2, YB, 0])
        half = Line([XL + W / 2, YB - 0.32, 0], [XL + W / 2, YB + 0.32, 0], color=MUTED, stroke_width=2)
        half_lab = label("50%", 18, MUTED).next_to(half, DOWN, buff=0.08)

        def fill(n):
            share = sum(VOTES[:n]) / n
            r = Rectangle(width=W * share, height=0.34, stroke_width=0).set_fill(GOLD, 1)
            return r.move_to([XL + W * share / 2, YB, 0])

        def count(n):
            y = sum(VOTES[:n])
            return label(f"yes: {y} of {n} trees · {round(100 * y / n)}%", 26).move_to([XL + W / 2, YB + 0.62, 0])

        bar, txt = fill(5), count(5)
        self.play(FadeIn(frame), FadeIn(half), FadeIn(half_lab), GrowFromEdge(bar, LEFT), FadeIn(txt), run_time=1.0)
        cap(self, "Ask five trees and count the votes.")
        self.wait(3.2)

        # five icons become the first five squares of 500
        COLS, S, GAP = 50, 0.105, 0.128
        gx0, gy0 = XL + (W - (COLS - 1) * GAP) / 2, 2.05

        def square(i):
            return Square(S, stroke_width=0).set_fill(GOLD if VOTES[i] else SKY, 1).move_to(
                [gx0 + (i % COLS) * GAP, gy0 - (i // COLS) * GAP, 0])

        sq = [square(i) for i in range(500)]
        self.play(*[FadeOut(s) for s in said],
                  *[Transform(trees[k], sq[k]) for k in range(5)], run_time=1.2)
        cap(self, "A forest is many trees. Each square is one tree's vote.")
        self.wait(2.6)

        shown = 5
        for n, words, hold in ((25, "Twenty-five trees.", 2.6),
                               (100, "A hundred trees.", 2.6),
                               (500, "Five hundred trees: the share has stopped moving.", 4.0)):
            new_txt = count(n)                       # out, then in: digits never garble or overlap
            cap(self, words)                         # the caption names the count before it is drawn
            self.play(FadeOut(txt), run_time=0.3)
            self.play(LaggedStart(*[FadeIn(sq[i]) for i in range(shown, n)], lag_ratio=0.9 / (n - shown)),
                      Transform(bar, fill(n)), FadeIn(new_txt),
                      run_time=1.6 if n < 500 else 2.6)
            txt = new_txt
            shown = n
            self.wait(hold)

        share = round(100 * sum(VOTES) / 500)
        cap(self, f"The forest's answer is the vote: diabetic, {share}% of the trees.")
        self.wait(4.0)
        cap(self, "She was. A single tree could have said no.")
        self.wait(4.0)


# ===================================================================== the lecture as a reel
# 16 Nov 2026: the deck articulated like lecture 16b, one clip per step.
from scenes_16b import AGE, STAY, patient_axes, fmt, RED


# ---------------------------------------------------------------- Bootstrap
class Bootstrap(Stage):
    """Ten of the 200 women of Pima.tr, drawn ten times with replacement, twice. The draws come from
    numpy's default_rng with the seeds below; the 63% / 37% of the last picture is
    1 - (1 - 1/200)^200 for the 200 women of Pima.tr."""
    WAIT_SCALE = 1.0
    PLAY_SCALE = 1.0
    SEEDS = (21, 16)

    def construct(self):
        xs = [-4.95 + 1.1 * k for k in range(10)]
        src = VGroup(*[VGroup(Circle(radius=0.34, color=CREAM, stroke_width=3).move_to([x, 2.35, 0]),
                              label(str(k + 1), 24).move_to([x, 2.35, 0])) for k, x in enumerate(xs)])
        t_src = label("ten of the 200 women", 22, MUTED).move_to([-5.3, 3.2, 0], aligned_edge=LEFT)
        t_smp = label("a sample of ten, drawn with replacement", 22, MUTED).move_to([-5.3, 0.75, 0], aligned_edge=LEFT)
        slots = VGroup(*[Circle(radius=0.34, color=MUTED, stroke_width=1.5).move_to([x, -0.1, 0]) for x in xs])
        self.play(FadeIn(src), FadeIn(t_src), run_time=1.2)
        cap(self, "Ten of the 200 women: one training set. We want many different trees.")
        self.wait(3.2)
        self.play(FadeIn(slots), FadeIn(t_smp), run_time=0.8)

        def sample(seed, first):
            draws = [int(v) for v in np.random.default_rng(seed).integers(0, 10, 10)]
            assert len(set(draws)) in (6, 7), (seed, draws)
            copies = VGroup()
            for j, i in enumerate(draws):
                slow = first and j < 3
                c = src[i].copy().set_color(GOLD)
                self.play(Indicate(src[i], color=GOLD, scale_factor=1.25), run_time=0.6 if slow else 0.25)
                self.play(c.animate.move_to(slots[j].get_center()), run_time=0.7 if slow else 0.3)
                copies.add(c)
                if first and j == 0:
                    cap(self, "Draw one woman at random, copy her, and put her back.")
                    self.wait(1.6)
                if first and j == 2:
                    cap(self, "Draw again: the same woman can come out twice.")
                    self.wait(1.2)
            out = [i for i in range(10) if i not in draws]
            marks = VGroup(*[src[i][0].copy().set_color(RED).set_stroke(width=5) for i in out])
            tally = label(f"{10 - len(out)} different women in the sample · {len(out)} left out", 24)
            tally.move_to([0, -1.25, 0])
            self.play(FadeIn(marks), FadeIn(tally), run_time=0.8)
            return VGroup(copies, marks, tally), len(out)

        one, n_out = sample(self.SEEDS[0], True)
        cap(self, f"Ten draws: some women twice, {n_out} never. Red: left out.")
        self.wait(4.0)
        self.play(FadeOut(one), run_time=0.7)
        cap(self, "Do it again: another sample, other women left out.")
        two, _ = sample(self.SEEDS[1], False)
        self.wait(3.2)

        share = 1 - (1 - 1 / 200) ** 200
        W = 7.0
        inb = Rectangle(width=W * share, height=0.36, stroke_width=0).set_fill(GOLD, 1)
        oob = Rectangle(width=W * (1 - share), height=0.36, stroke_width=0).set_fill(RED, 1)
        inb.move_to([-W / 2 + W * share / 2, -2.2, 0])
        oob.next_to(inb, RIGHT, buff=0)
        l_in = label(f"{round(100 * share)}% in the sample", 22, GOLD).next_to(inb, UP, buff=0.12).align_to(inb, LEFT)
        l_out = label(f"{round(100 * (1 - share))}% left out", 22, RED).next_to(oob, UP, buff=0.12).align_to(oob, RIGHT)
        self.play(FadeOut(two[2]), run_time=0.4)
        self.play(GrowFromEdge(inb, LEFT), GrowFromEdge(oob, LEFT), FadeIn(l_in), FadeIn(l_out), run_time=1.2)
        cap(self, "With all 200 women: each sample holds about 63% of them.")
        self.wait(4.0)
        cap(self, "One tree per sample. The women left out test it for free.")
        self.wait(4.4)


# --------------------------------------------------------------- Decorrelate
# The variable at the root of each of the 500 trees, ranger(type ~ ., Pima.tr, num.trees = 500,
# seed = 17), read with treeInfo(rf, k)$splitvarName[1] on 16 Nov 2026 (ranger 0.18.0).
ROOTS = [("glucose", 402, 140), ("age", 85, 125), ("BMI", 6, 73), ("pregnancies", 6, 66),
         ("skin fold", 0, 43), ("family history", 1, 29), ("blood pressure", 0, 24)]   # name, mtry = 7, mtry = 2
assert sum(r[1] for r in ROOTS) == 500 and sum(r[2] for r in ROOTS) == 500


class Decorrelate(Stage):
    """The three pairs lit in the middle are an illustration of 'two variables on
    offer'; the counts are the forest's."""
    WAIT_SCALE = 1.0
    PLAY_SCALE = 1.0

    def construct(self):
        ys = [2.25 - 0.66 * k for k in range(7)]
        NX, BX, FX, UNIT = -3.35, -3.1, 2.3, 3.9 / 500
        names = VGroup()
        for (name, _, _), y in zip(ROOTS, ys):
            t = label(name, 24)
            names.add(t.move_to([NX - t.width / 2, y, 0]))
        head = label("first question of each of 500 trees", 22, MUTED).move_to([NX, 3.25, 0], aligned_edge=RIGHT)
        self.play(FadeIn(names), run_time=1.2)
        cap(self, "Seven measurements per woman. Which one starts the tree?")
        self.wait(3.4)

        def bars(col, x0, color):
            g = VGroup()
            for r, y in zip(ROOTS, ys):
                w = max(r[col] * UNIT, 0.03)
                b = Rectangle(width=w, height=0.36, stroke_width=0).set_fill(color, 1).move_to([x0 + w / 2, y, 0])
                g.add(VGroup(b, label(str(r[col]), 22, color).next_to(b, RIGHT, buff=0.12)))
            return g

        h1 = label("all seven on offer", 24, SKY).move_to([BX, 3.05, 0], aligned_edge=LEFT)
        b1 = bars(1, BX, SKY)
        self.play(FadeIn(h1), run_time=0.6)
        self.play(LaggedStart(*[AnimationGroup(GrowFromEdge(g[0], LEFT), FadeIn(g[1])) for g in b1], lag_ratio=0.12),
                  run_time=2.2)
        cap(self, "On 500 samples, 402 trees start with glucose: all alike.")
        self.wait(4.2)
        cap(self, "Trees alike make the same mistakes: voting cannot fix that.")
        self.wait(4.0)

        cap(self, "The trick: offer each question only two variables, at random.")
        for a, b, pick in ((2, 6, 2), (0, 4, 0), (1, 5, 1), (3, 4, 3)):
            self.play(names[a].animate.set_color(GOLD), names[b].animate.set_color(GOLD), run_time=0.5)
            ring = SurroundingRectangle(names[pick], color=GOLD, buff=0.1, stroke_width=3)
            self.play(Create(ring), run_time=0.5)
            self.wait(1.0)
            self.play(FadeOut(ring), names[a].animate.set_color(CREAM), names[b].animate.set_color(CREAM), run_time=0.4)

        h2 = label("two at random", 24, GOLD).move_to([FX, 3.05, 0], aligned_edge=LEFT)
        b2 = bars(2, FX, GOLD)
        self.play(FadeIn(h2), run_time=0.6)
        self.play(LaggedStart(*[AnimationGroup(GrowFromEdge(g[0], LEFT), FadeIn(g[1])) for g in b2], lag_ratio=0.12),
                  run_time=2.2)
        cap(self, "Now only 140 start with glucose. Every variable gets a turn.")
        self.wait(4.4)
        cap(self, "Different trees, different mistakes: the vote cancels them.")
        self.wait(4.4)


# ------------------------------------------------------------ BoostResiduals
LAMBDA = 0.5          # the deck says 0.01 to 0.1; one half here so that each step is visible


def stump(res):
    """The one cut on age that lowers the RSS of the residuals most: (index, left mean, right mean)."""
    best = None
    for j in range(1, len(res)):
        l, r = res[:j], res[j:]
        ml, mr = sum(l) / len(l), sum(r) / len(r)
        v = sum((x - ml) ** 2 for x in l) + sum((x - mr) ** 2 for x in r)
        if best is None or v < best[0] - 1e-12:
            best = (v, j, ml, mr)
    return best[1:]


def boost(rounds):
    f = [0.0] * len(AGE)
    for _ in range(rounds):
        res = [y - p for y, p in zip(STAY, f)]
        j, ml, mr = stump(res)
        f = [p + LAMBDA * (ml if i < j else mr) for i, p in enumerate(f)]
    return f, sum((y - p) ** 2 for y, p in zip(STAY, f))


class BoostResiduals(Stage):
    WAIT_SCALE = 1.0
    PLAY_SCALE = 1.0

    def construct(self):
        ax, extra = patient_axes()
        dots = VGroup(*[Dot(ax.c2p(a, s), radius=0.1, color=CREAM) for a, s in zip(AGE, STAY)])
        edges = [44] + [(a + b) / 2 for a, b in zip(AGE[:-1], AGE[1:])] + [94]

        def stair(f):                                   # always 16 corners, so one staircase morphs into the next
            pts = []
            for k, v in enumerate(f):
                pts += [ax.c2p(edges[k], v), ax.c2p(edges[k + 1], v)]
            return VMobject(color=SKY, stroke_width=5).set_points_as_corners(pts)

        def misses(f):
            return VGroup(*[Line(ax.c2p(a, p), ax.c2p(a, y), color=RED, stroke_width=3)
                            for a, y, p in zip(AGE, STAY, f)])

        X0, UNIT = 2.3, 3.6 / 400
        t_q = label("small trees added", 22, MUTED).move_to([X0, 2.6, 0], aligned_edge=LEFT)
        t_e = label("error left", 22, MUTED).move_to([X0, 1.0, 0], aligned_edge=LEFT)
        qnum = lambda k: label(str(k), 44, GOLD).move_to([X0, 1.95, 0], aligned_edge=LEFT)
        enum = lambda r: label(fmt(round(r, 1)), 24).move_to([X0, -0.15, 0], aligned_edge=LEFT)

        def ebar(r):
            w = max(r * UNIT, 0.02)
            return Rectangle(width=w, height=0.34, stroke_width=0).set_fill(CREAM, 1).move_to([X0 + w / 2, 0.4, 0])

        f, r = boost(0)
        cur, red, bar, qn, en = stair(f), misses(f), ebar(r), qnum(0), enum(r)
        self.play(Create(ax), FadeIn(extra), FadeIn(dots), run_time=1.4)
        self.play(Create(cur), FadeIn(t_q), FadeIn(qn), FadeIn(t_e), GrowFromEdge(bar, LEFT), FadeIn(en), run_time=1.2)
        cap(self, "Start by predicting zero days for everyone.")
        self.wait(2.8)
        self.play(FadeIn(red), run_time=0.8)
        cap(self, "Red: the mistakes. They are all that is left to learn.")
        self.wait(3.4)

        def step(k, t, hold):
            nonlocal qn, en
            f, r = boost(k)
            self.play(Transform(cur, stair(f)), Transform(red, misses(f)), Transform(bar, ebar(r)),
                      FadeOut(qn), FadeOut(en), run_time=t)
            qn, en = qnum(k), enum(r)
            self.play(FadeIn(qn), FadeIn(en), run_time=min(0.4, t * 0.5))
            self.wait(hold)

        cap(self, "A tiny tree, one question, is fitted to the mistakes.")
        self.wait(1.4)
        step(1, 1.2, 1.2)
        cap(self, "Only half of it is added. The mistakes get shorter.")
        self.wait(3.4)
        cap(self, "A new tiny tree for the mistakes that are left. Add half.")
        step(2, 1.2, 2.4)
        step(3, 1.0, 1.6)
        cap(self, "Again and again: each tree repairs a little.")
        for k in range(4, 21):
            step(k, 0.3, 0.05)
        self.wait(1.6)
        cap(self, "Twenty small trees in a row: almost no error left.")
        self.wait(4.0)
        cap(self, "A forest votes in parallel. Boosting corrects in sequence.")
        self.wait(4.2)
        cap(self, "Too many rounds memorise: cross-validation says when to stop.")
        self.wait(4.2)
