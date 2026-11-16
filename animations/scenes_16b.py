"""Lecture 16b clips: WhichQuestion, BestCut.

The reel look Niccolò asked for on 16 Nov 2026 after 3Blue1Brown's transformer
video: one object on screen from start to end, moved rather than replaced; a
bar next to every number; almost no text, the lecturer speaks.

WhichQuestion: ten invented patients, five diabetic, and two candidate
questions. The same ten dots fall into two groups under each question; the
share of diabetic patients in each group is a bar.

BestCut: the eight patients of the deck's by-hand slide (age, days in
hospital). The cut sweeps over the seven midpoints; each side predicts its
mean, and the residual sum of squares of each cut is a bar. Every number is
computed here from AGE and STAY.
"""
from scenes import *

SLOT = np.array([0, -3.3, 0])


def cap(scene, s, size=26):
    return scene.caption(label(s, size).move_to(SLOT))


# ------------------------------------------------------------ WhichQuestion
DIAB = [1, 1, 1, 1, 1, 0, 0, 0, 0, 0]
QUESTIONS = {                                   # question -> (indices answering yes, answering no)
    "Glucose above 125?": ([0, 1, 2, 3, 5], [4, 6, 7, 8, 9]),     # 4 of 5, 1 of 5
    "Older than 50?":     ([0, 2, 4, 6, 8], [1, 3, 5, 7, 9]),     # 3 of 5, 2 of 5
}


class WhichQuestion(Stage):
    WAIT_SCALE = 1.0
    PLAY_SCALE = 1.0

    def construct(self):
        dots = VGroup(*[Circle(radius=0.2, color=GOLD if d else SKY, stroke_width=4)
                        .set_fill(GOLD if d else NAVY, 1) for d in DIAB])
        dots.arrange(RIGHT, buff=0.26).move_to([0, 2.55, 0])
        home = [d.get_center().copy() for d in dots]
        legend = VGroup(label("gold: diabetic", 22, GOLD), label("blue: not diabetic", 22, SKY))
        legend.arrange(RIGHT, buff=0.8).move_to([0, 3.45, 0])

        self.play(LaggedStart(*[FadeIn(d, shift=DOWN * 0.2) for d in dots], lag_ratio=0.08), run_time=1.6)
        self.play(FadeIn(legend), run_time=0.6)
        cap(self, "Ten patients. Five are diabetic.")
        self.wait(3.0)
        cap(self, "A tree asks one yes/no question at a time. Which one first?")
        self.wait(3.2)

        def split(question, gold_box=False):
            yes, no = QUESTIONS[question]
            box = RoundedRectangle(width=4.6, height=0.8, corner_radius=0.12, stroke_width=3,
                                   color=GOLD if gold_box else CREAM).move_to([0, 1.35, 0])
            qtext = label(question, 28).move_to(box)
            sides, moves, extras = [], [], VGroup()
            for idx, x, word in ((yes, -2.9, "yes"), (no, 2.9, "no")):
                tray = RoundedRectangle(width=3.6, height=0.9, corner_radius=0.12, stroke_width=0)
                tray.set_fill(CREAM, 0.08).move_to([x, -0.35, 0])
                branch = Line(box.get_bottom(), tray.get_top(), color=MUTED, stroke_width=3)
                wlab = label(word, 22, MUTED).move_to(branch.get_center() + np.array([np.sign(x) * 0.55, 0.12, 0]))
                order = sorted(idx, key=lambda i: -DIAB[i])           # gold first inside a tray
                for k, i in enumerate(order):
                    moves.append(dots[i].animate.move_to([x + (k - 2) * 0.62, -0.35, 0]))
                n = sum(DIAB[i] for i in idx)
                frame = Rectangle(width=3.0, height=0.22, stroke_width=1.5, color=MUTED).move_to([x, -1.75, 0])
                fill = Rectangle(width=3.0 * n / 5, height=0.22, stroke_width=0).set_fill(GOLD, 1)
                fill.align_to(frame, LEFT).align_to(frame, DOWN)
                count = label(f"{n} of 5 diabetic", 24).move_to([x, -1.25, 0])
                sides.append(VGroup(tray, branch, wlab))
                extras.add(count, frame, fill)
            self.play(FadeIn(box), FadeIn(qtext), run_time=0.8)
            self.play(*[FadeIn(s) for s in sides], run_time=0.6)
            self.play(*moves, run_time=1.8)
            self.play(FadeIn(extras), run_time=0.8)
            return VGroup(box, qtext, *sides, extras)

        def reset(stuff):
            self.play(FadeOut(stuff), *[d.animate.move_to(h) for d, h in zip(dots, home)], run_time=1.4)

        first = split("Glucose above 125?")
        cap(self, "Glucose: each group is almost one colour.")
        self.wait(4.0)
        reset(first)

        second = split("Older than 50?")
        cap(self, "Age: both groups are still mixed.")
        self.wait(4.0)
        reset(second)

        split("Glucose above 125?", gold_box=True)
        cap(self, "So the tree asks about glucose first.")
        self.wait(3.5)
        cap(self, "Then it asks again, inside each group.")
        self.wait(3.5)


# ------------------------------------------------------------------ BestCut
AGE = [48, 55, 61, 67, 72, 78, 84, 90]
STAY = [3, 4, 3, 5, 8, 9, 7, 12]
CUTS = [(a + b) / 2 for a, b in zip(AGE[:-1], AGE[1:])]


def cut_stats(c):
    left = [s for a, s in zip(AGE, STAY) if a < c]
    right = [s for a, s in zip(AGE, STAY) if a >= c]
    ml, mr = sum(left) / len(left), sum(right) / len(right)
    rss = sum((s - ml) ** 2 for s in left) + sum((s - mr) ** 2 for s in right)
    return ml, mr, rss


def fmt(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


class BestCut(Stage):
    WAIT_SCALE = 1.0
    PLAY_SCALE = 1.0

    def construct(self):
        ax = Axes(x_range=[44, 94, 10], y_range=[0, 13, 5], x_length=6.2, y_length=4.2,
                  axis_config={"color": MUTED, "include_tip": False, "stroke_width": 1.5})
        ax.move_to([-3.6, 0.55, 0])
        ticks = VGroup(*[label(str(v), 18, MUTED).next_to(ax.c2p(v, 0), DOWN, buff=0.15) for v in (50, 60, 70, 80, 90)],
                       *[label(str(v), 18, MUTED).next_to(ax.c2p(44, v), LEFT, buff=0.15) for v in (5, 10)])
        xlab = label("age", 20, MUTED).next_to(ax, DOWN, buff=0.45)
        ylab = label("days in hospital", 20, MUTED).next_to(ax, UP, buff=0.15).align_to(ax, LEFT)
        dots = VGroup(*[Dot(ax.c2p(a, s), radius=0.1, color=CREAM) for a, s in zip(AGE, STAY)])

        self.play(Create(ax), FadeIn(ticks), FadeIn(xlab), FadeIn(ylab), run_time=1.4)
        self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.1), run_time=1.4)
        cap(self, "Eight patients: their age, and their days in hospital.")
        self.wait(3.2)

        # right panel: one bar per cut
        title = label("error left over", 24).move_to([4.1, 3.3, 0])
        X0, UNIT = 3.05, 2.5 / 60
        rows = []
        for k, c in enumerate(CUTS):
            y = 2.55 - k * 0.62
            name = label(f"age < {fmt(c)}", 20, MUTED)
            name.move_to([X0 - 0.15 - name.width / 2, y, 0])
            rows.append((name, y))

        def picture(c):
            ml, mr, rss = cut_stats(c)
            line = Line(ax.c2p(c, 0), ax.c2p(c, 13), color=GOLD, stroke_width=4)
            lseg = Line(ax.c2p(44, ml), ax.c2p(c, ml), color=SKY, stroke_width=5)
            rseg = Line(ax.c2p(c, mr), ax.c2p(94, mr), color=SKY, stroke_width=5)
            res = VGroup(*[DashedLine(ax.c2p(a, s), ax.c2p(a, ml if a < c else mr), color=MUTED,
                                      stroke_width=2, dash_length=0.07)
                           for a, s in zip(AGE, STAY) if abs(s - (ml if a < c else mr)) > 1e-9])
            llab = label(fmt(ml), 20, SKY).next_to(lseg.get_start(), UR, buff=0.08)
            rlab = label(fmt(mr), 20, SKY).next_to(rseg.get_end(), UL, buff=0.08)
            return line, lseg, rseg, res, llab, rlab

        def bar(k, color=CREAM):
            _, _, rss = cut_stats(CUTS[k])
            y = rows[k][1]
            b = Rectangle(width=rss * UNIT, height=0.3, stroke_width=0).set_fill(color, 1)
            b.move_to([X0 + rss * UNIT / 2, y, 0])
            v = label(fmt(rss), 20, color).next_to(b, RIGHT, buff=0.12)
            return b, v

        cur = picture(CUTS[0])
        self.play(Create(cur[0]), run_time=0.7)
        cap(self, "Try a cut. Each side predicts its own average.")
        self.play(Create(cur[1]), Create(cur[2]), FadeIn(cur[4]), FadeIn(cur[5]), run_time=1.0)
        self.wait(2.6)
        cap(self, "The error: how far each patient is from that average.")
        self.play(FadeIn(cur[3]), run_time=0.8)
        self.play(FadeIn(title), FadeIn(rows[0][0]), run_time=0.6)
        bars = [bar(0)]
        self.play(GrowFromEdge(bars[0][0], LEFT), FadeIn(bars[0][1]), run_time=1.0)
        self.wait(2.6)

        cap(self, "Now try every cut, and keep the error of each.")
        for k in range(1, len(CUTS)):
            new = picture(CUTS[k])
            self.play(FadeOut(cur[3]), run_time=0.3)
            self.play(*[Transform(cur[j], new[j]) for j in (0, 1, 2, 4, 5)], run_time=1.0)
            cur = (cur[0], cur[1], cur[2], new[3], cur[4], cur[5])
            self.play(FadeIn(cur[3]), FadeIn(rows[k][0]), run_time=0.5)
            bars.append(bar(k))
            self.play(GrowFromEdge(bars[k][0], LEFT), FadeIn(bars[k][1]), run_time=0.8)
            self.wait(1.3)

        best = min(range(len(CUTS)), key=lambda k: cut_stats(CUTS[k])[2])
        new = picture(CUTS[best])
        gb, gv = bar(best, GOLD)
        self.play(FadeOut(cur[3]), run_time=0.3)
        self.play(*[Transform(cur[j], new[j]) for j in (0, 1, 2, 4, 5)],
                  Transform(bars[best][0], gb), Transform(bars[best][1], gv),
                  rows[best][0].animate.set_color(GOLD), run_time=1.2)
        self.play(FadeIn(new[3]), run_time=0.5)
        cap(self, f"Age under {fmt(CUTS[best])}: the smallest error. The tree's first question.")
        self.wait(4.5)
        ml, mr, _ = cut_stats(CUTS[best])
        cap(self, f"Its two leaves answer with a number: {fmt(ml)} days, and {fmt(mr)} days.")
        self.wait(4.5)
