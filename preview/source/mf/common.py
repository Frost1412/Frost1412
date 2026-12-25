"""What every condensed screen shares: one giant title, one grey question strip, one accent colour, one cursor."""
from ui import *
from cut import cutout

SOFT, DIM, PALE = "#e3e8e7", "#b3c1c1", "#f7f7f5"
GREEN, YELLOW, RED, LIME = C["memo"], C["quest"], C["equip"], C["cal"]


def heading(S, word, seed, ask, w=440, x0=-2, x1=1000):
    """the submenu header of the game: title cut by the top edge, a hairline, the question on a white stroke"""
    c = S.clk
    S.add(titleletters(S, word, x0, x1, -16, 92, "abril", seed, .75))
    S.add(f'<g class="{grow(c, .34, .3)}">{ragline(0, 102, 1000, 102, 2.6, seed)}</g>')
    S.add(f'<g class="{enter(c, .46, -90, 0, .22)}"><path d="{rough(-40, 106, w, 28, seed, 0, 52)}" fill="#f1f3f2"/>{T(ask, 26, 126.5, 20.5, "#565c5f", "noto", 1.02)}</g>')


def display(text, x0, x1, y0, y1, n, seed, wear, track):
    """a worn line of display type as one shape (it moves as a whole)"""
    return f'<path d="{"".join(d for d, _ in wornletters(text, ((x0, y0), (x1, y0), (x1, y1), (x0, y1)), n, track, wear, seed))}" fill="{PALE}"/>'


def rich(text, maxw, size, sx=1.0):
    """wrap a text with *highlighted* runs -> lines of (word, highlighted, x)"""
    words, on = [], False
    for w in text.split(" "):
        on = on or w.startswith("*")
        words.append((w.replace("*", ""), on))
        if "*" in w[1:]:
            on = False
    gap = width("n n", size, sx=sx) - 2 * width("n", size, sx=sx)
    lines, x = [[]], 0
    for w, k in words:
        ww = width(w, size, sx=sx)
        if lines[-1] and x + ww > maxw:
            lines.append([])
            x = 0
        lines[-1].append((w, k, x))
        x += ww + gap
    return lines


def thin_ring(c, x, y, r, o=.5, w=8, secs=90, seed=3):
    """the single broken circle a screen may have"""
    return ring(c, x, y, r, "#f2f2ef", o, secs, seed, w)
