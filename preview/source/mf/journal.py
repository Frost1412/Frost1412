from common import *
import runpy

INTRO = "I'm *Kaiser Kim*, a master's student at the *University of Salento*. I build study tools, experiment with speech emotion recognition, and design things from models, games, to even a whole project."
SKY = runpy.run_path(str(ART / "towers_poly.py"))["SKY"]
_P = SKY[2:-4]
OUTL = "M" + "L".join(f"{x} {y}" for x, y in _P) + f"L{_P[-1][0]} 300L{_P[0][0]} 300Z"


def qpt(P, t):
    u = 1 - t
    return tuple(u**3 * P[0][i] + 3 * u*u*t * P[1][i] + 3 * u*t*t * P[2][i] + t**3 * P[3][i] for i in (0, 1))


def journal():
    H, TT = 500, 26.0
    S = Scene("journal", H, "journal", 0, T=TT)
    c, out = S.clk, TT - .44
    S.add(f'<g class="{enter(c, .42, 60, 0)}">{thin_ring(c, 846, 318, 176, .42, 7)}</g>')
    # Lecce stands on the edge of the message window
    S.add(f'<g class="{enter(c, .40, 0, 120, .3)}"><g transform="translate(16 160) scale(.74)"><path d="{OUTL}" fill="none" stroke="#fbfbfa" stroke-width="6" stroke-linejoin="round"/><image width="335" height="335" href="{file(ART / "towers.webp")}"/></g></g>')
    S.add(f'<g class="{enter(c, .46, -90, 0, .22)}">{display("PER ASPERA", 262, 640, 168, 214, "gloock", 3, .5, -.02)}</g><g class="{enter(c, .54, 90, 0, .22)}">{display("AD ASTRA.", 306, 640, 226, 272, "gloock", 4, .5, -.02)}</g>')
    # the road, and the star that travels it
    P = ((650, 318), (560, 286), (420, 344), (262, 316))
    road = f"M{P[0][0]} {P[0][1]}C" + " ".join(f"{a} {b}" for a, b in P[1:])
    L = sum(math.dist(qpt(P, i / 200), qpt(P, (i + 1) / 200)) for i in range(200))
    draw = c.a([(0, f"stroke-dashoffset:{fmt(L)}"), (.8, f"stroke-dashoffset:{fmt(L)}", "cubic-bezier(.3,.1,.3,1)"), (1.8, "stroke-dashoffset:0"), (TT - .45, "stroke-dashoffset:0", "ease-in"), (TT - .2, f"stroke-dashoffset:{fmt(-L)}"), (TT, f"stroke-dashoffset:{fmt(-L)}")])
    S.add(f'<path class="{draw}" d="{road}" fill="none" stroke="#fbfbfa" stroke-width="2.6" stroke-dasharray="{fmt(L)}"/>')
    for (x, y), lab, lx, t in ((P[0], "FIT HANU", 508, .8), (P[3], "Lecce / Italy", 278, 1.6)):
        S.add(f'<g class="{enter(c, t, 0, 0, .2, sc=.2)}"><circle cx="{x}" cy="{y}" r="8" fill="#0c1518" stroke="#fbfbfa" stroke-width="2.6"/></g>')
        S.add(f'<g class="{enter(c, t + .08, 24, 0)}">{Dp(lab, lx, y - 14 if lab[0] == "L" else y - 18, 22, PALE, "gloock", .78, 0, sx=1.3)}</g>')
    stops, a, b = [(0, f"transform:translate({P[0][0]}px,{P[0][1]}px)")], 2.4, 9.5
    for i in range(25):
        x, y = qpt(P, i / 24)
        stops.append((a + (b - a) * i / 24, f"transform:translate({fmt(x)}px,{fmt(y)}px)"))
    star = "M0 -17L3.4 -3.8L17 0L3.4 3.8L0 17L-3.4 3.8L-17 0L-3.4 -3.8Z"
    S.add(f'<g class="{c.a(stops)}" transform="translate({P[3][0]} {P[3][1]})"><g class="{enter(c, 1.4, 0, 0, .2, sc=.1)}"><path d="{star}" fill="#fbfbfa" stroke="#0c1518" stroke-width="4" paint-order="stroke"/></g></g>')
    # the message window: name on the green stroke, text typed in
    S.add(f'<g class="{grow(c, .36, .26)}"><path d="{rough(-60, 362, 800, 152, 14, .0, 34)}" fill="#0a1113"/></g>')
    S.add(sweepband(c, .58, -26, 342, .40, .72, GREEN))
    S.add(f'<g class="{enter(c, .66, -50, 0)}">{Dp("Kaiser Kim", 30, 378, 34, C["ink"], "gloock", .76, -.02)}{Dp("Seeker", 408, 377, 21, SOFT, "gloock", .78, 0, sx=1.3)}</g>')
    size, x0, t = 24.5, 30, .95
    for i, line in enumerate(rich(INTRO, 640, size)):
        n = sum(len(w) for w, _, _ in line)
        d, y = n * .013, 422 + i * 32
        cl = c.a([(0, "transform:scaleX(0)"), (t, "transform:scaleX(0)", f"steps({max(6, n // 2)},end)"), (t + d, "transform:scaleX(1)"), (out, "transform:scaleX(1)", "step-end"), (out + .12, "transform:scaleX(0)")], origin=f"{x0}px 0px")
        S.defs += f'<clipPath id="l{i}"><path class="{cl}" d="M{x0 - 4} {y - 28}H760V{y + 9}H{x0 - 4}Z"/></clipPath>'
        S.add(f'<g clip-path="url(#l{i})">' + "".join(T(w, x0 + x, y, size, "#ffffff" if k else "#c3cdcd") for w, k, x in line) + "</g>")
        t += d + .02
    href, (iw, ih, ip) = cutout("hanu", 720, (20, 6, 745, 1127), False, 5, 76)
    k = 402 / 720
    art = f'<image x="{fmt(1016 - iw * k)}" y="{fmt(H + 8 - 402 - ip * k)}" width="{fmt(iw * k)}" height="{fmt(ih * k)}" href="{href}"/>'
    sway = c.free("hs", "0%,100%{transform:rotate(0deg)}50%{transform:rotate(-.5deg)}", "8.5s ease-in-out infinite;transform-origin:880px 500px")
    S.add(f'<g class="{sway}">{paintin(S, "hn", art, 730, 96, 290, 412, .46, 34)}</g>')
    heading(S, "JOURNAL", 11, "From FIT HANU to the baroque stone of Lecce.", 500)
    S.save("Journal, Lecce, Italy. Per aspera ad astra. From FIT HANU to the baroque stone of Lecce. " + INTRO.replace("*", ""))


if __name__ == "__main__":
    journal()
