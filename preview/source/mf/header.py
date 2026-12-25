"""The main menu: six words in a fan, one stroke of paint that jumps from word to word, the portrait on the right.
It opens once, when the page loads; after that only the choice moves."""
from common import *

W6 = [("GitHub Profile", "gravitas", [(236, -14), (560, 104), (552, 141), (216, 56)], C["skill"], "Command"),
      ("Kaiser Kim", "gloock", [(16, 64), (562, 164), (558, 224), (4, 198)], C["equip"], "Per aspera ad astra"),
      ("Seeker", "goblin", [(116, 208), (522, 232), (520, 282), (108, 304)], C["follow"], "Sagittarius"),
      ("Lecce", "abril", [(8, 328), (510, 290), (514, 338), (20, 444)], C["quest"], "Baroque stone"),
      ("Italia", "bodoni", [(150, 420), (526, 338), (532, 374), (164, 500)], C["cal"], "University of Salento"),
      ("@Frost1412", "ultra", [(232, 506), (590, 378), (600, 416), (268, 580)], C["memo"], "GitHub")]
H, SLOT, ORDER = 526, 4.6, [1, 2, 3, 4, 5, 0]                  # the owner's name is chosen first
TT = SLOT * len(W6)
SPAN = {w: (i * SLOT, (i + 1) * SLOT) for i, w in enumerate(ORDER)}
FACE = "translate(664 252) rotate(-56) scale(.84) translate(-345 -250) translate(800 0) scale(-1 1)"
FLY = [(-96, -36, -74, -1), (64, -78, 46, 1), (-44, 84, -118, 1), (104, 26, 82, -1), (8, -112, 30, 1), (-128, 18, 150, 1)]
c = Clock(TT)
mid = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
shut = lambda w: "" if w == ORDER[0] else ' opacity="0"'       # without motion only the first choice is shown


def bigger(q, l=1.34, r=1.26):
    """the quad of a chosen word: both ends grow around their own middle"""
    a, b = mid(q[0], q[3]), mid(q[1], q[2])
    f = lambda p, o, k, dx: (o[0] + (p[0] - o[0]) * k + dx, o[1] + (p[1] - o[1]) * k)
    return [f(q[0], a, l, -12), f(q[1], b, r, 16), f(q[2], b, r, 16), f(q[3], a, l, -12)]


def stroke(q):
    """where the paint lies under a quad: start, angle, scale along and across"""
    a, b = mid(q[0], q[3]), mid(q[1], q[2])
    t = math.atan2(b[1] - a[1], b[0] - a[0])
    d = (math.cos(t), math.sin(t))
    k, e = (a[0] + 70) / d[0], min(60, max(18, (588 - b[0]) / d[0]))
    P, Q = (a[0] - d[0] * k, a[1] - d[1] * k), (b[0] + d[0] * e, b[1] + d[1] * e)
    return P, math.degrees(t), math.dist(P, Q) / 561.7, max(.62, 1.5 * math.dist(q[0], q[3]) / 172)


LEAN = math.degrees(math.atan2(44, 560))                       # the drawn stroke leans this much by itself


def fly(i):
    """a letter comes in from its own direction, once"""
    x, y, r, fx = FLY[i % 6]
    t, far = .10 + ((i * 7) % 5) * .055, f"opacity:0;transform:translate({x}px,{y}px) rotate({r}deg) scale({fx},1)"
    return c.once([(0, far), (t, far, "cubic-bezier(.16,.9,.3,1)"), (t + .22, "opacity:1;transform:translate(0px,0px) rotate(0deg) scale(1,1)")], box=True, origin="center")


words = chosen = labels = ""
n = 0
for w, (text, fn, q, col, label) in enumerate(W6):
    room = []                                                  # neighbours make room for the chosen word
    for s in ORDER:
        a, b = SPAN[s]
        k = w - s
        v = "translate(0px,0px)" if k == 0 else f"translate({-3 if k < 0 else 5}px,{fmt((-15 if k < 0 else 13) / (1 + .55 * (abs(k) - 1)))}px) rotate({fmt((-.7 if k < 0 else .7) / abs(k), 2)}deg)"
        room += [(a + .13, f"transform:{v}"), (b, f"transform:{v}", SPRING)]
    a, b = SPAN[w]
    on = c.show([(a, b)])
    off = c.a([(0, "opacity:1", "step-end"), (a, "opacity:0", "step-end"), (b, "opacity:1", "step-end")] if a else [(0, "opacity:0", "step-end"), (b, "opacity:1", "step-end")])
    L = letters(text, q, fn, .73, -.035)
    words += f'<g class="{off}"{"" if shut(w) else " opacity=" + chr(34) + "0" + chr(34)}><g class="{c.a(room)}">' + "".join(f'<path class="{fly(n + i)}" d="{d}"/>' for i, (d, _, _) in enumerate(L)) + "</g></g>"
    n += len(text)
    Q = bigger(q)
    pop = c.a([(0, "transform:scale(.9)"), (a, "transform:scale(.86)", "cubic-bezier(.2,1.6,.4,1)"), (a + .17, "transform:scale(1)")], box=True, origin="0% 50%")
    chosen += f'<g class="{on}"{shut(w)}><path class="{pop}" d="{"".join(d for d, _, _ in letters(text, Q, fn, .72, -.035))}"/></g>'
    # small black label hanging on the lower right corner of the word
    size, lw = 17.5, width(label.upper(), 17.5, sx=1.02, track=.015)
    tilt = math.degrees(math.atan2(Q[2][1] - Q[3][1], Q[2][0] - Q[3][0]))
    x, y = Q[2][0] - lw * .42, Q[2][1] - lw * .42 * math.tan(math.radians(tilt)) + 11
    unroll = c.a([(0, "transform:scaleX(0)"), (a + .10, "transform:scaleX(0)", "cubic-bezier(.2,.9,.3,1)"), (a + .24, "transform:scaleX(1)")], origin="0px 0px")
    labels += (f'<g class="{on}"{shut(w)}><g transform="translate({fmt(x)} {fmt(y)}) rotate({fmt(tilt, 2)})"><g class="{unroll}"><path d="{BR["tag"][0]}" transform="translate({fmt(-lw / 2 - 17)} -18) scale({fmt((lw + 34) / 204, 3)} 1.06)" fill="{C["ink"]}"/>'
               f'{T(label.upper(), -lw / 2, 6, size, "#fff", "noto", 1.02, track=.015)}</g></g></g>')

# one stroke of paint for all six words; it changes place and colour, never number
jumps = []
for s in ORDER:
    (px, py), r, sx, sy = stroke(bigger(W6[s][2]))
    at = lambda kx, ky: f"transform:translate({fmt(px)}px,{fmt(py)}px) rotate({fmt(r, 2)}deg) scale({fmt(sx * kx, 3)},{fmt(sy * ky, 3)}) rotate({fmt(-LEAN, 2)}deg) translate(0px,-132px);fill:{W6[s][3]}"
    a, b = SPAN[s]
    jumps += [(a, at(.12, .7), "cubic-bezier(.1,.8,.3,1)"), (a + .11, at(1.05, 1.05), "ease-out"), (a + .22, at(1, 1)), (b - .001, at(1, 1), "step-end")]
(px, py), r, sx, sy = stroke(bigger(W6[ORDER[0]][2]))
paint = f'<g class="{c.a(jumps, origin="0px 0px")}" fill="{W6[ORDER[0]][3]}" transform="translate({fmt(px)} {fmt(py)}) rotate({fmt(r, 2)}) scale({fmt(sx, 3)} {fmt(sy, 3)}) rotate({fmt(-LEAN, 2)}) translate(0 -132)">{boil("menuA")}</g>'

# the owner's own portrait, mirrored and tilted: brushed in with dry strokes, then swapped for a plain copy
rows = ""
for j in range(14):
    t = .20 + ((j * 5) % 7) * .022
    rows += f'<g transform="translate(408 {j * 43 - 34}) scale(1.02 1.5)"><g class="{c.once([(0, "transform:scaleX(0)"), (t, "transform:scaleX(0)", "cubic-bezier(.3,.6,.4,1)"), (t + .24, "transform:scaleX(1)")], origin="0px 0px" if j % 2 else "610px 0px")}"><use href="#bn"/></g></g>'
defs = f'<path id="bn" d="{BR["band"][1]}"/><image id="me" width="800" height="913" href="{file(ART / "portrait.webp")}"/><mask id="rv" maskUnits="userSpaceOnUse" x="380" y="-40" width="660" height="650"><g fill="#fff">{rows}</g></mask>'
sway = c.free("sway", "0%,100%{transform:rotate(0deg) scale(1)}50%{transform:rotate(-1.1deg) scale(1.014)}", "9s ease-in-out infinite;transform-origin:900px 520px")
after = lambda t: c.once([(0, "opacity:0", "step-end"), (t, "opacity:1")])
before = lambda t: c.once([(0, "opacity:1", "step-end"), (t, "opacity:0")])
unfold = c.once([(0, "opacity:0;transform:scale(.6) rotate(-40deg)"), (.3, "opacity:0;transform:scale(.6) rotate(-40deg)", EASE), (.7, "opacity:1;transform:scale(1) rotate(0deg)")], box=True, origin="center")
doc("header", H, crop("head", 0, H, 60)
    + f'<g class="{unfold}">{ring(c, 742, 262, 226, "#f2f2ef", .42, 110, 5, 7)}</g>'
    + f'<g transform="translate(6 -12)"><g class="{sway}"><g class="{after(.62)}"><use href="#me" transform="{FACE}"/></g><g class="{before(.64)}" opacity="0"><g mask="url(#rv)"><use href="#me" transform="{FACE}"/></g></g></g></g>'
    + f'<g transform="translate(-2 -4) scale(.932)"><g class="{after(.34)}">{paint}</g><g fill="#f8f8f6">{words}</g><g class="{after(.36)}"><g fill="{C["ink"]}">{chosen}</g>{labels}</g></g>',
    c, defs, "GitHub Profile. Kaiser Kim (@Frost1412), Seeker, Lecce, Italia. Per aspera ad astra.")
