"""Lecture 17 clip: Pruning, Monday's birth-weight tree cut back.

MASS::birthwt, the 16b set-up (weight in kg, factors), set.seed(16):
  rpart(bwt ~ age + weight + race + smoke + ptl + ht + ui + ftv, method = "anova").
Grown to the end (cp = 0, minsplit = 2, minbucket = 1): 182 leaves, depth 18,
13.8 g RMSE on its own births; the deck's "about 880 g" on unseen births is
rpart's own cross-validation (16b, "Grow it to the end").
The default tree (cp = 0.01) has 10 leaves; its cptable, as RMSE in grams
(sqrt(rel error or xerror * 99 969 656 / 189)):
  leaves      1    2    3    5    6    7    8   10
  own births 727  696  664  628  616  611  605  595
  new births 732  741  677  676  659  677  683  695
Minimum 659 at 6 leaves; plus one xstd = 691; the smallest tree under it has
3 leaves (2 549 g, 2 405 g, 3 143 g), the deck's pruned tree.
The pruning order is prune(fit, cp) at each CP of the table, run.
"""
from scenes import *

SLOT = np.array([0, -3.3, 0])


def cap(scene, s, size=26):
    return scene.caption(label(s, size).move_to(SLOT))


def swap(scene, old, new, t=0.5):
    scene.play(FadeOut(old), run_time=t * 0.4)
    scene.play(FadeIn(new), run_time=t * 0.6)
    return new


BIG = [1,2,4,8,16,32,64,128,256,512,513,257,129,258,259,65,130,131,33,66,67,134,268,536,537,269,135,270,540,541,1082,2164,2165,1083,2166,2167,271,17,34,68,69,35,70,140,141,282,283,71,142,284,568,569,1138,1139,2278,4556,4557,2279,285,570,571,143,286,287,9,5,10,20,40,41,21,42,84,85,43,86,87,11,22,23,3,6,12,24,48,49,25,50,100,200,201,402,804,805,1610,1611,403,101,202,404,405,203,406,812,813,1626,3252,3253,1627,407,51,13,7,14,28,56,112,224,225,113,57,114,228,456,912,1824,3648,3649,1825,913,1826,3652,3653,1827,3654,7308,7309,3655,457,914,1828,3656,7312,7313,3657,1829,915,1830,3660,7320,7321,3661,7322,7323,1831,229,458,916,917,1834,3668,3669,7338,7339,1835,459,918,1836,1837,919,1838,1839,115,230,231,462,463,926,927,29,58,116,117,59,118,119,238,476,952,1904,1905,953,477,954,955,1910,1911,239,478,956,957,479,15,30,60,120,240,241,482,483,121,242,484,968,969,1938,1939,485,970,971,1942,1943,243,486,972,973,1946,1947,3894,7788,15576,15577,7789,3895,487,974,1948,1949,975,1950,3900,7800,7801,15602,31204,31205,15603,3901,7802,15604,31208,31209,62418,124836,124837,249674,249675,499350,499351,62419,124838,124839,15605,7803,15606,31212,31213,15607,31214,31215,62430,62431,1951,3902,3903,7806,7807,15614,15615,61,122,244,245,123,246,247,31,62,124,248,249,498,996,997,1994,3988,7976,15952,15953,31906,31907,7977,15954,15955,31910,63820,63821,31911,3989,1995,3990,3991,7982,15964,31928,63856,63857,31929,15965,7983,499,125,250,500,501,1002,2004,4008,8016,8017,4009,8018,8019,2005,1003,2006,2007,251,502,503,1006,2012,2013,4026,8052,8053,4027,1007,2014,4028,8056,16112,16113,8057,16114,16115,4029,8058,16116,16117,8059,2015,63]                                   # every node of the 182-leaf tree, rpart numbering

# the default tree: node -> (question or None, mean grams, mothers)
SMALL = {
    1: ("weight", 2945, 189), 2: ("age", 2549, 42), 3: ("irritability", 3058, 147),
    4: (None, 2451, 32), 5: (None, 2864, 10), 6: (None, 2405, 17), 7: ("smoke", 3143, 130),
    14: ("age", 2920, 47), 15: ("race", 3269, 83), 28: (None, 2759, 33), 29: (None, 3299, 14),
    30: ("weight", 3037, 44), 31: ("weight", 3531, 39), 60: ("weight", 2973, 36), 61: (None, 3327, 8),
    62: (None, 3325, 17), 63: (None, 3690, 22), 120: (None, 2709, 13), 121: (None, 3121, 23),
}
# prune(fit, cp) in table order: the node that becomes a leaf, and the size after
STEPS = [(60, 9), (30, 8), (31, 7), (2, 6), (14, 5), (7, 3), (3, 2), (1, 1)]
SIZES = [1, 2, 3, 5, 6, 7, 8, 10]
OWN = dict(zip(SIZES, [727, 696, 664, 628, 616, 611, 605, 595]))
NEW = dict(zip(SIZES, [732, 741, 677, 676, 659, 677, 683, 695]))
ONE_SE = 691


def kids(k, nodes):
    return [c for c in (2 * k, 2 * k + 1) if c in nodes]


def layout(nodes, x0, x1, y0, dy):
    """In-order x for the leaves, parents centred over their children."""
    nodes = set(nodes)
    leaves = []

    def walk(k):
        ch = kids(k, nodes)
        if not ch:
            leaves.append(k)
        for c in ch:
            walk(c)
    walk(1)
    step = (x1 - x0) / max(len(leaves) - 1, 1)
    pos = {k: x0 + i * step for i, k in enumerate(leaves)}

    def place(k):
        ch = kids(k, nodes)
        if ch:
            pos[k] = sum(place(c) for c in ch) / len(ch)
        return pos[k]
    place(1)
    return {k: np.array([pos[k], y0 - dy * int(np.log2(k)), 0]) for k in nodes}


def descendants(k, nodes):
    out = []
    for c in kids(k, nodes):
        out += [c] + descendants(c, nodes)
    return out


class Pruning(Stage):
    WAIT_SCALE = 1.0
    PLAY_SCALE = 1.0

    def construct(self):
        # ---------------------------------------------------- 1. the whole tree
        bset = set(BIG)
        bpos = layout(BIG, -6.6, 1.4, 3.1, 0.3)
        bedges = {c: Line(bpos[c // 2], bpos[c], color=MUTED, stroke_width=1.2) for c in BIG if c > 1}
        bdots = {k: Dot(bpos[k], radius=0.035 if kids(k, bset) else 0.03,
                        color=CREAM if kids(k, bset) else GOLD) for k in BIG}
        by_depth = sorted(BIG, key=lambda k: k)
        self.play(LaggedStart(*[AnimationGroup(Create(bedges[k]) if k > 1 else Wait(0), FadeIn(bdots[k]))
                                for k in by_depth], lag_ratio=0.012), run_time=5.0)
        cap(self, "Monday's tree grown to the end: 182 leaves for 189 mothers.")
        self.wait(2.5)

        # two bars: its own births, new births
        bx = 4.6
        axis = Line([2.6, -2.0, 0], [6.8, -2.0, 0], color=MUTED, stroke_width=2)
        scale = 3.8 / 900
        def bar(x, v, col):
            return Rectangle(width=0.9, height=max(v * scale, 0.02), stroke_width=0).set_fill(col, 1) \
                .move_to([x, -2.0 + max(v * scale, 0.02) / 2, 0])
        b_own, b_new = bar(3.6, 14, SKY), bar(5.6, 880, GOLD)
        t_own = label("14 g", 26, SKY).next_to(b_own, UP, buff=0.12)
        t_new = label("about 880 g", 26, GOLD).next_to(b_new, UP, buff=0.12)
        l_own = label("its own births", 20, MUTED).move_to([3.6, -2.35, 0])
        l_new = label("new births", 20, MUTED).move_to([5.6, -2.35, 0])
        ttl = label("how far off, on average", 22, MUTED).move_to([4.7, 2.9, 0])
        self.play(FadeIn(axis), FadeIn(ttl), FadeIn(l_own), FadeIn(l_new), run_time=0.6)
        self.play(GrowFromEdge(b_own, DOWN), FadeIn(t_own), run_time=0.8)
        cap(self, "On the births it grew on, it is 14 grams off.")
        self.wait(2.5)
        self.play(GrowFromEdge(b_new, DOWN), FadeIn(t_new), run_time=1.2)
        cap(self, "On births it never saw, about 880. It learnt the mothers, not births.")
        self.wait(4.0)

        # ---------------------------------------- 2. cut back to the default tree
        cap(self, "Pruning: cut back every branch that does not pay for itself.")
        sset = set(SMALL)
        def anc(k):
            while k not in sset:
                k //= 2
            return k
        gone = [k for k in BIG if k not in sset]
        self.play(*[bdots[k].animate.move_to(bpos[anc(k)]).set_opacity(0) for k in gone],
                  *[bedges[k].animate.put_start_and_end_on(bpos[anc(k)], bpos[anc(k)] + RIGHT * 0.001).set_opacity(0)
                    for k in gone],
                  FadeOut(VGroup(axis, ttl, l_own, l_new, b_own, b_new, t_own, t_new)), run_time=3.0)
        for k in gone:
            self.remove(bdots[k], bedges[k])

        spos = layout(SMALL, -6.6, 1.2, 2.9, 0.8)
        nodes, edges = {}, {}
        for k, (q, g, n) in SMALL.items():
            nodes[k] = self.node(k, spos[k])
        for k in SMALL:
            if k > 1:
                edges[k] = Line(spos[k // 2], spos[k], color=MUTED, stroke_width=2.5)
        self.play(*[Transform(bedges[k], edges[k]) for k in SMALL if k > 1],
                  *[ReplacementTransform(bdots[k], nodes[k]) for k in SMALL], run_time=1.6)
        for k in SMALL:
            if k > 1:
                self.remove(bedges[k]); self.add(edges[k])
        self.bring_to_front(*nodes.values())
        cap(self, "R's defaults already stop at 10 leaves. Leaf: the mean, in grams.")
        self.wait(3.5)

        # ------------------------------------------------- 3. the error chart
        X0, X1, Y0, Y1 = 2.5, 6.3, -2.1, 2.2
        def cx(s): return X0 + (s - 1) / 9 * (X1 - X0)
        def cy(v): return Y0 + (v - 580) / (760 - 580) * (Y1 - Y0)
        frame = VGroup(Line([X0 - 0.15, Y0, 0], [X1 + 0.15, Y0, 0], color=MUTED, stroke_width=2),
                       Line([X0 - 0.15, Y0, 0], [X0 - 0.15, Y1, 0], color=MUTED, stroke_width=2))
        ticks = VGroup(*[label(str(s), 18, MUTED).move_to([cx(s), Y0 - 0.25, 0]) for s in SIZES])
        yt = VGroup(*[label(f"{v}", 16, MUTED).move_to([X0 - 0.5, cy(v), 0]) for v in (600, 650, 700, 750)])
        xl = label("leaves", 18, MUTED).move_to([(X0 + X1) / 2, Y0 - 0.55, 0])
        top = label("grams off, on average", 20, MUTED).move_to([(X0 + X1) / 2, Y1 + 0.55, 0])
        key = VGroup(label("own births", 18, SKY), label("new births", 18, GOLD)).arrange(RIGHT, buff=0.5) \
            .move_to([(X0 + X1) / 2, Y1 + 0.2, 0])
        self.play(FadeIn(frame), FadeIn(ticks), FadeIn(yt), FadeIn(xl), FadeIn(top), FadeIn(key), run_time=0.8)

        pts = {}
        def point(s):
            a = Dot([cx(s), cy(OWN[s]), 0], radius=0.07, color=SKY)
            b = Dot([cx(s), cy(NEW[s]), 0], radius=0.08, color=GOLD)
            pts[s] = (a, b)
            return a, b
        marker = DashedLine([cx(10), Y0, 0], [cx(10), Y1 - 0.1, 0], color=CREAM, stroke_width=1.5)
        a, b = point(10)
        self.play(FadeIn(a), FadeIn(b), FadeIn(marker), run_time=0.6)
        cap(self, "Each dot: how far off this tree is. Blue on its births, gold on new ones.")
        self.wait(3.0)

        # ------------------------------------------- 4. prune, one cut at a time
        visible = set(SMALL)
        lines_own, lines_new = VGroup(), VGroup()
        prev = 10
        first = True
        for node, size in STEPS:
            sub = descendants(node, visible)
            anims = [nodes[c].animate.move_to(spos[node]).set_opacity(0) for c in sub]
            anims += [edges[c].animate.put_start_and_end_on(spos[node], spos[node] + RIGHT * 0.001).set_opacity(0)
                      for c in sub]
            leaf = self.node(node, spos[node], leaf=True)
            anims.append(Transform(nodes[node], leaf))
            self.play(*anims, run_time=1.1 if not first else 1.6)
            for c in sub:
                self.remove(nodes[c], edges[c]); visible.discard(c)
            if size in OWN:
                a, b = point(size)
                lo = Line([cx(prev), cy(OWN[prev]), 0], [cx(size), cy(OWN[size]), 0], color=SKY, stroke_width=2)
                ln = Line([cx(prev), cy(NEW[prev]), 0], [cx(size), cy(NEW[size]), 0], color=GOLD, stroke_width=2.5)
                self.play(marker.animate.move_to([cx(size), (Y0 + Y1 - 0.1) / 2, 0]),
                          Create(lo), Create(ln), FadeIn(a), FadeIn(b), run_time=0.6)
                lines_own.add(lo); lines_new.add(ln)
                prev = size
            if first:
                cap(self, "The weakest question goes first: its two leaves fold back into one.")
                self.wait(2.5)
                first = False
            elif size == 5:
                cap(self, "Fewer leaves: blue rises every time. Gold falls, at first.")
                self.wait(2.5)
            elif size == 1:
                cap(self, "Down to one leaf: everyone gets the average, 2 945 g.")
                self.wait(2.5)
            else:
                self.wait(0.4)

        # ------------------------------------------------------- 5. choose
        best = Circle(radius=0.17, color=CREAM, stroke_width=3).move_to(pts[6][1])
        self.play(Create(best), run_time=0.6)
        cap(self, "Lowest gold: 6 leaves, 659 g off on new births.")
        self.wait(2.5)
        se = DashedLine([X0 - 0.15, cy(ONE_SE), 0], [X1 + 0.15, cy(ONE_SE), 0], color=GOLD, stroke_width=2)
        se_t = label("691", 18, GOLD).next_to(se, RIGHT, buff=0.08)
        self.play(Create(se), FadeIn(se_t), run_time=0.8)
        cap(self, "659 plus one standard error: 691. Under this line, as good as the best.")
        self.wait(3.0)
        pick = Circle(radius=0.19, color=GOLD, stroke_width=4).move_to(pts[3][1])
        self.play(Create(pick), marker.animate.move_to([cx(3), (Y0 + Y1 - 0.1) / 2, 0]), run_time=0.8)
        cap(self, "Keep the smallest tree under it: 3 leaves.")
        self.wait(2.5)

        # ------------------------------------------- 6. grow back to three leaves
        for node in (1, 3):
            ch = kids(node, sset)
            new_nodes = []
            for c in ch:
                nodes[c] = self.node(c, spos[c], leaf=(c in (2, 6, 7))).move_to(spos[node]).set_opacity(0)
                edges[c] = Line(spos[node], spos[node] + RIGHT * 0.001, color=MUTED, stroke_width=2.5).set_opacity(0)
                self.add(edges[c], nodes[c])
                new_nodes.append(c)
            self.play(Transform(nodes[node], self.node(node, spos[node])),
                      *[nodes[c].animate.move_to(spos[c]).set_opacity(1) for c in new_nodes],
                      *[edges[c].animate.put_start_and_end_on(spos[node], spos[c]).set_opacity(1) for c in new_nodes],
                      run_time=1.0)
            self.bring_to_front(*[nodes[k] for k in (1, 2, 3, 6, 7) if k in nodes])

        # the pruned tree, centred and readable
        final = {1: np.array([-2.6, 2.3, 0]), 2: np.array([-5.0, 0.4, 0]), 3: np.array([-0.4, 0.4, 0]),
                 6: np.array([-1.7, -1.6, 0]), 7: np.array([0.9, -1.6, 0])}
        big_nodes = {1: self.question("weight < 49.65 kg?", final[1]),
                     3: self.question("uterine irritability?", final[3]),
                     2: self.leaf_big(2549, 42, final[2], gold=True),
                     6: self.leaf_big(2405, 17, final[6]),
                     7: self.leaf_big(3143, 130, final[7])}
        big_edges = {k: Line(final[k // 2], final[k], color=MUTED, stroke_width=3) for k in (2, 3, 6, 7)}
        self.play(*[Transform(nodes[k], big_nodes[k]) for k in (1, 2, 3, 6, 7)],
                  *[Transform(edges[k], big_edges[k]) for k in (2, 3, 6, 7)], run_time=1.6)
        self.bring_to_front(*[nodes[k] for k in (1, 2, 3, 6, 7)])
        cap(self, "Pruned: two questions, three leaves. Yesterday's tree.")
        self.wait(4.0)

    # ------------------------------------------------------------ drawing
    def node(self, k, at, leaf=None):
        q, g, n = SMALL[k]
        is_leaf = (q is None) if leaf is None else leaf
        box = RoundedRectangle(width=0.72, height=0.42, corner_radius=0.06, stroke_width=2,
                               color=GOLD if is_leaf else CREAM)
        box.set_fill(GOLD if is_leaf else NAVY, 0.18 if is_leaf else 1)
        txt = label(f"{g:,}".replace(",", " ") if is_leaf else q, 15 if not is_leaf else 16,
                    CREAM)
        if txt.width > 0.64:
            txt.scale_to_fit_width(0.64)
        return VGroup(box, txt.move_to(box)).move_to(at)

    def question(self, s, at):
        txt = label(s, 24)
        box = RoundedRectangle(width=txt.width + 0.5, height=0.7, corner_radius=0.1, stroke_width=0)
        box.set_fill(CREAM, 1)
        txt.set_color(NAVY)
        return VGroup(box, txt.move_to(box)).move_to(at)

    def leaf_big(self, g, n, at, gold=False):
        a = label(f"{g:,} g".replace(",", " "), 30, CREAM)
        b = label(f"{n} mothers", 18, MUTED)
        grp = VGroup(a, b).arrange(DOWN, buff=0.1)
        box = RoundedRectangle(width=2.0, height=1.05, corner_radius=0.1, stroke_width=3,
                               color=GOLD if gold else CREAM)
        box.set_fill(GOLD if gold else NAVY, 0.18 if gold else 1)
        return VGroup(box, grp.move_to(box)).move_to(at)
