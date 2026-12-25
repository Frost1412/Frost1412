"""Side quests: one line while folded, a ruled list when opened."""
from common import *

ROWS = [("EBU2024", "HTML", "E-Business final campaign project"), ("Starbucks-clone-project", "HTML · CSS", "Frontend craft & layout trial"), ("thiep_2026", "CSS", "Bespoke invitation & styling study"), ("forbidden_project", "HTML", "*Cấm thuật* — experimental web craft"), ("Fr0sTByte12.github.io", "HTML", "Early personal citadel on GitHub Pages")]
TT, SLOT, H0, HH, HR = 20.0, 4.0, 78, 40, 78


def summary():
    c = Clock(TT)
    b = (crop("side", 0, H0) + f'<g transform="translate(-24 9) scale(.885 .86)" fill="{YELLOW}"><path d="{BR["bandL"][0]}"/></g>{Dp("Side Quests & Web Artifacts", 30, 54, 40, C["ink"], "gloock", .76, -.02)}'
         f'{T(str(len(ROWS)), 914, 56, 44, PALE, "abril", 1.16, anchor="end")}<path d="M936 34L951 49L966 34" fill="none" stroke="{YELLOW}" stroke-width="5"/>')
    doc("side-0", H0, b, c, "", "Side Quests & Web Artifacts")


def head():
    """column names, drawn on top of the first row: an image of its own would be too low for GitHub's line height on a phone"""
    return f'<path d="{rough(-20, 6, 1040, 28, 7, 0, 10)}" fill="#f1f3f2"/>' + "".join(T(t, x, 27, 20.5, "#3b4043", "noto", 1.05) for t, x in (("Contract", 78), ("Discipline", 420), ("Briefing", 580)))


def row(i):
    n, di, br = ROWS[i]
    c, a = Clock(TT), i * SLOT
    b = a + SLOT
    f = lambda v, y=1: f"transform:scale({v},{y})"
    band = c.a([(0, f(0, .5)), (a, f(0, .5), "cubic-bezier(.1,.7,.3,1)"), (a + .13, f(1.04, 1.08), "ease-out"), (a + .24, f(1)), (b - .14, f(1), "ease-in"), (b, f(0, .4))], origin="0px 35px")
    on = c.show([(a + .05, b - .05)])

    def line(p, q):
        o, X, s = T(str(i + 1), 30, 48, 34, p, "abril", 1.1) + T(n, 78, 46, fit(n, 320, 25, sx=1.05), p, "noto", 1.05) + T(di, 420, 46, 21, q, "noto", 1.05), 580, fit(br.replace("*", ""), 396, 22.5)
        for k, t in enumerate(br.split("*")):
            if t:
                o += T(t.strip() if k == 1 else t, X, 46, s, q, "noto", 1, slant=.22 if k == 1 else 0)
                X += width(t, s)
        return o
    top, H = (HH, HH + HR) if i == 0 else (0, HR)
    body = (crop("side", H0 + (HH + i * HR if i else 0), H) + (head() if i == 0 else "") + f'<g transform="translate(0 {top})">' + (ragline(24, HR - 1.5, 976, HR - 1.5, 1.8, i + 2) if i < 4 else "")
            + f'<g class="{c.show([(a, b)])}" opacity="{int(i == 0)}"><g transform="translate(-24 8) scale(1.04 .82)"><g class="{band}" fill="{YELLOW}">{boil("bandL")}</g></g></g>{line(PALE, SOFT)}<g class="{on}" opacity="{int(i == 0)}">{line(C["ink"], C["ink"])}</g></g>')
    doc(f"side-{i + 1}", H, body, c, "", ("Contract, Discipline, Briefing. " if i == 0 else "") + f'{n} ({di}): {br.replace("*", "")}')


def footer():
    H, c = 104, Clock(24)
    star = "M0 -26L5 -5L26 0L5 5L0 26L-5 5L-26 0L-5 -5Z"
    body = crop("foot", 0, H) + f'<path d="{star}" transform="translate(56 54)" fill="#fbfbfa"/>{display("FINIS CORONAT OPUS.", 104, 720, 30, 78, "gloock", 9, .5, -.01)}<path d="M922 62L938 46L954 62" fill="none" stroke="{RED}" stroke-width="5.5"/>'
    doc("footer", H, body, c, "", "Finis coronat opus.")


if __name__ == "__main__":
    summary()
    [row(i) for i in range(5)]
    footer()
