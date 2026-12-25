"""Outline lettering: small caps, tight tracking, horizontal stretch, projective (fan) warp. Needs fontTools only."""
import functools, pathlib
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.basePen import BasePen
FONTS = pathlib.Path(__file__).resolve().parent.parent / 'fonts'
FILES = dict(gloock='gloock__Gloock-Regular.ttf', abril='abrilfatface__AbrilFatface-Regular.ttf', noto='notoserif__NotoSerif_wdth-wght.ttf')
@functools.lru_cache(None)
def font(name):
    f = TTFont(FONTS / FILES[name])
    if name == 'noto':
        cache = FONTS / '_noto_cond.ttf'
        if not cache.exists(): instantiateVariableFont(f, {'wdth': 62.5, 'wght': 560}).save(cache)
        f = TTFont(cache)
    return f, f.getGlyphSet(), f.getBestCmap(), f['head'].unitsPerEm
def glyph_cmds(name, ch):
    f, gs, cm, upm = font(name); pen = DecomposingRecordingPen(gs); gs[cm[ord(ch)]].draw(pen); return pen.value, gs[cm[ord(ch)]].width, upm
def layout(text, name='gloock', size=100, sx=1.0, small=None, track=0.0, kern=None):
    """Return ([(cmd, pts)...] in y-down px with baseline 0, width). small = scale of lowercase letters drawn as caps."""
    x, out, prev = 0.0, [], ''
    for ch in text:
        c, s = (ch.upper(), size*small) if small and (ch.islower() or ch=='@') else (ch, size)
        cmds, adv, upm = glyph_cmds(name, c); k = s/upm; x += ((kern or {}).get(prev+c, 0))*size
        for op, pts in cmds:
            P = []
            for p in pts: P.append(None if p is None else (x + p[0]*k*sx, -p[1]*k))
            out.append((op, P))
        x += adv*k*sx + track*size; prev = c
    return out, x - track*size
def to_curves(cmds):
    """Normalise to M / L / C / Z with cubic segments."""
    cur = start = None
    for op, P in cmds:
        if op == 'moveTo': cur = start = P[0]; yield 'M', [cur]
        elif op == 'lineTo': yield 'L', [cur, P[0]]; cur = P[0]
        elif op == 'curveTo': yield 'C', [cur, *P]; cur = P[-1]
        elif op == 'qCurveTo':
            pts = list(P)
            if pts[-1] is None:
                pts = pts[:-1]; s = ((pts[-1][0]+pts[0][0])/2, (pts[-1][1]+pts[0][1])/2); cur = start = s; yield 'M', [s]; pts.append(s)
            off = pts[:-1]; end = pts[-1]
            for i, q in enumerate(off):
                e = end if i == len(off)-1 else ((q[0]+off[i+1][0])/2, (q[1]+off[i+1][1])/2)
                yield 'C', [cur, (cur[0]+2/3*(q[0]-cur[0]), cur[1]+2/3*(q[1]-cur[1])), (e[0]+2/3*(q[0]-e[0]), e[1]+2/3*(q[1]-e[1])), e]; cur = e
        elif op in ('closePath', 'endPath'): yield 'Z', []
def split(c, n):
    a, b, d, e = c; out = []
    def at(t):
        u = 1-t; return tuple(u*u*u*a[i]+3*u*u*t*b[i]+3*u*t*t*d[i]+t*t*t*e[i] for i in (0, 1)), tuple(3*(u*u*(b[i]-a[i])+2*u*t*(d[i]-b[i])+t*t*(e[i]-d[i])) for i in (0, 1))
    p0, v0 = at(0)
    for k in range(1, n+1):
        p1, v1 = at(k/n); h = 1/(3*n); out.append([p0, (p0[0]+v0[0]*h, p0[1]+v0[1]*h), (p1[0]-v1[0]*h, p1[1]-v1[1]*h), p1]); p0, v0 = p1, v1
    return out
def homography(w, top, bot, quad):
    """Map rect x:0..w, y:top..bot to quad (TL,TR,BR,BL)."""
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = quad; dx1, dx2, dx3 = x1-x2, x3-x2, x0-x1+x2-x3; dy1, dy2, dy3 = y1-y2, y3-y2, y0-y1+y2-y3
    den = dx1*dy2-dx2*dy1; g = (dx3*dy2-dx2*dy3)/den; h = (dx1*dy3-dx3*dy1)/den; a, b, c = x1-x0+g*x1, x3-x0+h*x3, x0; d, e, f = y1-y0+g*y1, y3-y0+h*y3, y0
    def F(p):
        u, v = p[0]/w, (p[1]-top)/(bot-top); z = g*u+h*v+1; return ((a*u+b*v+c)/z, (d*u+e*v+f)/z)
    return F
def path(cmds, F=lambda p: p, n=1, nd=1):
    r = lambda v: f"{round(v, nd):g}"; o = []
    for op, P in to_curves(cmds):
        if op == 'M': p = F(P[0]); o.append(f"M{r(p[0])} {r(p[1])}")
        elif op == 'L': p = F(P[1]); o.append(f"L{r(p[0])} {r(p[1])}")
        elif op == 'C':
            for s in (split(P, n) if n > 1 else [P]): q = [F(p) for p in s]; o.append('C' + ' '.join(f"{r(p[0])} {r(p[1])}" for p in q[1:]))
        else: o.append('Z')
    return ''.join(o)
def fan(text, quad, small=.74, sx=1.6, track=-.03, name='gloock', kern=None):
    c, w = layout(text, name, 100, sx, small, track, kern); f = font(name)[0]; cap = f['OS/2'].sCapHeight or 700; cap = cap/font(name)[3]*100
    return path(c, homography(w, -cap, 0, quad), 2)
def line(text, x, y, size, name='noto', sx=1.0, small=None, track=0.0, anchor='start', kern=None, F=None):
    c, w = layout(text, name, size, sx, small, track, kern); dx = x - (w if anchor == 'end' else w/2 if anchor == 'middle' else 0)
    return path(c, (lambda p: F((p[0]+dx, p[1]+y))) if F else (lambda p: (p[0]+dx, p[1]+y))), w
def plate(x, y, w, h, seed=1, skew=.18, rag=9, rows=None):
    """Dry-brush label: union of bristle rows with ragged ends."""
    import random; R = random.Random(seed); n = rows or max(6, round(h/2.6)); L = []; Rr = []; a = R.random()*rag; b = R.random()*rag
    for i in range(n+1):
        t = i/n; a = max(0, min(rag, a+(R.random()-.5)*rag*1.1)); b = max(0, min(rag, b+(R.random()-.5)*rag*1.1)); yy = y+h*t; s = (1-t)*h*skew
        L.append((x+s+a*(1.0 if R.random() > .25 else 0), yy)); Rr.append((x+w+s-b*(1.0 if R.random() > .25 else 0), yy))
    pts = L[:1]
    for p, q in zip(Rr, Rr[1:]): pts += [p, (p[0], q[1])]
    for p, q in zip(L[::-1], L[::-1][1:]): pts += [p, (p[0], q[1])]
    return 'M' + 'L'.join(f"{px:.1f} {py:.1f}" for px, py in pts) + 'Z'
if __name__ == '__main__':
    print(font('gloock')[0]['OS/2'].sCapHeight, font('gloock')[3], len(fan('Kaiser Kim', [(0,0),(100,0),(100,50),(0,50)])))
