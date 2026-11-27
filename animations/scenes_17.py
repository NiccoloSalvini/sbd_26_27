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


# ------------------------------------------------------------ ForestAverage
"""Lecture 17 clip: ForestAverage. A new mother goes through a random forest for a number:
each tree answers in grams and the forest's answer is their average.

The answers are real: a new mother (age 20, 45 kg, white, smokes, one earlier premature labour,
no hypertension, uterine irritability, no doctor visits) through the 500 trees of
ranger(bwt ~ age + weight + race + smoke + ptl + ht + ui + ftv, d, num.trees = 500, mtry = 2,
seed = 17) on lecture 16b's 189 births, ranger 0.18.0, read with predict(..., predict.all = TRUE)
on 16 Nov 2026 and rounded to the gram. Their mean is predict()'s answer, 2 449 g."""
PRED = [int(v) for v in (
    "2296,2316,1818,2380,2499,2816,2966,2653,2177,2231,2410,2501,1984,2293,1441,3301,2795,2347,2154,2"
    "339,2332,2470,3057,2854,2166,2182,2769,2220,2571,2309,2292,2323,2662,3159,2372,2223,2323,3053,26"
    "95,2187,2416,2470,2360,2292,2410,2187,1658,2006,2594,2585,2414,2391,2418,2490,2313,2556,2732,218"
    "3,2347,2596,2466,2139,2393,3637,2478,2531,2256,2806,2685,2986,2600,3005,2761,1986,2396,2675,1885"
    ",1885,2373,3000,2373,2688,2594,2774,3021,1694,2692,2338,2190,2444,2835,2303,2380,1885,2908,2358,"
    "2148,2805,2377,2243,2407,2063,2167,2214,2404,2010,2223,2301,2404,2296,2521,2108,2410,2130,2523,2"
    "663,2347,3274,2193,3317,2063,2538,2874,2768,2839,2004,2274,2262,1896,2756,3637,2214,2359,2187,26"
    "01,2750,3445,2769,2598,2508,1493,2506,2870,2318,3637,2140,1965,2700,2989,2327,2404,2289,2239,301"
    "3,2769,3062,2076,2600,2110,2224,1297,2300,1984,2121,2400,2065,2927,2084,2679,2798,2269,2351,2670"
    ",1885,2470,1878,2626,2583,2707,2598,2864,2296,2629,2084,2510,2448,2353,2670,2676,2593,1101,2238,"
    "3162,2176,2541,2406,1725,2337,2430,2377,2076,2231,2986,2658,2424,2502,3463,2390,2613,2841,2125,2"
    "360,2112,2700,2235,2296,2481,2256,2487,2714,2300,3255,2005,2464,2782,2785,2625,2510,2362,3317,24"
    "80,2394,2360,3350,2516,2575,2260,2350,2284,2432,2450,3637,2296,2225,1871,2146,2702,2578,2634,280"
    "0,2750,2769,2339,2702,2296,2784,3062,2766,2968,2471,2131,3132,2392,2750,2157,2459,2296,2169,2714"
    ",2296,2750,2847,2223,2944,2303,2430,2352,2310,2449,2454,2323,3303,2769,3493,2497,2091,1101,2520,"
    "3292,2441,2022,2550,2210,2333,2280,2503,2348,2278,3005,2115,2548,2242,2828,2519,2433,3059,2538,3"
    "408,2401,3637,2384,2201,2863,2240,2091,2254,2466,2546,2696,2797,1935,2424,1593,2787,3126,2600,23"
    "89,2351,1885,2875,2202,2466,3221,2129,2678,2731,2948,2090,2241,2769,2419,2097,2242,2338,2318,248"
    "4,1845,2523,2030,2734,2769,2438,2466,2299,2103,2750,2916,2794,2036,2785,2513,2214,2568,1875,2296"
    ",2510,2081,1999,2563,2048,1687,1181,2159,2152,1966,2293,1885,2786,2855,2446,2594,2252,3493,2746,"
    "2576,2336,3190,2661,2547,2675,2596,2328,2533,2382,2561,1327,2240,2211,2926,2438,2532,2370,2211,2"
    "454,2242,2510,2184,2448,2659,2306,2489,2675,2441,2070,2189,2691,2327,1826,2159,1743,2778,3124,22"
    "96,2360,2187,2474,2596,2797,2906,2296,2565,2242,2097,2241,2341,2370,2600,2166,2159,2004,2296,274"
    "1,2353,2123,2314,2755,2906,2389,2520,2499,2353,2344,2080,2566,2308,2265,2424,2264,1970,1955,2616"
    ",2842,1101,2084,2849,2364,2734,2806,1986,2296,1769,2386,2480,3155,3407,2296,1668,2768,2342,2339,"
    "2636,2156,2406,2656,2414,2400,2643,2638,709,1986,2641,2231,2769,2836,2296,2631,1877,2416,2906,25"
    "19").split(",")]
assert len(PRED) == 500


class ForestAverage(Stage):
    WAIT_SCALE = 1.0
    PLAY_SCALE = 1.0

    def construct(self):
        card = RoundedRectangle(width=3.35, height=2.8, corner_radius=0.15, stroke_width=2.5, color=CREAM)
        card.move_to([-5.3, 1.45, 0])
        lines = VGroup(label("a new mother", 24, GOLD), label("age 20 · 45 kg", 20), label("smokes", 20),
                       label("one premature labour", 20), label("uterine irritability", 20))
        lines.arrange(DOWN, buff=0.17).move_to(card)
        arrow = Arrow([-3.5, 1.45, 0], [-2.85, 1.45, 0], color=MUTED, stroke_width=4, buff=0)
        self.play(FadeIn(card), FadeIn(lines), run_time=1.0)
        cap(self, "A new mother. How much will her baby weigh?")
        self.wait(3.0)

        # the gram axis the answers fall onto
        X0, W, G0, G1, YA = -2.7, 9.3, 500, 4000, -2.25
        gx = lambda g: X0 + (g - G0) / (G1 - G0) * W
        axis = Line([gx(G0), YA, 0], [gx(G1), YA, 0], color=MUTED, stroke_width=2)
        ticks = VGroup(*[VGroup(Line([gx(g), YA, 0], [gx(g), YA - 0.1, 0], color=MUTED, stroke_width=2),
                                label(f"{g // 1000} 000" + (" g" if g == 4000 else ""), 16, MUTED).move_to([gx(g), YA - 0.3, 0]))
                         for g in (1000, 2000, 3000, 4000)])
        unit = VGroup()
        cut = DashedLine([gx(2500), YA, 0], [gx(2500), 2.2, 0], color=RED, stroke_width=2, dash_length=0.1)
        cut_l = label("2 500", 16, RED).move_to([gx(2500), YA - 0.3, 0])

        # five trees, each with its answer
        xs = [-1.9 + 1.7 * k for k in range(5)]
        trees = [tree_icon().move_to([x, 1.65, 0]) for x in xs]
        said = [label(f"{PRED[k]:,} g".replace(",", " "), 22, GOLD).move_to([x, 0.75, 0]) for k, x in enumerate(xs)]

        def show(k, t=0.8):
            self.play(FadeIn(trees[k], shift=RIGHT * 0.2), run_time=t)
            self.play(trees[k].animate.set_color(GOLD), FadeIn(said[k]), run_time=0.6)

        self.play(GrowArrow(arrow), run_time=0.5)
        show(0)
        cap(self, f"One tree says {PRED[0]:,} grams.".replace(",", " "))
        self.wait(2.6)
        show(1)
        cap(self, f"A tree grown on another sample says {PRED[1]:,}.".replace(",", " "))
        self.wait(2.8)
        for k in (2, 3, 4):
            show(k, 0.5)
        cap(self, "Five trees, five answers, from %s to %s grams." % (f"{min(PRED[:5]):,}".replace(",", " "), f"{max(PRED[:5]):,}".replace(",", " ")))
        self.wait(3.0)

        # every answer becomes a brick on the axis, piled in 100 g bins
        BIN = 100
        bins = [(p - G0) // BIN for p in PRED]
        tallest = max(bins.count(b) for b in set(bins))
        BW = W * BIN / (G1 - G0) * 0.86
        BH = min(0.2, 3.9 / tallest)
        height = {}

        def brick(i):
            b = bins[i]
            h = height.get(b, 0)
            height[b] = h + 1
            x = gx(G0 + b * BIN + BIN / 2)
            return Rectangle(width=BW, height=BH * 0.86, stroke_width=0).set_fill(GOLD, 0.9).move_to([x, YA + BH * (h + 0.5), 0])

        bricks = [brick(i) for i in range(500)]

        def mean_of(n):
            return round(sum(PRED[:n]) / n)

        def avg_line(n):
            m = mean_of(n)
            ln = Line([gx(m), YA, 0], [gx(m), 2.3, 0], color=CREAM, stroke_width=4)
            t = label(f"average of {n} trees: {m:,} g".replace(",", " "), 24).move_to([gx(m), 2.62, 0])
            if t.get_right()[0] > 6.9:
                t.shift(LEFT * (t.get_right()[0] - 6.9))
            return VGroup(ln, t)

        self.play(FadeIn(axis), FadeIn(ticks), FadeIn(unit), run_time=0.6)
        self.play(*[FadeOut(s_) for s_ in said], *[Transform(trees[k], bricks[k]) for k in range(5)], run_time=1.2)
        av = avg_line(5)
        self.play(Create(av[0]), FadeIn(av[1]), FadeIn(cut), FadeIn(cut_l), run_time=0.9)
        cap(self, "Each brick is one tree's answer. The white line: their average.")
        self.wait(3.6)

        shown = 5
        for n, words, hold in ((25, "Twenty-five trees.", 2.4),
                               (100, "A hundred trees.", 2.4),
                               (500, "Five hundred trees: the average has stopped moving.", 4.0)):
            new = avg_line(n)
            cap(self, words)
            self.play(FadeOut(av), run_time=0.3)        # out, then in: the digits never garble
            self.play(LaggedStart(*[FadeIn(bricks[i]) for i in range(shown, n)], lag_ratio=0.9 / (n - shown)),
                      Create(new[0]), FadeIn(new[1]), run_time=1.6 if n < 500 else 2.6)
            av, shown = new, n
            self.wait(hold)

        cap(self, "One tree can say anything from %s to %s grams." % (f"{min(PRED):,}".replace(",", " "), f"{max(PRED):,}".replace(",", " ")))
        self.wait(3.6)
        cap(self, "The forest says %s g: under 2 500, the high-risk clinic." % f"{mean_of(500):,}".replace(",", " "))
        self.wait(4.4)


# ===================================================================== the lecture as a reel
# 16 Nov 2026: the deck articulated like lecture 16b, one clip per step.
from scenes_16b import AGE, STAY, patient_axes, fmt, RED


# ---------------------------------------------------------------- Bootstrap
class Bootstrap(Stage):
    """Ten of the 189 mothers of MASS::birthwt, drawn ten times with replacement, twice. The draws
    come from numpy's default_rng with the seeds below; the 63% / 37% of the last picture is
    1 - (1 - 1/189)^189 for the 189 mothers."""
    WAIT_SCALE = 1.0
    PLAY_SCALE = 1.0
    SEEDS = (21, 16)

    def construct(self):
        xs = [-4.95 + 1.1 * k for k in range(10)]
        src = VGroup(*[VGroup(Circle(radius=0.34, color=CREAM, stroke_width=3).move_to([x, 2.35, 0]),
                              label(str(k + 1), 24).move_to([x, 2.35, 0])) for k, x in enumerate(xs)])
        t_src = label("ten of the 189 mothers", 22, MUTED).move_to([-5.3, 3.2, 0], aligned_edge=LEFT)
        t_smp = label("a sample of ten, drawn with replacement", 22, MUTED).move_to([-5.3, 0.75, 0], aligned_edge=LEFT)
        slots = VGroup(*[Circle(radius=0.34, color=MUTED, stroke_width=1.5).move_to([x, -0.1, 0]) for x in xs])
        self.play(FadeIn(src), FadeIn(t_src), run_time=1.2)
        cap(self, "Ten of the 189 mothers: one training set. We want many different trees.")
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
                    cap(self, "Draw one mother at random, copy her, and put her back.")
                    self.wait(1.6)
                if first and j == 2:
                    cap(self, "Draw again: the same mother can come out twice.")
                    self.wait(1.2)
            out = [i for i in range(10) if i not in draws]
            marks = VGroup(*[src[i][0].copy().set_color(RED).set_stroke(width=5) for i in out])
            tally = label(f"{10 - len(out)} different mothers in the sample · {len(out)} left out", 24)
            tally.move_to([0, -1.25, 0])
            self.play(FadeIn(marks), FadeIn(tally), run_time=0.8)
            return VGroup(copies, marks, tally), len(out)

        one, n_out = sample(self.SEEDS[0], True)
        cap(self, f"Ten draws: some mothers twice, {n_out} never. Red: left out.")
        self.wait(4.0)
        self.play(FadeOut(one), run_time=0.7)
        cap(self, "Do it again: another sample, other mothers left out.")
        two, _ = sample(self.SEEDS[1], False)
        self.wait(3.2)

        share = 1 - (1 - 1 / 189) ** 189
        W = 7.0
        inb = Rectangle(width=W * share, height=0.36, stroke_width=0).set_fill(GOLD, 1)
        oob = Rectangle(width=W * (1 - share), height=0.36, stroke_width=0).set_fill(RED, 1)
        inb.move_to([-W / 2 + W * share / 2, -2.2, 0])
        oob.next_to(inb, RIGHT, buff=0)
        l_in = label(f"{round(100 * share)}% in the sample", 22, GOLD).next_to(inb, UP, buff=0.12).align_to(inb, LEFT)
        l_out = label(f"{round(100 * (1 - share))}% left out", 22, RED).next_to(oob, UP, buff=0.12).align_to(oob, RIGHT)
        self.play(FadeOut(two[2]), run_time=0.4)
        self.play(GrowFromEdge(inb, LEFT), GrowFromEdge(oob, LEFT), FadeIn(l_in), FadeIn(l_out), run_time=1.2)
        cap(self, "With all 189 mothers: each sample holds about 63% of them.")
        self.wait(4.0)
        cap(self, "One tree per sample. The mothers left out test it for free.")
        self.wait(4.4)


# --------------------------------------------------------------- Decorrelate
# The variable at the root of each of the 500 trees on the 189 births of MASS::birthwt (lecture 16b's
# d: weight in kg, race, smoke, ht, ui as factors), ranger(bwt ~ age + weight + race + smoke + ptl +
# ht + ui + ftv, d, num.trees = 500, mtry = 8 or 2, seed = 17), read with treeInfo(rf, k)$splitvarName[1]
# on 16 Nov 2026 (ranger 0.18.0).
ROOTS = [("mother's weight", 190, 90), ("uterine irritability", 180, 99), ("age", 44, 81), ("race", 30, 66),
         ("premature labours", 29, 72), ("smoking", 14, 47), ("hypertension", 13, 25),
         ("doctor visits", 0, 20)]   # name, mtry = 8, mtry = 2
assert sum(r[1] for r in ROOTS) == 500 and sum(r[2] for r in ROOTS) == 500


class Decorrelate(Stage):
    """The three pairs lit in the middle are an illustration of 'two variables on
    offer'; the counts are the forest's."""
    WAIT_SCALE = 1.0
    PLAY_SCALE = 1.0

    def construct(self):
        ys = [2.3 - 0.6 * k for k in range(8)]
        NX, BX, FX, UNIT = -3.35, -3.1, 2.3, 3.6 / 190
        names = VGroup()
        for (name, _, _), y in zip(ROOTS, ys):
            t = label(name, 24)
            names.add(t.move_to([NX - t.width / 2, y, 0]))
        head = label("first question of each of 500 trees", 22, MUTED).move_to([NX, 3.25, 0], aligned_edge=RIGHT)
        self.play(FadeIn(names), run_time=1.2)
        cap(self, "Eight columns per mother. Which one starts the tree?")
        self.wait(3.4)

        def bars(col, x0, color):
            g = VGroup()
            for r, y in zip(ROOTS, ys):
                w = max(r[col] * UNIT, 0.03)
                b = Rectangle(width=w, height=0.36, stroke_width=0).set_fill(color, 1).move_to([x0 + w / 2, y, 0])
                g.add(VGroup(b, label(str(r[col]), 22, color).next_to(b, RIGHT, buff=0.12)))
            return g

        h1 = label("all eight on offer", 24, SKY).move_to([BX, 3.05, 0], aligned_edge=LEFT)
        b1 = bars(1, BX, SKY)
        self.play(FadeIn(h1), run_time=0.6)
        self.play(LaggedStart(*[AnimationGroup(GrowFromEdge(g[0], LEFT), FadeIn(g[1])) for g in b1], lag_ratio=0.12),
                  run_time=2.2)
        cap(self, "On 500 samples, 370 trees start with weight or irritability.")
        self.wait(4.2)
        cap(self, "Trees alike make the same mistakes: averaging cannot fix that.")
        self.wait(4.0)

        cap(self, "The trick: offer each question only two columns, at random.")
        for a, b, pick in ((2, 6, 2), (0, 4, 0), (5, 7, 5), (1, 3, 1)):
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
        cap(self, "Now no column starts more than 99 trees: each gets a turn.")
        self.wait(4.4)
        cap(self, "Different trees, different mistakes: the average cancels them.")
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
