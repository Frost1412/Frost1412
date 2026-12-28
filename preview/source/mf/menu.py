"""Under the fan: the four screens, then the button legend that every screen of the game has along its bottom edge."""
from common import *

HEAD, NH, LH, TT, SLOT = 526, 96, 60, 17.6, 4.4
NAV = [("journal", "Journal", GREEN), ("quests", "Quests", YELLOW), ("arch", "Archetypes", RED), ("cal", "Calendar", LIME)]
SOC = [("email", "Email", '<g fill="none" stroke="#0a1113" stroke-width="2.8"><rect x="-11" y="-8" width="22" height="16"/><path d="M-11 -8L0 2L11 -8"/></g>'),
       ("github", "GitHub", None), ("instagram", "Instagram", '<g fill="none" stroke="#0a1113" stroke-width="2.8"><rect x="-10" y="-10" width="20" height="20" rx="5"/><circle r="4.6"/></g><circle cx="5.6" cy="-5.6" r="1.6" fill="#0a1113"/>'),
       ("facebook", "Facebook", None),
       ("portfolio", "Portfolio", '<g fill="none" stroke="#0a1113" stroke-width="2.6"><circle r="11.4"/><ellipse rx="4.9" ry="11.4"/><path d="M-11.4 0H11.4"/></g>')]
SW = 1000 // len(SOC)                                          # the legend fills the width, whatever the number of keys


def nav(i):
    key, word, col = NAV[i]
    c, a = Clock(TT), i * SLOT
    b = a + SLOT
    g = tex("head", (i * 250, HEAD, i * 250 + 250, HEAD + NH), None, 60)
    f = lambda sx, sy=1: f"transform:scale({sx},{sy})"
    band = c.a([(0, f(0, .6))] + [(a, f(0, .6), "cubic-bezier(.1,.7,.3,1)"), (a + .14, f(1.05, 1.1), "ease-out"), (a + .25, f(1)), (b - .14, f(1), "ease-in"), (b, f(0, .5))], origin="0px 27px")
    on, sz = c.show([(a + .05, b - .06)]), fit(word, 200, 43, "gloock", small=.76, track=-.02)
    pop = c.a([(0, f(1)), (a, f(.92, .92), SPRING), (a + .18, f(1.05, 1.05)), (b - .1, f(1.05, 1.05), "ease-out"), (b, f(1))], origin="26px 50px")
    w = lambda q: Dp(word, 26, 63, sz, q, "gloock", .76, -.02)
    body = (f'<image width="250" height="{NH}" href="{g}"/>' + ragline(0 if i else -20, 2, 250 if i < 3 else 270, 2, 2.4, 3)
            + f'<path d="{rough(26, 78, 60, 4.4, i + 2, 0, 8, 3)}" fill="{col}"/><g{"" if i == 0 else " opacity=" + chr(34) + "0" + chr(34)} class="{c.show([(a, b)])}"><g transform="translate(20 14) scale(.36 1.24)"><g class="{band}" fill="{col}">{boil("band")}</g></g></g>'
            + f'<g class="{pop}">{w(PALE)}<g class="{on}" opacity="{int(i == 0)}">{w(C["ink"])}</g></g>')
    doc(f"nav-{key}", NH, body, c, "", word, w=250, snug=True)


def soc(i):
    key, word, ic = SOC[i]
    if ic is None:
        s = (REPO / f"images/btn-{key}.svg").read_text(encoding="utf-8")
        ic = '<path fill="#0a1113" d="' + re.search(r'<g transform="translate\(32 33\)[^>]*>\s*<path[^>]*? d="([^"]+)"', s)[1] + '"/>'
    c = Clock(TT)                                              # the legend stands still, as in the game
    body = (f'<path d="M0 0H{SW}V{LH}H0Z" fill="#070d0f"/><circle cx="38" cy="30" r="18" fill="#f4f5f3"/><g transform="translate(38 30) scale(.86)">{ic}</g>{T(word, 66, 38, 24, PALE, "noto", 1.06)}')
    doc(f"soc-{key}", LH, body, c, "", word, w=SW, snug=True)


if __name__ == "__main__":
    for i in range(len(NAV)):
        nav(i)
    for i in range(len(SOC)):
        soc(i)
