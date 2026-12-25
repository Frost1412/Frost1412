"""Royal Calendar: a thin white grid, paint only on the days that were worked, one cursor that reads them out on the paper sheet.

All numbers come from live.json, which .github/scripts/update_stats.py writes.
"""
from common import *
import calendar as months
import datetime

INK, ROSE = C["ink"], "#ff5b78"
LIVE = json.loads((HERE / "live.json").read_text(encoding="utf-8"))
TODAY = datetime.date.fromisoformat(LIVE["today"])
WORK = {datetime.date.fromisoformat(d): n for d, n in LIVE["days"].items()}      # only the days with contributions
STAT = [("Public repositories", LIVE["repositories"]), ("Repository stars", LIVE["stars"]), ("Followers", LIVE["followers"]), ("Contributions (year)", LIVE["contributions"]), ("Current streak (days)", LIVE["streak"]), ("Longest streak (days)", LIVE["longest_streak"])]
TONGUES = [(n, v, k) for (n, v), k in zip(LIVE["languages"], (YELLOW, C["skill"], C["mp"], C["party"]))]
WEEK = ["Flamesday", "Watersday", "Arboursday", "Metalsday", "Idlesday"]
SPAN = [divmod(TODAY.year * 12 + TODAY.month - 12 + i, 12) for i in range(12)]
SPAN = [(y, m + 1) for y, m in SPAN]                             # the last twelve months, this one included
MON = [sum(n for d, n in WORK.items() if (d.year, d.month) == q) for q in SPAN]
FILL = ["", "#a5a400", "#a5a400", "#80830c", "#bcc116"]          # few: a short stroke; more: a longer one; many: the whole cell, then the bright one
PART = [0, .25, .41, 1, 1]
HC, HS, TT = 634, 176, 28.0
FEW = 4                                                          # a month with fewer active days still looks blank


def abbr(m):
    return months.month_abbr[m].upper()


def on_show():
    """the month in the grid: this one, or the last lively one while this one has hardly begun"""
    return next((q for q in SPAN[::-1] if sum((d.year, d.month) == q for d in WORK) >= FEW), SPAN[-1])


def brief(v):
    """a number short enough to stand on a bar"""
    return str(v) if v < 1000 else f"{v / 1000:.1f}k" if v < 10000 else f"{v // 1000}k"


def level(n, mx):
    return 0 if n == 0 else 1 + min(3, int(math.log(n + 1) / math.log(mx + 1) * 4 - .001))


def heat(R, x, y, w, h, f):
    """a stroke pulled from the left edge of the cell; its dry end never reaches the numeral unless it fills the cell"""
    if f == 1:
        return f"M{fmt(x)} {fmt(y)}H{fmt(x + w)}V{fmt(y + h)}H{fmt(x)}Z"
    n, e, P = 22, 0, [(x, y + 1)]                              # bristles: the end wanders, single hairs run further
    for i in range(n):
        e = max(-4, min(4, e + R.uniform(-2.4, 2.4)))
        X = x + w * f + e + (R.uniform(3, 8) if R.random() < .2 else -R.uniform(2, 6) if R.random() < .2 else 0)
        P += [(X, y + 1 + (h - 2) * i / n), (X, y + 1 + (h - 2) * (i + 1) / n)]
    P.append((x, y + h - 1))
    return "M" + "L".join(f"{fmt(a)} {fmt(b)}" for a, b in P) + "Z"


def calendar():
    year, month = on_show()
    size = months.monthrange(year, month)[1]
    DAY = {d.day: n for d, n in WORK.items() if (d.year, d.month) == (year, month)}
    days = sorted(DAY)
    now = TODAY.day if (year, month) == (TODAY.year, TODAY.month) else 0      # 0: today is not in this grid
    rest = now or (days[-1] if days else 1)                    # the date on the paper while the cursor is away
    peak = max(days, key=DAY.get, default=0)
    mx = max(8, DAY.get(peak, 0))                              # in a quiet month one single commit is not a peak

    H = HC
    S = Scene("calendar", H, "cal", 0, T=TT)
    c, R = S.clk, random.Random(12)
    c.fps = 12
    gx, gy, cw, ch = 24, 214, 120, 57
    A0 = 2.6
    ST = (TT - 1.0 - A0) / max(1, len(days))
    slot = {d: (A0 + i * ST, A0 + (i + 1) * ST) for i, d in enumerate(days)}
    # weekday strip: white, black words
    S.add(f'<g class="{enter(c, .50, -60, 0, .2)}">{Dp("Royal Calendar", gx + 2, 174, 25, PALE, "gloock", .78, 0, sx=1.35)}{T(f"{abbr(month)} {year}", gx + 5 * cw - 4, 174, 27, PALE, "abril", 1.15, anchor="end")}</g>')
    S.add(f'<g class="{grow(c, .48, .26)}"><path d="{rough(gx - 4, 186, 5 * cw + 8, 25, 6, 0, 4)}" fill="#f1f3f2"/></g>')
    S.add(f'<g class="{enter(c, .60, -30, 0, .2)}">' + "".join(T(n, gx + i * cw + cw / 2, 205, 18.5, "#c2183c" if i == 4 else "#2b3033", "noto", 1.05, anchor="middle") for i, n in enumerate(WEEK)) + "</g>")
    # paint first, then the ruled grid, then the numerals
    paint, nums = "", ""
    dry_, wet_ = [""] * 7, [""] * 7                          # per week: white numerals before the paint lands, black ones after
    at = lambda r: .95 + r * .14
    for d in range(1, size + 1):
        r, k = divmod(d - 1, 5)
        x, y, n = gx + k * cw, gy + r * ch, DAY.get(d, 0)
        lv, today = 4 if d == peak else level(n, mx), d == now
        if n:
            t = at(r) + k * .03
            g = c.a([(0, "transform:scaleX(0)"), (t, "transform:scaleX(0)", "cubic-bezier(.1,.7,.3,1)"), (t + .22, "transform:scaleX(1)"), (TT - .5, "transform:scaleX(1)", "ease-in"), (TT - .36, "transform:scaleX(0)"), (TT, "transform:scaleX(0)")], box=True, origin="0% 50%")
            paint += f'<path class="{g}" d="{heat(R, x + 1, y + 1, cw - 2, ch - 2, PART[lv])}" fill="{FILL[lv]}"/>'
        num = lambda q: T(str(d), x + cw - 9, y + 40, 37, q, "abril", 1.1, None, -.04, "end")
        col = ROSE if k == 4 else PALE if n or today else "#8d9b9c"
        if n:
            if lv >= 3:                                        # the paint fills this cell: swap the numeral when it lands
                dry_[r] += num(col)
                wet_[r] += num(INK)
            else:
                nums += num(col)
            wet_[r] += T(f"×{n}", x + 9, y + ch - 9, 18.5, INK, "noto", 1.08)
        else:
            nums += num(col)
        if d == peak and not today:
            wet_[r] += f'<circle cx="{x + 15}" cy="{y + 16}" r="4.4" fill="{C["idle"]}"/>{T("PEAK", x + 24, y + 22, 16.5, INK, "noto", 1.05)}'
        if today:
            nums += f'<path d="{rough(x + 7, y + 8, 56, 19, 3, 0, 3)}" fill="#fbfbfa"/>{T("TODAY", x + 12, y + 23, 16, INK, "noto", 1.02)}'
    S.add(f'<g class="{enter(c, .52, 0, 0, .2)}">{paint}</g>')
    full, tail = divmod(size, 5)                               # whole weeks, then the days left over in the last row
    grid = "".join(f"M{gx} {gy + r * ch}H{gx + 5 * cw}" for r in range(full + 1)) + (f"M{gx} {gy + (full + 1) * ch}H{gx + tail * cw}" if tail else "") + "".join(f"M{gx + k * cw} {gy}V{gy + (full + (0 < tail >= k)) * ch}" for k in range(6))
    S.add(f'<g class="{grow(c, .50, .3)}"><path d="{grid}" fill="none" stroke="#f3f5f4" stroke-width="1.6" opacity=".62"/></g>')
    for r in range(7):
        if wet_[r]:
            nums += f'<g class="{c.show([(0, at(r) + .2), (TT - .43, TT)])}" opacity="0">{dry_[r]}</g><g class="{c.show([(at(r) + .2, TT - .43)])}">{wet_[r]}</g>'
    S.add(f'<g class="{enter(c, .62, -30, 0, .2)}">{nums}</g>')
    if now:
        td, tk = divmod(now - 1, 5)
        S.add(f'<g class="{enter(c, .74, 0, 0, .2, sc=1.3)}"><path d="M{gx + tk * cw} {gy + td * ch}h{cw}v{ch}h{-cw}Z" fill="none" stroke="#fbfbfa" stroke-width="4"/></g>')
    # legend under the grid, beside day 31 when there is one
    x, y = gx + (cw + 22 if size == 31 else 2), gy + 6 * ch + 14
    lg, X = T("Less", x, y + 21, 19, DIM, "noto", 1.05), x + 46
    for q in range(5):
        lg += (f'<path d="{heat(R, X, y, 40, 28, PART[q])}" fill="{FILL[q]}"/>' if q else "") + f'<path d="M{X} {y}h40v28h-40Z" fill="none" stroke="#f3f5f4" stroke-width="1.4" stroke-opacity=".7"/>'
        X += 48
    S.add(f'<g class="{enter(c, .8, 0, 20, .2)}">{lg}{T("More", X + 4, y + 21, 19, DIM, "noto", 1.05)}</g>')
    # the one cursor of this section
    if days:
        st, p = [(0, "opacity:0;transform:translate(0px,0px)", "step-end")], ""
        for d in days:
            r, k = divmod(d - 1, 5)
            a, b = slot[d]
            p = f"transform:translate({k * cw}px,{r * ch}px)"
            st += [(a, "opacity:1;" + p), (b - .10, "opacity:1;" + p, "cubic-bezier(.2,.9,.3,1)")]
        st += [(TT - .98, "opacity:0;" + p)]
        x0, y0, x1, y1 = gx - 2, gy - 2, gx + cw + 2, gy + ch + 2
        bk = lambda x, y, sx, sy: f"M{x} {y + sy * 18}V{y}H{x + sx * 24}"
        S.add(f'<g class="{c.a(st)}" opacity="0"><path d="{bk(x0, y0, 1, 1)}{bk(x1, y0, -1, 1)}{bk(x0, y1, 1, -1)}{bk(x1, y1, -1, -1)}" fill="none" stroke="#fbfbfa" stroke-width="6"/></g>')
    # paper sheet, mostly blank, as in the game
    px, rx = 676, 980
    art = f'<image x="{px - 26}" y="104" width="{1000 - px + 40}" height="{H - 96}" preserveAspectRatio="none" href="{tex("paper", (40, 0, 420, 560), 340, 50)}"/>'
    S.add(paintin(S, "pp", art, px - 26, 104, 364, H - 96, .44, 46))
    S.add(f'<g class="{enter(c, .40, 0, 0, .2)}">{ragline(px - 26, 100, px - 26, H + 10, 3.4, 8)}</g>')
    pc = lambda t, s: f'<g class="{enter(c, t, 26, 0, .18)}">{s}</g>'
    dig = lambda v: width(f"{v:02d}", 72, "abril", 1.0, track=-.04)
    wsize = {w: fit(w, 122, 21, "gloock", small=.78, track=0, sx=1.2) for w in WEEK}
    left = {d: 303 - width(WEEK[(d - 1) % 5], wsize[WEEK[(d - 1) % 5]], "gloock", 1.2, .78, 0) for d in days + [rest]}
    # digits differ in width (12 is narrow, 02 is not): first the gap before the slash gives way, then the size
    gap = max(3, min(11.5, *(q - dig(month) - 22 - dig(d) for d, q in left.items())))
    small = min(1, *(q / (dig(month) + gap + 22 + dig(d)) for d, q in left.items()))
    z, sl = 72 * small, px - 3 + (dig(month) + gap) * small
    S.add(pc(.70, f'{Dp("Campaign Date", px, 134, 20, "#53585b", "gloock", .8, 0, sx=1.3)}{T(f"{month:02d}", px - 3, 209, z, INK, "abril", 1.0, None, -.04)}<path d="M{fmt(sl)} 213L{fmt(sl + 21 * small)} {fmt(213 - 62 * small)}" stroke="{INK}" stroke-width="3.6"/>'))
    base = c.a([(0, "opacity:1", "step-end"), (A0, "opacity:0", "step-end"), (TT - .98, "opacity:1", "step-end")]) if days else ""

    def read(d, cls, op):
        wd, n = WEEK[(d - 1) % 5], DAY.get(d, 0)
        return (f'<g class="{cls}"{op}>{T(f"{d:02d}", sl + 22 * small, 209, z, INK, "abril", 1.0, None, -.04)}{Dp(wd, rx, 184, wsize[wd], INK if wd != "Idlesday" else "#b3163a", "gloock", .78, 0, "end", sx=1.2)}{T(datetime.date(year, month, d).strftime("%A"), rx, 208, 19.5, "#53585b", "noto", 1.05, anchor="end")}'
                f'<path d="{rough(px - 6, 226, rx - px + 14, 34, d, .06, 7)}" fill="{INK}"/>{T(str(n), px + 8, 253, 28, PALE, "abril", 1.14, None, -.02)}{T("contribution" if n == 1 else "contributions", rx - 8, 250, 19.5, "#d5dbda", "noto", 1.05, anchor="end")}</g>')
    S.add(pc(.76, read(rest, base, "") + "".join(read(d, c.show([slot[d]]), ' opacity="0"') for d in days)))
    S.add(pc(.84, f'{T("12-Month Momentum (log scale)", px, 296, 19.5, "#3b3f43", "noto", 1.05)}'))
    top = max(MON)
    by, bh, mm = 414, 92, math.log(max(1, top) + 1)
    for i, v in enumerate(MON):
        x, h, best = px + 2 + i * 25.4, max(2.4, bh * math.log(v + 1) / mm), v == top > 0
        S.add(f'<path class="{grow(c, .95 + i * .04, .22, "Y", "50% 100%")}" d="{rough(x, by - h, 17, h, i + 3, 0, 2)}" fill="{INK if best else "#4d5414" if v else "#a9adac"}"/>')
        S.add(pc(.95 + i * .02, T(abbr(SPAN[i][1])[0], x + 8.5, by + 20, 16.5, INK if v else "#74797b", "noto", 1.08, anchor="middle") + (T(brief(v), x + (8.5 if i != 11 else 17), by - h - 6, fit(brief(v), 23.5, 17, sx=1.05), INK, "noto", 1.05, anchor="middle" if i != 11 else "end") if v else "")))
    S.add(pc(1.0, ragline(px, by + 1, rx, by + 1, 2, 33, INK)))
    best = max(sorted(WORK), key=WORK.get, default=TODAY)
    crest = abbr(SPAN[MON.index(top)][1])
    for i, (a, b, e) in enumerate((("Active", f"{len(WORK)}d", ""), ("Peak Month", str(top), crest), ("Best Day", str(WORK.get(best, 0)), f"{best:%m-%d}"))):
        y = 486 + i * 52
        tag = width(e, 20, sx=1.05) + 12 if e else 0
        big = fit(b, rx - px - width(a, 21.5, "gloock", 1.24, .78, 0) - tag - 14, 40, "abril", sx=1.12, track=-.02)
        w = width(b, big, "abril", 1.12, track=-.02)
        S.add(pc(1.0 + i * .06, f'{Dp(a, px, y, 21.5, INK, "gloock", .78, 0, sx=1.24)}{T(b, rx, y + 3, big, INK, "abril", 1.12, None, -.02, "end")}{T(e, rx - w - 12, y, 20, "#53585b", "noto", 1.05, anchor="end") if e else ""}' + (ragline(px, y + 15, rx, y + 15, 1.6, i + 71, "#8b9091") if i < 2 else "")))
    heading(S, "CALENDAR", 13, "GitHub activity", 280)
    S.save(f"Calendar, GitHub activity. Royal Calendar, {months.month_name[month]} {year}: contributions per day" + (f", peak {DAY[peak]} on day {peak}" if peak else "") + f". Active {len(WORK)} days in the last year, peak month {crest} with {top}.")


def stats():
    H = HS
    S = Scene("stats", H, "cal", HC, T=TT, t0=.2)
    c = S.clk
    S.add(f'<g class="{grow(c, .5, .3)}">{ragline(0, 1.5, 1000, 1.5, 2.6, 4)}</g>')
    S.add(f'<g class="{enter(c, .54, -50, 0)}">{Dp("Election Ranking · Frost1412", 24, 31, 22, PALE, "gloock", .78, 0, sx=1.35)}</g>')
    w = 952 / 6
    for i, (n, v) in enumerate(STAT):
        x = 24 + i * w
        S.add(f'<g class="{enter(c, .60 + i * .05, 0, 30, .2)}">{T(str(v), x, 86, fit(str(v), w - 14, 54, "abril", sx=1.16, track=-.03), PALE, "abril", 1.16, None, -.03)}{T(n, x + 1, 107, fit(n, w - 14, 18.5, sx=1.02), DIM, "noto", 1.02)}</g>')
    S.add(f'<g class="{enter(c, .72, -50, 0)}">{Dp("Dominant Tongues", 24, 142, 22, PALE, "gloock", .78, 0, sx=1.35)}</g>')
    words = sum(width(f"{n}{v}%", 20.5, sx=1.05) for n, v, _ in TONGUES)
    z, X, o = 20.5 * min(1, (700 - 55 * len(TONGUES)) / max(1, words)), 976, ""      # long names: smaller letters, never a cut
    for n, v, col in reversed(TONGUES):
        q = T(f"{v}%", X, 142, z, PALE, "noto", 1.05, anchor="end")
        X -= width(f"{v}%", z, sx=1.05) + 7
        q += T(n, X, 142, z, DIM, "noto", 1.05, anchor="end")
        X -= width(n, z, sx=1.05) + 22
        o += q + f'<path d="M{fmt(X)} 128h11l4 14h-11Z" fill="{col}"/>'
        X -= 26
    S.add(f'<g class="{enter(c, .76, 50, 0)}">{o}</g>')
    X, y, h, sk, segs = 24, 152, 10, 5, ""
    for n, v, col in TONGUES:
        q = 947 * v / sum(t[1] for t in TONGUES)
        segs += f'<path d="M{fmt(X)} {y}H{fmt(X + q - 3)}l{sk} {h}H{fmt(X + sk)}Z" fill="{col}"/>'
        X += q
    S.add(f'<g class="{grow(c, .8, .5)}">{segs}</g>')
    S.save("Election ranking of Frost1412: " + ", ".join(f"{n} {v}" for n, v in STAT) + ". Dominant tongues: " + ", ".join(f"{n} {v}%" for n, v, _ in TONGUES))


if __name__ == "__main__":
    for a in sys.argv[1:] or ["calendar", "stats"]:
        globals()[a]()
