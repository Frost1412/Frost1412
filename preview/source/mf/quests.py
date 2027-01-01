"""Quest Log as the game shows it: a list with one cursor. Every project stays complete and visible; only the chosen one moves."""
from common import *

ROM = ["I", "II", "III", "IV", "V"]
SAG = "M-9 9L9 -9M0 -9H9V0M-7 0L0 7"
Q = [("rinascita", "New Flagship", "RE.RINASCITA", "Pixel-art god sandbox on the web — sculpt fbm2D worlds, guide civilizations & diplomacy, or unleash Meteor & Lightning.", "github.com/Frost1412/Re.Rinascita", [("4", "civilizations"), ("fbm2D", "world engine"), ("LIVE", "GitHub Pages")], ["JavaScript", "HTML5 Canvas", "World AI", "GitHub Pages"]),
     ("lecce", "Main Quest", "LEGACY IN LECCE", "CODEX REGIA — local-first Royal Studiolo built for Master's studies at the University of Salento (Lecce).", "github.com/Frost1412/Legacy_In_Lecce", [("Flask", "local engine"), ("LaTeX", "MathJax notes"), ("Gemini", "study quizzes")], ["Python", "Flask", "JavaScript", "MathJax", "Gemini API"]),
     ("finance", "Main Quest", "FINANCE__SYNC", "Sổ Ký Sự is an offline-first Android spending journal with budgets, shared bills, and two-way Google Sheets sync.", "github.com/Frost1412/finance__sync", [("Offline", "local ledger"), ("EUR / VND", "multi-currency"), ("Sheets", "two-way sync")], ["Kotlin", "Compose", "Material 3", "Room", "Apps Script"]),
     ("nckh", "Research Trial", "NCKH 2026 · FITHANU", "VOX ANIMAE — Speech Emotion Recognition fine-tuned on Wav2Vec2 across 8 RAVDESS emotions with Streamlit demo.", "github.com/Frost1412/NCKH_2026_FITHANU", [("8", "emotions"), ("Wav2Vec2", "fine-tuned"), ("DEMO", "Streamlit")], ["PyTorch", "Transformers", "Librosa", "Streamlit"]),
     ("masterpets", "Game Dev & Design", "MASTERPETS", "HATCH & RESTORE — a co-op Roblox game: repair broken art with your pets, free giant bosses and wake up a living museum.", "roblox.com/games/131104003978193", [("140", "pets"), ("15", "artworks"), ("5", "halls"), ("5", "giant bosses")], ["Luau", "Roblox Studio", "Game Design", "EN / VI"])]
TT, HT, H = 33.1, 134, 190
SLOT = [(1.5, 7.6), (7.6, 13.7), (13.7, 19.8), (19.8, 25.9), (25.9, 32.3)]
PX, PW = 706, 270                                              # picture column


def pic(f, w, q=66, ratio=None):
    m = Image.open(f if isinstance(f, pathlib.Path) else HERE / f"src/{f}").convert("RGB")
    if ratio:                                                  # keep the middle of a wider picture
        cut = max(0, round((m.width - m.height * ratio) / 2))
        m = m.crop((cut, 0, m.width - cut, min(m.height, round(m.width / ratio)) if not cut else m.height))
    return webp(m.resize((w, round(w / ratio if ratio else m.height * w / m.width)), Image.LANCZOS), q)


def frame(S, href, x, y, w, h, A, B, more=()):
    """a picture with a hairline; it stays in the shade until its row is chosen; `more` = pictures that follow it"""
    c = S.clk
    lit = c.a([(0, "opacity:.46"), (A, "opacity:.46", "ease-out"), (A + .3, "opacity:0"), (B - .1, "opacity:0", "ease-in"), (B + .2, "opacity:.46"), (TT, "opacity:.46")] if B + .2 < TT else [(0, "opacity:.46"), (A, "opacity:.46", "ease-out"), (A + .3, "opacity:0"), (TT, "opacity:0")])
    box = f'x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}"'
    rest = "".join(f'<image class="{c.a([(0, "opacity:0"), (t, "opacity:0", "ease-in-out"), (t + .35, "opacity:1"), (B + .25, "opacity:1"), (B + .4, "opacity:0"), (TT, "opacity:0")])}" opacity="0" {box} href="{m}"/>'
                   for m, t in zip(more, (A + 2.1, A + 4.2)))
    return f'<image {box} href="{href}"/>{rest}<rect class="{lit}" {box} fill="#0b1417" opacity="0"/><rect {box} fill="none" stroke="#fbfbfa" stroke-width="2"/>'


def title():
    S = Scene("title-quests", HT, "quests", 0, T=TT)
    heading(S, "QUEST LOG", 5, "Projects · Bounty I – V", 330)
    S.save("Quest Log, projects: bounty I to V")


def art_rinascita(S, A, B):
    c, h = S.clk, PW * 311 / 640
    y = 14
    o = paintin(S, "ar", frame(S, pic("rinascita.jpg", 600, 72, 640 / 311), PX, y, PW, h, A, B), PX - 14, y - 12, PW + 28, h + 26, .50, 46)
    S.defs += f'<clipPath id="fx"><path d="M{PX} {y}H{PX + PW}V{fmt(y + h)}H{PX}Z"/></clipPath>'
    mt = ""
    for x, yy, s, d in ((820, 34, .62, A + .9), (930, 22, .46, A + 2.5), (770, 30, .52, A + 4.1)):      # Meteor & Lightning, only while chosen
        cl = c.a([(0, "opacity:0;transform:translate(150px,-150px)"), (d, "opacity:0;transform:translate(150px,-150px)", "cubic-bezier(.5,0,.9,.6)"), (d + .08, "opacity:1;transform:translate(110px,-110px)", "cubic-bezier(.4,.1,.9,.7)"), (d + .5, "opacity:1;transform:translate(-110px,110px)", "ease-out"), (d + .62, "opacity:0;transform:translate(-120px,120px)"), (TT, "opacity:0;transform:translate(-120px,120px)")])
        mt += f'<g transform="translate({x} {yy + 50}) scale({s})"><g class="{cl}" opacity="0"><path d="M0 0L120 -104L132 -132L104 -122Z" fill="#ffd84a" opacity=".9"/><path d="M-4 4L92 -78L104 -104L74 -88Z" fill="#fff"/><path d="M-22 18L-14 -8L6 -14L16 2L4 20Z" fill="#ec533d" stroke="#fff" stroke-width="3"/></g></g>'
    b = A + 3.3
    bolt = c.a([(0, "opacity:0", "step-end"), (b, "opacity:1", "step-end"), (b + .08, "opacity:0", "step-end"), (b + .15, "opacity:1", "step-end"), (b + .32, "opacity:0", "step-end")])
    return o + f'<g clip-path="url(#fx)">{mt}<path class="{bolt}" opacity="0" d="M690 -10L640 118L682 112L628 244L742 88L698 94L752 -10Z" transform="translate(560 6) scale(.46 .62)" fill="#fff" stroke="#ffd84a" stroke-width="7"/></g>'


def art_lecce(S, A, B):
    h, y = PW * 256 / 494, 14
    return paintin(S, "ar", frame(S, pic(REPO / "images/legacy-preview.jpg", 600, 70), PX, y, PW, h, A, B), PX - 14, y - 12, PW + 28, h + 26, .50, 46)


def art_finance(S, A, B):
    c, h, cx, cy = S.clk, 137, 846, 82
    turn = c.a([(0, "transform:rotate(0deg)"), (A, "transform:rotate(0deg)", "steps(134)"), (A + 5.6, "transform:rotate(-720deg)"), (TT, "transform:rotate(-720deg)")], origin=f"{cx}px {cy}px")
    half = lambda q: f'<g transform="rotate({q} {cx} {cy})"><path d="{ringseg(cx, cy, 25, 5, ((14, 146),), 4)}"/><path d="M{cx + 25 - 9} {cy + 9}H{cx + 25 + 9}L{cx + 25} {cy - 7}Z"/></g>'
    a = frame(S, pic("project-finance-sync-v2_0.png", 260, 74), 706, 14, 102.2, h, A, B)
    b = frame(S, pic("project-finance-sync-v2_1.png", 220, 74), 901.3, 14, 74.7, h, A, B)
    return (paintin(S, "ar", a + b, 694, 4, 290, h + 24, .50, 46)
            + f'<g class="{enter(c, .70, 0, 0, .2, sc=.3)}"><g transform="translate(9 0)"><g class="{turn}" fill="{YELLOW}">{half(0)}{half(180)}</g></g></g>')


def art_nckh(S, A, B):
    c, WY = S.clk, 98
    R, lev, bars = random.Random(8), [.35, 1, .55, .8, .3, .95, .6, .42], ""
    for k in range(4):
        c.css.append(f"@keyframes w{k}{{" + "".join(f"{fmt(j * 12.5)}%{{transform:scaleY({fmt(lev[(j * 3 + k * 5) % 8], 2)})}}" for j in range(8)) + f"100%{{transform:scaleY({fmt(lev[(k * 5) % 8], 2)})}}}}.w{k}{{animation:w{k} 1.3333s steps(4) infinite;transform-origin:0px {WY}px}}")
    for j in range(11):                                        # the voice: brush bars that leave the mouth
        x, hh = 826 - j * 13.4, (13 + 26 * abs(math.sin(j * .9 + .5)) * (1 - .045 * j)) * (.45 + min(.55, j * .2))
        bars += f'<path class="w{j % 4}" d="{rough(x, WY - hh, 7, 2 * hh, j + 90, 0, 2)}" fill="{YELLOW if j % 3 == 0 else "#fbfbfa"}"/>'
    voice = c.a([(0, "transform:scaleX(0)"), (A + .3, "transform:scaleX(0)", EASE), (A + .8, "transform:scaleX(1)"), (B - .2, "transform:scaleX(1)", "ease-in"), (B, "transform:scaleX(0)"), (TT, "transform:scaleX(0)")], origin="834px 0px")
    href, (iw, ih, ip) = cutout("back", 560, None, False, 5, 74)
    k = 262 / 560
    art = f'<image x="{fmt(1010 - iw * k + ip * k)}" y="{fmt(6 - ip * k)}" width="{fmt(iw * k)}" height="{fmt(ih * k)}" href="{href}"/>'
    return f'<g class="{voice}">{bars}</g>' + paintin(S, "ar", art, 800, 0, 210, H + 4, .50, 46)


def art_masterpets(S, A, B):
    r, y = 1.85, 11                                            # the three store pictures of the game, one after the other while chosen
    a, *more = (pic(f"masterpets_{j}.jpg", 540, 66, r) for j in range(3))
    return paintin(S, "ar", frame(S, a, PX, y, PW, PW / r, A, B, more), PX - 14, y - 12, PW + 28, PW / r + 26, .50, 46)


ART = dict(rinascita=art_rinascita, lecce=art_lecce, finance=art_finance, nckh=art_nckh, masterpets=art_masterpets)


def row(i):
    key, kind, name, text, url, M, tags = Q[i]
    A, B = SLOT[i]
    S = Scene(f"quest-{key}", H, "quests", HT + i * H, T=TT, t0=.10 + .06 * (i + 1))
    c = S.clk
    on, op = c.show([(A + .05, B)]), int(i == 0)
    S.add(ragline(690 - i * 3, -4, 687 - i * 3, H + 4, 3.0, 8 + i))
    # title line: white letters on the ground, black ones on the yellow stroke while chosen
    kw = width(kind, 19, "gloock", 1.2, .8, 0)
    sz = fit(name, (640 if i else 616) - kw - 26 - 98, 46, "abril", sx=1.24, track=-.02)
    rz = fit(ROM[i], 50, 44, "abril", sx=1.1, track=-.02)
    line = lambda f, g: (T(ROM[i], 30, 55, rz, f, "abril", 1.1, None, -.02) + T(name, 98, 55, sz, f, "abril", 1.24, None, -.02)
                         + Dp(kind, 640 if i else 616, 53, 19, g, "gloock", .8, 0, "end", sx=1.2)
                         + (f'<path d="{SAG}" transform="translate(634 46) scale(.82)" fill="none" stroke="{g}" stroke-width="2.6"/>' if i == 0 else ""))
    S.add(f'<g class="{on}" opacity="{op}">{sweepband(c, A, -26, 9, .74, .88, YELLOW, out=B)}</g>')
    S.add(f'<g class="{enter(c, .50 + i * .05, -70, 0, .2)}">{line(PALE, DIM)}<g class="{on}" opacity="{op}">{line(C["ink"], C["ink"])}</g></g>')
    L = wrap(text, 570, 21.4)
    assert len(L) == 2, (key, len(L))
    body = "".join(T(l, 98, 90 + j * 27, 21.4, SOFT) for j, l in enumerate(L))
    vz, lz, x, o = 19.4, 18.4, 98, ""                          # quiet text: the only display type in a row is its name
    for v, l in M:
        o += T(v, x, 151, vz, "#ffffff", "noto", 1.06)
        x += width(v, vz, sx=1.06) + 7
        o += T(l, x, 151, lz, DIM, "noto", 1.0)
        x += width(l, lz) + 24
    assert x - 24 < 678, (key, x)
    S.add(f'<g class="{enter(c, .60 + i * .05, -40, 0, .2)}">{body}{o}{T(" · ".join(tags), 98, 176, 18.4, DIM, "noto", 1.0)}</g>')
    S.add(ART[key](S, A, B))
    arrow = "M0 0L9 -9M2 -9H9V-2"
    uw = width(url, 16.6, sx=1.0)
    S.add(f'<g class="{enter(c, .74 + i * .05, 40, 0, .18)}">' + ("" if key != "nckh" else f'<path d="{rough(976 - uw - 30, 159, uw + 60, 24, 5, 0, 5)}" fill="{C["ink"]}" opacity=".86"/>')
          + f'{T(url, 976, 176, 16.6, SOFT, "noto", 1.0, anchor="end")}<path d="{arrow}" transform="translate({fmt(976 - uw - 16)} 175)" fill="none" stroke="{YELLOW}" stroke-width="2.4"/></g>')
    if i < len(Q) - 1:
        S.add(ragline(24, H - 1.5, 976, H - 1.5, 2.0, i + 40))
    S.save(f'Bounty {ROM[i]}, {kind}: {name}. {text} {", ".join(f"{v} {l}" for v, l in M)}. {" · ".join(tags)}. {url}')


if __name__ == "__main__":
    a = sys.argv[1:] or ["title", "0", "1", "2", "3", "4"]
    for k in a:
        title() if k == "title" else row(int(k))
