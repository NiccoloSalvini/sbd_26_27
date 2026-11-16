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
        lines = VGroup(label("one patient", 24, GOLD), label("glucose 193", 22), label("BMI 34.9", 22), label("age 25", 22))
        lines.arrange(DOWN, buff=0.22).move_to(card)
        arrow = Arrow([-3.75, 1.3, 0], [-2.85, 1.3, 0], color=MUTED, stroke_width=4, buff=0)
        self.play(FadeIn(card), FadeIn(lines), run_time=1.0)
        cap(self, "One patient. Is she diabetic?")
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
        cap(self, "A tree grown on another sample of patients says no.")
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
