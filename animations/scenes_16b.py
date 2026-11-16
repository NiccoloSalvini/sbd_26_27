"""Lecture 16b clips: WhichQuestion, BestCut.

The reel look Niccolò asked for on 16 Nov 2026 after 3Blue1Brown's transformer
video: one object on screen from start to end, moved rather than replaced; a
bar next to every number; almost no text, the lecturer speaks.

WhichQuestion: ten invented patients, five diabetic, and two candidate
questions. The same ten dots fall into two groups under each question; the
share of diabetic patients in each group is a bar, and the Gini impurity
(lecture 16's measure, 2p(1-p) for two classes) is one meter on the right that
falls to 0.32 for glucose and 0.48 for age, from 0.50.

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


def gini(n, size=5):
    p = n / size
    return 2 * p * (1 - p)


class WhichQuestion(Stage):
    WAIT_SCALE = 1.0
    PLAY_SCALE = 1.0

    def construct(self):
        dots = VGroup(*[Circle(radius=0.2, color=GOLD if d else SKY, stroke_width=4)
                        .set_fill(GOLD if d else NAVY, 1) for d in DIAB])
        dots.arrange(RIGHT, buff=0.26).move_to([-0.6, 2.55, 0])
        home = [d.get_center().copy() for d in dots]
        legend = VGroup(label("gold: diabetic", 22, GOLD), label("blue: not diabetic", 22, SKY))
        legend.arrange(RIGHT, buff=0.8).move_to([-0.6, 3.45, 0])

        # The impurity meter: one bar on the right, from start to end. Full height = 0.5,
        # the most a two-colour group can have (half and half).
        MX, MB, MH = 6.1, -1.9, 3.6
        mframe = Rectangle(width=0.55, height=MH, stroke_width=2, color=MUTED)
        mframe.move_to([MX, MB + MH / 2, 0])
        mtitle = label("impurity", 22, MUTED).next_to(mframe, UP, buff=0.18)

        def mfill(g):
            r = Rectangle(width=0.55, height=max(MH * g / 0.5, 0.001), stroke_width=0).set_fill(GOLD, 1)
            return r.move_to([MX, MB + r.height / 2, 0])

        def mval(g):
            return label(f"{g:.2f}", 26).next_to(mframe, DOWN, buff=0.18)

        meter = mfill(0.5)
        value = mval(0.5)
        start_mark = DashedLine([MX - 0.45, MB + MH, 0], [MX + 0.45, MB + MH, 0], color=CREAM, stroke_width=2)

        self.play(LaggedStart(*[FadeIn(d, shift=DOWN * 0.2) for d in dots], lag_ratio=0.08), run_time=1.6)
        self.play(FadeIn(legend), run_time=0.6)
        cap(self, "Ten patients. Five are diabetic.")
        self.wait(2.5)
        self.play(FadeIn(mframe), FadeIn(mtitle), run_time=0.6)
        cap(self, "Impurity (Gini): the chance two random patients differ in colour.")
        self.play(GrowFromEdge(meter, DOWN), FadeIn(value), run_time=1.0)
        self.add(start_mark)
        self.wait(3.0)
        cap(self, "Half gold, half blue: 0.50, as mixed as it gets.")
        self.wait(3.0)
        cap(self, "A tree asks one yes/no question at a time. Which one first?")
        self.wait(3.0)

        def move_meter(g):
            nonlocal value
            new_val = mval(g)
            self.play(FadeOut(value), run_time=0.3)
            self.play(Transform(meter, mfill(g)), FadeIn(new_val), run_time=1.0)
            value = new_val

        def split(question, gold_box=False):
            yes, no = QUESTIONS[question]
            box = RoundedRectangle(width=4.6, height=0.8, corner_radius=0.12, stroke_width=3,
                                   color=GOLD if gold_box else CREAM).move_to([-0.6, 1.35, 0])
            qtext = label(question, 28).move_to(box)
            sides, moves, extras, ginis, gs = [], [], VGroup(), VGroup(), []
            for idx, x, word in ((yes, -3.5, "yes"), (no, 2.3, "no")):
                tray = RoundedRectangle(width=3.6, height=0.9, corner_radius=0.12, stroke_width=0)
                tray.set_fill(CREAM, 0.08).move_to([x, -0.35, 0])
                branch = Line(box.get_bottom(), tray.get_top(), color=MUTED, stroke_width=3)
                wlab = label(word, 22, MUTED).move_to(branch.get_center() + np.array([np.sign(x + 0.6) * 0.55, 0.12, 0]))
                order = sorted(idx, key=lambda i: -DIAB[i])           # gold first inside a tray
                for k, i in enumerate(order):
                    moves.append(dots[i].animate.move_to([x + (k - 2) * 0.62, -0.35, 0]))
                n = sum(DIAB[i] for i in idx)
                frame = Rectangle(width=3.0, height=0.22, stroke_width=1.5, color=MUTED).move_to([x, -1.75, 0])
                fill = Rectangle(width=3.0 * n / 5, height=0.22, stroke_width=0).set_fill(GOLD, 1)
                fill.align_to(frame, LEFT).align_to(frame, DOWN)
                count = label(f"{n} of 5 diabetic", 24).move_to([x, -1.25, 0])
                p = n / 5
                g = gini(n)
                gs.append(g)
                ginis.add(label(f"2 × {p:.1f} × {1 - p:.1f} = {g:.2f}", 22, MUTED).move_to([x, -2.3, 0]))
                sides.append(VGroup(tray, branch, wlab))
                extras.add(count, frame, fill)
            self.play(FadeIn(box), FadeIn(qtext), run_time=0.8)
            self.play(*[FadeIn(s) for s in sides], run_time=0.6)
            self.play(*moves, run_time=1.8)
            self.play(FadeIn(extras), run_time=0.8)
            self.play(FadeIn(ginis), run_time=0.6)
            weighted = sum(gs) / 2                                  # both groups hold five
            return VGroup(box, qtext, *sides, extras, ginis), weighted

        def reset(stuff):
            nonlocal value
            new_val = mval(0.5)
            self.play(FadeOut(stuff), FadeOut(value), *[d.animate.move_to(h) for d, h in zip(dots, home)],
                      Transform(meter, mfill(0.5)), run_time=1.4)
            self.play(FadeIn(new_val), run_time=0.3)
            value = new_val

        first, g1 = split("Glucose above 125?")
        cap(self, "Glucose: each group is almost one colour.")
        self.wait(2.0)
        move_meter(g1)
        cap(self, f"Impurity falls from 0.50 to {g1:.2f}.")
        self.wait(3.5)
        reset(first)

        second, g2 = split("Older than 50?")
        cap(self, "Age: both groups are still mixed.")
        self.wait(2.0)
        move_meter(g2)
        cap(self, f"Impurity barely moves: 0.50 to {g2:.2f}.")
        self.wait(3.5)
        reset(second)

        _, g3 = split("Glucose above 125?", gold_box=True)
        move_meter(g3)
        cap(self, "The tree asks the question that lowers impurity most: glucose.")
        self.wait(3.5)
        cap(self, "Then it asks again, inside each group.")
        self.wait(3.0)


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


# ===================================================================== the lecture as a reel
# Added the same day: Niccolò wants the whole lecture articulated like the video,
# not two clips next to the slides. Triage, Staircase, BirthTree, CrossVal and
# StepsVsLine carry one step of the argument each.
RED, GREEN = "#e2725b", "#7fc48b"


def swap(scene, old, new, t=0.5):
    """A number that changes leaves before the new one arrives."""
    scene.play(FadeOut(old), run_time=t * 0.4)
    scene.play(FadeIn(new), run_time=t * 0.6)
    return new


# ------------------------------------------------------------------- Triage
TRIAGE = [(1, 0), (0, 1), (0, 0), (0, 0), (1, 1), (0, 1), (0, 0), (0, 1), (0, 0)]   # (chest pain, over 65), invented


class Triage(Stage):
    WAIT_SCALE = 1.0
    PLAY_SCALE = 1.0

    def construct(self):
        def qbox(text, pos):
            b = RoundedRectangle(width=3.6, height=0.8, corner_radius=0.12, stroke_width=3, color=CREAM).move_to(pos)
            return VGroup(b, label(text, 26).move_to(b))

        def leaf(text, sub, color, pos):
            b = RoundedRectangle(width=2.9, height=0.95, corner_radius=0.12, stroke_width=0).set_fill(color, 1).move_to(pos)
            t = VGroup(label(text, 24, NAVY), label(sub, 18, NAVY)).arrange(DOWN, buff=0.08).move_to(b)
            return VGroup(b, t)

        q1, q2 = qbox("Chest pain?", [0, 2.5, 0]), qbox("Older than 65?", [2.7, 0.75, 0])
        red = leaf("RED", "seen now", RED, [-3.4, 0.75, 0])
        yel = leaf("YELLOW", "within the hour", GOLD, [0.5, -1.05, 0])
        gre = leaf("GREEN", "waits", GREEN, [4.9, -1.05, 0])
        edges = VGroup(Line(q1[0].get_bottom(), red[0].get_top(), color=MUTED, stroke_width=3),
                       Line(q1[0].get_bottom(), q2[0].get_top(), color=MUTED, stroke_width=3),
                       Line(q2[0].get_bottom(), yel[0].get_top(), color=MUTED, stroke_width=3),
                       Line(q2[0].get_bottom(), gre[0].get_top(), color=MUTED, stroke_width=3))
        words = VGroup(label("yes", 20, MUTED).move_to([-2.2, 1.85, 0]), label("no", 20, MUTED).move_to([1.85, 1.85, 0]),
                       label("yes", 20, MUTED).move_to([1.1, 0.02, 0]), label("no", 20, MUTED).move_to([4.3, 0.02, 0]))
        self.play(FadeIn(q1), run_time=0.8)
        cap(self, "A patient arrives at the emergency room.")
        self.play(FadeIn(edges), FadeIn(words), FadeIn(q2), FadeIn(red), FadeIn(yel), FadeIn(gre), run_time=1.2)

        landed = {"red": 0, "yel": 0, "gre": 0}

        def send(pain, old, slow):
            d = Dot([0, 3.6, 0], radius=0.13, color=CREAM)
            t1, t2 = (1.0, 0.9) if slow else (0.45, 0.45)
            self.play(FadeIn(d), run_time=0.3)
            self.play(d.animate.move_to(q1[0].get_top() + UP * 0.2), run_time=t1 * 0.6)
            if pain:
                key, box, color = "red", red, RED
            else:
                self.play(d.animate.move_to(q2[0].get_top() + UP * 0.2), run_time=t2)
                key, box, color = ("yel", yel, GOLD) if old else ("gre", gre, GREEN)
            k = landed[key]
            landed[key] += 1
            spot = box[0].get_bottom() + DOWN * 0.35 + RIGHT * (k - 1.5) * 0.4
            self.play(d.animate.move_to(spot).set_color(color), run_time=t2)

        send(*TRIAGE[0], slow=True)
        cap(self, "Chest pain? Yes: red, seen now.")
        self.wait(2.6)
        send(*TRIAGE[1], slow=True)
        cap(self, "No chest pain. Older than 65? Yes: yellow.")
        self.wait(2.8)
        send(*TRIAGE[2], slow=True)
        cap(self, "No pain, under 65: green, this one waits.")
        self.wait(2.8)
        cap(self, "Every patient gets the same questions, one at a time.")
        for p in TRIAGE[3:]:
            send(*p, slow=False)
        self.wait(2.2)
        cap(self, "That is a tree: yes/no questions, then a decision.")
        self.wait(3.4)
        cap(self, "Here a doctor wrote the questions. Today the data write them.")
        self.wait(4.2)


# ---------------------------------------------------------------- Staircase
def patient_axes():
    ax = Axes(x_range=[44, 94, 10], y_range=[0, 13, 5], x_length=6.2, y_length=4.2,
              axis_config={"color": MUTED, "include_tip": False, "stroke_width": 1.5})
    ax.move_to([-3.6, 0.55, 0])
    extra = VGroup(*[label(str(v), 18, MUTED).next_to(ax.c2p(v, 0), DOWN, buff=0.15) for v in (50, 60, 70, 80, 90)],
                   *[label(str(v), 18, MUTED).next_to(ax.c2p(44, v), LEFT, buff=0.15) for v in (5, 10)],
                   label("age", 20, MUTED).next_to(ax, DOWN, buff=0.45),
                   label("days in hospital", 20, MUTED).next_to(ax, UP, buff=0.15).align_to(ax, LEFT))
    return ax, extra


def grow(n_splits):
    """Best-first: at each step the one cut, in any leaf, that lowers the RSS most.
    A leaf is the list of patient indices it holds (ages are sorted)."""
    def rss(ix):
        m = sum(STAY[i] for i in ix) / len(ix)
        return sum((STAY[i] - m) ** 2 for i in ix)
    leaves = [list(range(len(AGE)))]
    for _ in range(n_splits):
        best = None
        for li, ix in enumerate(leaves):
            for j in range(1, len(ix)):
                gain = rss(ix) - rss(ix[:j]) - rss(ix[j:])
                if best is None or gain > best[0] + 1e-12:
                    best = (gain, li, j)
        _, li, j = best
        leaves[li:li + 1] = [leaves[li][:j], leaves[li][j:]]
    return leaves, sum(rss(ix) for ix in leaves)


def predict_days(leaves, age):
    for ix in leaves:
        lo = 44 if ix[0] == 0 else (AGE[ix[0] - 1] + AGE[ix[0]]) / 2
        hi = 94 if ix[-1] == len(AGE) - 1 else (AGE[ix[-1]] + AGE[ix[-1] + 1]) / 2
        if lo <= age < hi:
            return sum(STAY[i] for i in ix) / len(ix)


class Staircase(Stage):
    WAIT_SCALE = 1.0
    PLAY_SCALE = 1.0

    def construct(self):
        ax, extra = patient_axes()
        dots = VGroup(*[Dot(ax.c2p(a, s), radius=0.1, color=CREAM) for a, s in zip(AGE, STAY)])
        self.play(Create(ax), FadeIn(extra), FadeIn(dots), run_time=1.4)

        def stair(leaves):
            g = VGroup()
            for ix in leaves:
                lo = 44 if ix[0] == 0 else (AGE[ix[0] - 1] + AGE[ix[0]]) / 2
                hi = 94 if ix[-1] == len(AGE) - 1 else (AGE[ix[-1]] + AGE[ix[-1] + 1]) / 2
                m = sum(STAY[i] for i in ix) / len(ix)
                g.add(Line(ax.c2p(lo, m), ax.c2p(hi, m), color=SKY, stroke_width=5))
                if lo > 44:
                    g.add(DashedLine(ax.c2p(lo, 0), ax.c2p(lo, 13), color=GOLD, stroke_width=2, dash_length=0.08))
            return g

        X0, UNIT = 2.3, 3.6 / 72
        t_q = label("questions asked", 22, MUTED).move_to([X0, 2.6, 0], aligned_edge=LEFT)
        t_e = label("error on these eight patients", 22, MUTED).move_to([X0, 1.0, 0], aligned_edge=LEFT)

        def qnum(k):
            return label(str(k), 44, GOLD).move_to([X0, 1.95, 0], aligned_edge=LEFT)

        def ebar(r):
            b = Rectangle(width=max(r * UNIT, 0.02), height=0.34, stroke_width=0).set_fill(CREAM, 1)
            return b.move_to([X0 + max(r * UNIT, 0.02) / 2, 0.4, 0])

        def enum(r):
            return label(fmt(r), 24).move_to([X0, -0.15, 0], aligned_edge=LEFT)

        leaves, r = grow(0)
        cur, bar, qn, en = stair(leaves), ebar(r), qnum(0), enum(r)
        self.play(Create(cur), FadeIn(t_q), FadeIn(qn), FadeIn(t_e), GrowFromEdge(bar, LEFT), FadeIn(en), run_time=1.2)
        cap(self, "No question yet: everyone gets the average, 6.4 days.")
        self.wait(3.4)

        def step(k, hold):
            nonlocal cur, bar, qn, en
            leaves, r = grow(k)
            new = stair(leaves)
            self.play(FadeOut(cur), FadeIn(new), Transform(bar, ebar(r)), FadeOut(qn), FadeOut(en), run_time=0.7)
            cur, qn, en = new, qnum(k), enum(r)
            self.play(FadeIn(qn), FadeIn(en), run_time=0.4)
            self.wait(hold)

        cap(self, "One question: the line becomes two steps.")
        step(1, 2.8)
        cap(self, "Another question, another step. The error shrinks.")
        step(2, 1.6)
        step(3, 2.0)
        cap(self, "Keep asking...")
        for k in (4, 5, 6, 7):
            step(k, 0.9)
        cap(self, "Seven questions, error zero: the tree memorised all eight.")
        self.wait(3.6)

        new_age, new_stay = 88, 8                         # an invented ninth patient
        np_dot = Dot(ax.c2p(new_age, new_stay), radius=0.13, color=GOLD)
        big, _ = grow(7)
        small, r_small = grow(1)
        cap(self, "A new patient: 88 years old, 8 days in hospital.")
        self.play(FadeIn(np_dot, scale=2), run_time=0.8)
        self.wait(2.4)
        pb = predict_days(big, new_age)
        miss = Line(ax.c2p(new_age, new_stay), ax.c2p(new_age, pb), color=RED, stroke_width=6)
        self.play(Create(miss), run_time=0.6)
        cap(self, f"The big tree says {fmt(pb)} days: wrong by {fmt(abs(pb - new_stay))}.")
        self.wait(3.4)
        ps = predict_days(small, new_age)
        back = stair(small)
        miss2 = Line(ax.c2p(new_age, new_stay), ax.c2p(new_age, ps), color=RED, stroke_width=6)
        self.play(FadeOut(cur), FadeIn(back), Transform(miss, miss2), Transform(bar, ebar(r_small)),
                  FadeOut(qn), FadeOut(en), run_time=1.0)
        qn, en = qnum(1), enum(r_small)
        self.play(FadeIn(qn), FadeIn(en), run_time=0.3)
        cap(self, f"Two leaves say {fmt(ps)} days: wrong by {fmt(abs(ps - new_stay))}.")
        self.wait(3.4)
        cap(self, "That is pruning: a smaller tree, better on new patients.")
        self.wait(4.2)


# ---------------------------------------------------------------- BirthTree
# MASS::birthwt, the deck's three-leaf tree (set.seed(16), 1-SE), counted in R on 13 Nov 2026:
# leaf -> (mothers, mean birth weight in g, babies under 2 500 g)
BIRTH = {"A": (42, 2549, 21), "B": (17, 2405, 10), "C": (130, 3143, 28)}


def grid(n, cols, centre, gap=0.19):
    rows = -(-n // cols)
    pts = []
    for i in range(n):
        r, c = divmod(i, cols)
        pts.append(np.array([centre[0] + (c - (cols - 1) / 2) * gap, centre[1] + ((rows - 1) / 2 - r) * gap, 0]))
    return pts


class BirthTree(Stage):
    WAIT_SCALE = 1.0
    PLAY_SCALE = 1.0

    def construct(self):
        rng = np.random.default_rng(16)
        babies = [(leaf, k < low) for leaf, (n, _, low) in BIRTH.items() for k in range(n)]
        order = rng.permutation(len(babies))
        babies = [babies[i] for i in order]
        start = grid(189, 27, [-1.6, 3.15, 0])
        dots = VGroup(*[Dot(p, radius=0.07, color=GOLD if low else SKY) for p, (_, low) in zip(start, babies)])
        self.play(FadeIn(dots), run_time=1.2)
        cap(self, "189 births. Gold: the baby weighed under 2 500 g.")
        root = VGroup(label("189 mothers", 22), label("average baby: 2 945 g", 22),
                      label("31% under 2 500 g", 22, GOLD)).arrange(DOWN, buff=0.14, aligned_edge=LEFT)
        root.move_to([2.6, 3.15, 0], aligned_edge=LEFT)
        self.play(FadeIn(root), run_time=0.8)
        self.wait(3.6)

        def qbox(text, pos, w):
            b = RoundedRectangle(width=w, height=0.62, corner_radius=0.1, stroke_width=3, color=CREAM).move_to(pos)
            return VGroup(b, label(text, 22).move_to(b))

        def tag(leaf, x, y):
            n, mean, low = BIRTH[leaf]
            line = label(f"{n} mothers · {mean:,} g".replace(",", " "), 20).move_to([x, y, 0])
            frame = Rectangle(width=2.4, height=0.2, stroke_width=1.5, color=MUTED).move_to([x, y - 0.36, 0])
            fill = Rectangle(width=2.4 * low / n, height=0.2, stroke_width=0).set_fill(GOLD, 1)
            fill.align_to(frame, LEFT).align_to(frame, DOWN)
            share = label(f"{round(100 * low / n)}% under 2 500 g", 18, GOLD).move_to([x, y - 0.7, 0])
            return VGroup(line, frame, fill, share)

        def place(members, pts):
            members = sorted(members, key=lambda i: not babies[i][1])        # gold first
            return [dots[i].animate.move_to(p) for i, p in zip(members, pts)]

        A = [i for i, (l, _) in enumerate(babies) if l == "A"]
        B = [i for i, (l, _) in enumerate(babies) if l == "B"]
        C = [i for i, (l, _) in enumerate(babies) if l == "C"]

        q1 = qbox("Mother under 49.65 kg?", [0, 2.15, 0], 4.4)
        self.play(FadeIn(q1), run_time=0.8)
        cap(self, "First question: does the mother weigh under 49.65 kg?")
        self.play(*place(A, grid(42, 7, [-4.4, 0.95, 0])), *place(B + C, grid(147, 21, [2.4, 0.95, 0])), run_time=2.2)
        yn = VGroup(label("yes", 20, MUTED).move_to([-3.3, 2.3, 0]), label("no", 20, MUTED).move_to([2.9, 1.95, 0]),
                    Line(q1[0].get_left(), [-4.4, 1.65, 0], color=MUTED, stroke_width=2.5),
                    Line(q1[0].get_right(), [2.4, 1.65, 0], color=MUTED, stroke_width=2.5))
        tA = tag("A", -4.4, 0.05)
        self.play(FadeIn(yn), FadeIn(tA), run_time=0.8)
        self.wait(1.2)
        cap(self, "42 light mothers: half of their babies are underweight.")
        self.wait(3.8)

        q2 = qbox("Uterine irritability?", [2.4, -0.12, 0], 3.9)
        self.play(FadeIn(q2), run_time=0.8)
        cap(self, "Second question, only for the other 147: uterine irritability?")
        self.play(*place(B, grid(17, 6, [0.3, -1.05, 0])), *place(C, grid(130, 26, [4.3, -1.05, 0])), run_time=2.2)
        yn2 = VGroup(label("yes", 20, MUTED).move_to([0.05, -0.2, 0]), label("no", 20, MUTED).move_to([4.75, -0.2, 0]),
                     Line(q2[0].get_left(), [0.3, -0.55, 0], color=MUTED, stroke_width=2.5),
                     Line(q2[0].get_right(), [4.6, -0.45, 0], color=MUTED, stroke_width=2.5))
        tB, tC = tag("B", 0.3, -1.8), tag("C", 4.3, -1.85)
        self.play(FadeIn(yn2), FadeIn(tB), FadeIn(tC), run_time=0.8)
        self.wait(3.2)
        cap(self, "Three leaves: each is a group of mothers and an average weight.")
        self.wait(4.0)
        cap(self, "Each leaf says how many mothers, and how heavy their babies.")
        for t in (tA, tB, tC):                      # the drill reads them; the clip only points
            self.play(Indicate(t, color=GOLD, scale_factor=1.06), run_time=1.1)
        self.wait(2.6)
        cap(self, "Two questions a midwife can ask at the desk.")
        self.wait(4.0)


# ----------------------------------------------------------------- CrossVal
# birthwt, folds from set.seed(1); sample(rep(1:10, length.out = 189)), the three-leaf tree
# grown and pruned again inside each fold (set.seed(16)): RMSE on the fold left out, in grams.
FOLD_N = [19, 19, 19, 19, 19, 19, 19, 19, 19, 18]
FOLD_RMSE = [668.2, 779.9, 538.7, 485.4, 622.7, 771.5, 879.8, 895.0, 707.6, 664.2]
POOLED = 713                                     # sqrt of the mean squared error over all 189


class CrossVal(Stage):
    WAIT_SCALE = 1.0
    PLAY_SCALE = 1.0

    def construct(self):
        xs = [-5.4 + 1.2 * k for k in range(10)]
        blocks = VGroup(*[Rectangle(width=1.0, height=0.62, stroke_width=2.5, color=SKY).set_fill(SKY, 0.25).move_to([x, 2.6, 0])
                          for x in xs])
        counts = VGroup(*[label(str(n), 18, MUTED).move_to([x, 3.2, 0]) for x, n in zip(xs, FOLD_N)])
        self.play(LaggedStart(*[FadeIn(b) for b in blocks], lag_ratio=0.08), FadeIn(counts), run_time=1.6)
        cap(self, "189 births, cut at random into ten groups.")
        self.wait(3.0)

        BASE, UNIT = -2.35, 3.3 / 900
        axis = Line([-6.1, BASE, 0], [6.1, BASE, 0], color=MUTED, stroke_width=1.5)
        ylab = label("how far the tree misses, in grams", 20, MUTED).move_to([-6.1, 1.55, 0], aligned_edge=LEFT)
        role = VGroup(label("test", 20, GOLD), label("train", 20, SKY))

        def run(k, slow):
            b = blocks[k]
            self.play(b.animate.set_color(GOLD).set_fill(GOLD, 0.9), run_time=0.5 if slow else 0.3)
            h = FOLD_RMSE[k] * UNIT
            bar = Rectangle(width=0.7, height=h, stroke_width=0).set_fill(CREAM, 1).move_to([xs[k], BASE + h / 2, 0])
            val = label(f"{FOLD_RMSE[k]:.0f}", 20, NAVY).move_to(bar.get_bottom() + UP * 0.28)
            self.play(GrowFromEdge(bar, DOWN), FadeIn(val), run_time=0.9 if slow else 0.5)
            return bar, val

        def release(k):
            self.play(blocks[k].animate.set_color(SKY).set_fill(SKY, 0.25), run_time=0.25)

        self.play(blocks[0].animate.set_color(GOLD).set_fill(GOLD, 0.9), run_time=0.6)
        cap(self, "Hide one group. Grow the tree on the other nine.")
        self.wait(3.2)
        self.play(FadeIn(axis), FadeIn(ylab), run_time=0.6)
        run(0, True)
        cap(self, "Then test it on the hidden group: it misses by 668 g.")
        self.wait(3.4)
        release(0)
        cap(self, "Now hide the next group, and do it again. Ten times.")
        for k in range(1, 10):
            run(k, False)
            self.wait(0.5)
            release(k)
        self.wait(1.0)
        cap(self, "Some groups are easy, some hard: one test alone would mislead.")
        self.wait(3.8)
        y = BASE + POOLED * UNIT
        line = DashedLine([-6.0, y, 0], [5.6, y, 0], color=GOLD, stroke_width=3)
        tag = label(f"all ten together: {POOLED} g", 22, GOLD).move_to([6.1, 1.55, 0], aligned_edge=RIGHT)
        self.play(Create(line), FadeIn(tag), run_time=1.0)
        cap(self, f"On babies it has never seen, the tree misses by about {POOLED} g.")
        self.wait(4.6)


# -------------------------------------------------------------- StepsVsLine
# datasets::airquality, the 116 days with ozone measured; temp = round((Temp - 32) / 1.8, 1).
TEMP = [19.4, 22.2, 23.3, 16.7, 18.9, 18.3, 15, 16.1, 23.3, 20.6, 18.9, 20, 14.4, 17.8, 18.9, 13.9, 20, 16.7, 15, 22.8, 16.1,
        16.1, 19.4, 27.2, 26.1, 24.4, 27.8, 32.2, 30.6, 27.8, 25, 22.2, 18.3, 22.8, 24.4, 28.9, 29.4, 27.2, 28.3, 28.3, 31.1,
        33.3, 33.3, 31.7, 22.8, 27.2, 26.7, 27.2, 27.8, 28.9, 30.6, 29.4, 23.3, 30, 29.4, 27.8, 30, 31.1, 30, 28.3, 27.2, 27.2,
        27.2, 27.8, 30, 29.4, 30.6, 31.7, 32.2, 32.2, 30, 27.8, 26.7, 25, 26.1, 24.4, 25.6, 25.6, 25, 22.2, 26.1, 27.2, 30, 36.1,
        34.4, 35.6, 34.4, 32.8, 33.3, 33.9, 33.9, 30.6, 28.9, 26.7, 25.6, 23.9, 22.8, 27.2, 24.4, 25, 21.7, 21.7, 25.6, 19.4,
        24.4, 20, 27.8, 17.8, 21.7, 27.2, 20.6, 17.2, 21.1, 23.9, 24.4, 20]
OZONE = [41, 36, 12, 18, 28, 23, 19, 8, 7, 16, 11, 14, 18, 14, 34, 6, 30, 11, 1, 11, 4, 32, 23, 45, 115, 37, 29, 71, 39, 23, 21,
         37, 20, 12, 13, 135, 49, 32, 64, 40, 77, 97, 97, 85, 10, 27, 7, 48, 35, 61, 79, 63, 16, 80, 108, 20, 52, 82, 50, 64, 59,
         39, 9, 16, 78, 35, 66, 122, 89, 110, 44, 28, 65, 22, 59, 23, 31, 44, 21, 9, 45, 168, 73, 76, 118, 84, 85, 96, 78, 73, 91,
         47, 32, 20, 23, 21, 24, 44, 21, 28, 9, 13, 46, 18, 13, 24, 16, 13, 23, 36, 7, 14, 30, 14, 18, 20]
OZ_CUTS = [25.3, 28.05, 30.85]                    # rpart(Ozone ~ temp), three splits (cp = 0.03)
assert len(TEMP) == len(OZONE) == 116


class StepsVsLine(Stage):
    WAIT_SCALE = 1.0
    PLAY_SCALE = 1.0

    def construct(self):
        ax = Axes(x_range=[10, 45, 5], y_range=[-25, 175, 50], x_length=10.5, y_length=5.0,
                  axis_config={"color": MUTED, "include_tip": False, "stroke_width": 1.5},
                  y_axis_config={"numbers_to_include": []})
        ax.move_to([0.2, 0.55, 0])
        extra = VGroup(*[label(str(v), 18, MUTED).next_to(ax.c2p(v, -25), DOWN, buff=0.15) for v in (15, 20, 25, 30, 35, 40)],
                       *[label(str(v), 18, MUTED).next_to(ax.c2p(10, v), LEFT, buff=0.15) for v in (0, 50, 100, 150)],
                       label("maximum temperature (°C)", 20, MUTED).next_to(ax, DOWN, buff=0.45),
                       label("ozone (ppb)", 20, MUTED).next_to(ax, UP, buff=0.1).align_to(ax, LEFT))
        zero = Line(ax.c2p(10, 0), ax.c2p(45, 0), color=MUTED, stroke_width=1)
        dots = VGroup(*[Dot(ax.c2p(t, o), radius=0.05, color=CREAM, fill_opacity=0.7) for t, o in zip(TEMP, OZONE)])
        self.play(Create(ax), FadeIn(extra), FadeIn(zero), run_time=1.2)
        self.play(FadeIn(dots), run_time=1.0)
        cap(self, "New York, summer 1973: 116 days, temperature and ozone.")
        self.wait(3.4)

        lo, hi = min(TEMP), max(TEMP)
        edges = [lo] + OZ_CUTS + [hi]
        means = [float(np.mean([o for t, o in zip(TEMP, OZONE) if a <= t < b or (b == hi and t == hi)]))
                 for a, b in zip(edges[:-1], edges[1:])]
        pts = []
        for (a, b), m in zip(zip(edges[:-1], edges[1:]), means):
            pts += [ax.c2p(a, m), ax.c2p(b, m)]
        stairs = VMobject(color=SKY, stroke_width=5).set_points_as_corners(pts)
        slope, icpt = np.polyfit(TEMP, OZONE, 1)
        f = lambda t: icpt + slope * t
        line = Line(ax.c2p(lo, f(lo)), ax.c2p(hi, f(hi)), color=GOLD, stroke_width=5)

        self.play(Create(stairs), run_time=1.6)
        cap(self, f"The tree: four steps. Flat near {means[0]:.0f} ppb, then it jumps.")
        self.wait(3.8)
        self.play(Create(line), run_time=1.2)
        cap(self, f"The line: {slope:.1f} ppb more for every degree, everywhere.")
        self.wait(3.8)

        HOT = 43
        shade = Rectangle(width=ax.c2p(45, 0)[0] - ax.c2p(hi, 0)[0], height=5.0, stroke_width=0).set_fill(CREAM, 0.08)
        shade.move_to([(ax.c2p(45, 0)[0] + ax.c2p(hi, 0)[0]) / 2, ax.get_center()[1], 0])
        note = label("no day this hot in the data", 18, MUTED).move_to([shade.get_center()[0], ax.c2p(0, 165)[1], 0])
        self.play(FadeIn(shade), FadeIn(note), run_time=0.8)
        cap(self, f"Tomorrow: {HOT} °C, hotter than any day they have seen.")
        self.wait(3.0)
        s_ext = DashedLine(ax.c2p(hi, means[-1]), ax.c2p(HOT, means[-1]), color=SKY, stroke_width=5)
        l_ext = DashedLine(ax.c2p(hi, f(hi)), ax.c2p(HOT, f(HOT)), color=GOLD, stroke_width=5)
        s_tag = label(f"tree: {means[-1]:.0f}", 22, SKY).next_to(ax.c2p(HOT, means[-1]), DOWN, buff=0.15)
        l_tag = label(f"line: {f(HOT):.0f}", 22, GOLD).next_to(ax.c2p(HOT, f(HOT)), UP, buff=0.15)
        self.play(Create(s_ext), Create(l_ext), run_time=1.4)
        self.play(FadeIn(s_tag), FadeIn(l_tag), run_time=0.6)
        cap(self, f"The tree repeats its last step, {means[-1]:.0f}. The line keeps climbing, {f(HOT):.0f}.")
        self.wait(4.2)
        cap(self, "Neither knows: no step and no slope was learnt out there.")
        self.wait(3.8)

        t0 = -icpt / slope
        cold = Line(ax.c2p(lo, f(lo)), ax.c2p(12, f(12)), color=RED, stroke_width=5)
        c_tag = label(f"below {t0:.1f} °C: negative ozone", 20, RED).move_to(ax.c2p(17.2, -13), aligned_edge=LEFT)
        self.play(Create(cold), FadeIn(c_tag), run_time=1.2)
        cap(self, "And on a cool day the line predicts less than nothing.")
        self.wait(4.0)
        cap(self, "Steps catch thresholds. Neither model sees beyond its data.")
        self.wait(4.2)
