from common import *

VIR = [("Wisdom", "AI/ML", 5, -90), ("Imagination", "Game", 5, -18), ("Courage", "Web", 4, 54), ("Eloquence", "UI", 5, 126), ("Tolerance", "DSA", 4, 198)]
DECK = [("I", "Archetype", "The Scholar", ["Python · Java · JavaScript", "HTML5 · CSS3 · Luau (Roblox)"], "book"),
        ("II", "Mastered", "The Mage", ["PyTorch · HuggingFace · Librosa", "Scikit-learn · Pandas · NumPy"], "star"),
        ("III", "Archetype", "The Artificer", ["Flask · Streamlit · MathJax", "Gemini API · Git · GitHub"], "gear")]


def icon(kind, x, y, s):
    if kind == "book":
        d = "M0 -14C-10 -22 -26 -22 -34 -17V20C-26 15 -10 15 0 23C10 15 26 15 34 20V-17C26 -22 10 -22 0 -14ZM0 -14V23"
    elif kind == "star":
        d = "M0 -38L7 -9L36 -11L11 4L21 32L0 12L-21 32L-11 4L-36 -11L-7 -9Z"
    else:
        q = []
        for j in range(8):
            for da, r in ((-13, 26), (-9, 35), (9, 35), (13, 26)):
                a = math.radians(j * 45 + da)
                q.append((math.cos(a) * r, math.sin(a) * r))
        d = "M" + "L".join(f"{fmt(a)} {fmt(b)}" for a, b in q) + "Z" + circ(0, 0, 12)
    return f'<path d="{d}" transform="translate({x} {y}) scale({s})" fill="none" stroke-width="{fmt(2.2 / s)}" stroke-linejoin="round"/>'


def arch():
    H, TT = 560, 26.0
    S = Scene("archetypes", H, "arch", 0, T=TT)
    c = S.clk
    X, Y, RR = 763, 350, 114
    slots = [(1.6 + i * 7.9, 1.6 + (i + 1) * 7.9) for i in range(3)]
    # right: the figure in the broken circle, five virtues around it
    pt = lambda a, r: (X + math.cos(math.radians(a)) * r, Y + math.sin(math.radians(a)) * r)
    poly = lambda r: "M" + "L".join(f"{fmt(pt(v[3], r)[0])} {fmt(pt(v[3], r)[1])}" for v in VIR) + "Z"
    S.add(f'<g class="{enter(c, .42, 0, 0, .3, sc=.6, rot=-40)}">{thin_ring(c, X, Y, 142, .7, 7, 80, 9)}</g>')
    R, drawings = random.Random(4), ""
    for k in range(4):
        q = []
        for j in range(5):
            a0, a1 = VIR[j][3], VIR[(j + 1) % 5][3]
            a1 += 360 if a1 < a0 else 0
            p0, p1 = pt(a0, VIR[j][2] / 5 * RR), pt(a1, VIR[(j + 1) % 5][2] / 5 * RR)
            for m in range(12):
                t, e = m / 12, 1 + R.uniform(-.035, .035)
                q.append((X + (p0[0] + (p1[0] - p0[0]) * t - X) * e, Y + (p0[1] + (p1[1] - p0[1]) * t - Y) * e))
        drawings += f'<path class="b{k}"{" visibility=" + chr(34) + "hidden" + chr(34) if k else ""} d="M{"L".join(f"{fmt(a)} {fmt(b)}" for a, b in q)}Z"/>'
    S.add(f'<g class="{enter(c, .46, 0, 0, .2, sc=.7)}"><path d="{poly(RR)}" fill="#0a0f1099" stroke="#fbfbfa" stroke-width="1.2" stroke-opacity=".5"/></g>')
    S.add(f'<g class="{c.a([(0, "transform:scale(0) rotate(-30deg)"), (.62, "transform:scale(0) rotate(-30deg)", SPRING), (.95, "transform:scale(1) rotate(0deg)"), (TT - .42, "transform:scale(1) rotate(0deg)", "ease-in"), (TT - .2, "transform:scale(0) rotate(20deg)"), (TT, "transform:scale(0) rotate(20deg)")], origin=f"{X}px {Y}px")}" fill="{RED}">{drawings}</g>')
    href, (iw, ih, ip) = cutout("stand", 700, (64, 20, 664, 1362), False, 5, 78)
    k = 292 / 700
    art = f'<image x="{fmt(X - iw * k / 2 + 3)}" y="{fmt(Y + 150 - 292 - ip * k)}" width="{fmt(iw * k)}" height="{fmt(ih * k)}" href="{href}"/>'
    S.add(paintin(S, "fg", art, X - 110, Y - 158, 220, 318, .50, 32))
    for i, (n, d, r, a) in enumerate(VIR):
        x, y = pt(a, 160)
        lx, ly, an = [(x + 34, y - 4, "start"), (984, y - 50, "end"), (x + 14, y + 43, "middle"), (x - 14, y + 43, "middle"), (540, y - 50, "start")][i]
        S.add(f'<g class="{enter(c, .70 + i * .06, 0, 0, .2, sc=.3)}"><circle cx="{fmt(x)}" cy="{fmt(y)}" r="22" fill="{C["ink"]}" stroke="#fbfbfa" stroke-width="2"/>{T(str(r), x, y + 10.5, 30, PALE, "abril", 1.12, anchor="middle")}'
              f'{Dp(n, lx, ly, 21.5, PALE, "gloock", .78, 0, an, sx=1.16)}{T(d, lx, ly + 20, 18.5, "#c3a9a4", "noto", 1.05, anchor=an)}</g>')
    S.add(f'<g class="{enter(c, .60, 40, 0)}">{Dp("Royal Virtues", 976, 146, 25, PALE, "gloock", .78, 0, "end", sx=1.35)}{T("Rank 1 – 5", 976, 169, 18.5, "#c3a9a4", "noto", 1.05, anchor="end")}</g>')
    # divider left behind by the slab
    S.add(f'<g class="{enter(c, .40, 0, 0, .2)}">{ragline(520, 100, 508, H + 10, 3.4, 8)}</g>')
    # left: the deck, one cell per archetype, one band that moves
    S.add(f'<g class="{enter(c, .52, -50, 0)}">{Dp("Equipped Archetype Deck", 34, 176, 25, PALE, "gloock", .78, 0, sx=1.35)}</g>')
    x, y0, w, h, step = 30, 196, 452, 104, 116
    p = lambda i: f"transform:translateY({i * step}px)"
    stops = [(0, p(0)), (slots[0][1], p(0), SPRING), (slots[0][1] + .17, p(1)), (slots[1][1], p(1), SPRING), (slots[1][1] + .17, p(2)), (TT - .3, p(2), "step-end"), (TT - .01, p(0))]
    S.add(f'<g class="{c.a(stops)}">{sweepband(c, .74, -26, y0 + 6, .543, 1.32, RED)}</g>')
    for i, (num, role, name, skills, ic) in enumerate(DECK):
        y = y0 + i * step
        A, B = slots[i]
        on = c.show([(A if i else .84, B)])
        lf = cell(x + 4, y + 4, w - 8, h - 8)
        body = lambda f, g: (f'{Dp(name, x + 96, y + 36, 31, f, "gloock", .78, -.01, sx=1.35)}<g stroke="{f}">{icon(ic, x + w - 36, y + 29, .46)}</g>'
                             + "".join(T(s, x + (118 if j == 0 else 148), y + 62 + j * 25, 20.5, g, "noto", 1.02) for j, s in enumerate(skills)))
        S.add(f'<g class="{enter(c, .56 + i * .07, -60, 0, .2)}"><path d="{rough(x, y, w, h, i + 21, 0, 3)}" fill="#fbfbfa"/><path d="{lf}" fill="{C["cell"]}"/>{T(num, x + 20, y + 40, 34, PALE, "abril", 1.1)}{body(PALE, "#c6d2d2")}'
              f'{Dp(role, x + 9, y + h - 9, 17, "#55595c", "gloock", .8, 0, sx=1.1)}'
              f'<g class="{on}" opacity="{int(i == 0)}"><path d="{lf}" fill="{RED}"/>{T(num, x + 20, y + 40, 34, C["ink"], "abril", 1.1)}{body(C["ink"], C["ink"])}</g></g>')
    heading(S, "ARCHETYPES", 8, "Toolset", 250)
    S.save("Archetypes, toolset. Equipped archetype deck: " + " ".join(f"{a} {n}, {r.lower()}: {', '.join(' · '.join(s).split(' · '))}." for a, r, n, s, _ in DECK) + " Royal Virtues: " + ", ".join(f"{n} ({d}) rank {r}" for n, d, r, _ in VIR) + ".")


if __name__ == "__main__":
    arch()
