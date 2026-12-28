"""Shared kit: lettering, one-clock timelines, boiling paint, wipes, cells, plates."""
import base64, functools, io, json, math, pathlib, random, re, sys
import numpy as np, cv2
from PIL import Image
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
HERE=pathlib.Path(__file__).resolve().parent; FD=HERE.parent/'fonts'; REPO=HERE.parents[2]; OUT=REPO/'images/metaphor'; TEX=HERE/'tex'; ART=HERE.parent/'concept/tex'
sys.path.append(str(HERE.parent/'tools'))
from lettering import to_curves, split, homography
FF=dict(gloock='gloock__Gloock-Regular',abril='abrilfatface__AbrilFatface-Regular',noto='notoserif__NotoSerif_wdth-wght',ultra='ultra__Ultra-Regular',gravitas='gravitasone__GravitasOne',goblin='goblinone__GoblinOne',bodoni='bodonimodasc__BodoniModaSC_opsz-wght')
AX=dict(noto=dict(wdth=62.5,wght=560),bodoni=dict(opsz=28,wght=800)); SX=dict(gloock=1.6,abril=1.55,ultra=1.12,gravitas=1.25,goblin=1.0,bodoni=1.55,noto=1.0)
C=dict(skill='#b74bbb',item='#d74293',equip='#f34556',party='#ec533d',follow='#f16f1c',quest='#d4aa01',cal='#a5a400',memo='#0e9361',ink='#07090c',white='#f7f7f5',paper='#d3d4d1',cell='#12282e',teal='#7ac4c4',idle='#d92a50',hp='#46a98a',mp='#6a86ea',lv='#c98a2b',grey='#8f9699',label='#4b4e52')
@functools.lru_cache(None)
def font(n):
    p=FD/(FF[n]+'.ttf'); f=TTFont(p)
    if n in AX:
        c=FD/f'_{n}_inst.ttf'
        if not c.exists(): instantiateVariableFont(f,AX[n]).save(c)
        f=TTFont(c)
    return f,f.getGlyphSet(),f.getBestCmap(),f['head'].unitsPerEm
@functools.lru_cache(None)
def glyph(n,ch):
    f,gs,cm,u=font(n)
    if ord(ch) not in cm: raise KeyError(f'{ch!r} missing in {n}')
    p=DecomposingRecordingPen(gs); gs[cm[ord(ch)]].draw(p); return p.value,gs[cm[ord(ch)]].width,u
@functools.lru_cache(None)
def caph(n):
    v=glyph(n,'H')[0]; return max(p[1] for _,P in v for p in P if p)/font(n)[3]
def lay(text,n='gloock',size=100,sx=None,small=None,track=0.0):
    """[(cmds, x0, x1, ch)], width. small: size of lower-case letters, drawn as capitals."""
    sx=SX[n] if sx is None else sx; x=0; o=[]
    for ch in text:
        c,s=(ch.upper(),size*small) if small and (ch.islower() or ch=='@') else (ch,size); cm,adv,u=glyph(n,c); k=s/u
        o.append(([(op,[None if p is None else (x+p[0]*k*sx,-p[1]*k) for p in P]) for op,P in cm],x,x+adv*k*sx,ch)); x+=adv*k*sx+track*size
    return o,x-track*size
def fmt(v,nd=1): s=f'{v:.{nd}f}'; s=s.rstrip('0').rstrip('.') if '.' in s else s; return '0' if s in('-0','') else s
def pth(cmds,F=lambda p:p,n=1,nd=1):
    o=[]; r=lambda p:f'{fmt(p[0],nd)} {fmt(p[1],nd)}'
    for op,P in to_curves(cmds):
        if op in 'ML': o.append(op+r(F(P[-1])))
        elif op=='C':
            for s in (split(P,n) if n>1 else [P]): o.append('C'+' '.join(r(F(p)) for p in s[1:]))
        else: o.append('Z')
    return ''.join(o)
def width(text,size,n='noto',sx=None,small=None,track=0): return lay(text,n,size,sx,small,track)[1]
GL={}                                   # glyphs used in the current file: id -> outline in 1/1000 em
def gid(n,ch):
    k=f'{list(FF).index(n)}_{ord(ch):x}'
    if k not in GL: cm,adv,u=glyph(n,ch); q=1000/u; GL[k]=pth([(op,[None if p is None else (p[0]*q,-p[1]*q) for p in P]) for op,P in cm],nd=0)
    return 'g'+k
def T(text,x,y,size,fill='#f7f7f5',n='noto',sx=None,small=None,track=0.0,anchor='start',extra='',slant=0,nd=1):
    """a run of text built from shared glyph outlines (<use>), so repeated words cost almost nothing"""
    sx=SX[n] if sx is None else sx; X=0; runs={}
    for ch in text:
        c,z=(ch.upper(),size*small) if small and (ch.islower() or ch=='@') else (ch,size); cm,adv,u=glyph(n,c)
        if ch!=' ': runs.setdefault(z,[]).append((gid(n,c),X))
        X+=adv/u*z*sx+track*size
    w=X-track*size; dx=x-(w if anchor=='end' else w/2 if anchor=='middle' else 0); o=''
    for z,G in runs.items(): kx,ky=z*sx/1000,z/1000; o+=f'<g transform="matrix({fmt(kx,5)} 0 {fmt(-slant*ky,5) if slant else 0} {fmt(ky,5)} {fmt(dx,1)} {fmt(y,1)})">'+''.join(f'<use href="#{g}"'+(f' x="{fmt(p/kx,0)}"' if p else '')+'/>' for g,p in G)+'</g>'
    return f'<g fill="{fill}"{extra}>{o}</g>'
def Dp(text,x,y,size,fill='#f7f7f5',n='gloock',small=.74,track=-.03,anchor='start',extra='',sx=None,slant=0): return T(text,x,y,size,fill,n,sx,small,track,anchor,extra,slant)
def fit(text,maxw,size,n='noto',**k):
    w=width(text,size,n,**k); return size if w<=maxw else size*maxw/w
def letters(text,quad,n='gloock',small=.74,track=-.03,sx=None):
    """[(path, centre x, centre y)] for one fan word, each letter separate so it can fly on its own."""
    L,w=lay(text,n,100,sx,small,track); F=homography(w,-caph(n)*100,0,quad); o=[]
    for c,x0,x1,ch in L:
        if ch==' ': continue
        d=pth(c,F,2); m=F(((x0+x1)/2,-caph(n)*50)); o.append((d,m[0],m[1]))
    return o
# ---------- one clock per file
class Clock:
    fps=24
    def __init__(s,T): s.T=T; s.css=[]; s.memo={}; s.stat=[]
    def pct(s,t): return fmt(max(0,min(100,t/s.T*100)),3)
    def a(s,stops,ease='linear',origin=None,box=False,delay=None):
        """stops [(second, css[, easing to the next stop])] -> class name"""
        S=sorted(stops,key=lambda q:q[0]); 
        if S[0][0]>0: S=[(0,)+tuple(S[0][1:2])]+S
        if S[-1][0]<s.T: S=S+[(s.T,S[-1][1])]
        body=''.join(f'{s.pct(q[0])}%{{{q[1]}{";animation-timing-function:"+q[2] if len(q)>2 and q[2] else ""}}}' for q in S); key=(body,ease,origin,box,delay)
        if key in s.memo: return s.memo[key]
        k=f'k{len(s.memo)}'; s.memo[key]=k; s.css.append(f'@keyframes {k}{{{body}}}.{k}{{animation:{k} {fmt(s.T,2)}s {ease} infinite{" "+fmt(delay,2)+"s" if delay else ""};{"transform-box:fill-box;" if box else ""}{"transform-origin:"+origin+";" if origin else ""}}}'); return k
    def once(s,stops,origin=None,box=False):
        S=sorted(stops,key=lambda q:q[0]); D=S[-1][0]; S=([(0,S[0][1])] if S[0][0]>0 else [])+S; body=''.join(f'{fmt(q[0]/D*100,3)}%{{{q[1]}{";animation-timing-function:"+q[2] if len(q)>2 and q[2] else ""}}}' for q in S); key=('once',body,D,origin,box)
        if key in s.memo: return s.memo[key]
        k=f'k{len(s.memo)}'; s.memo[key]=k; s.css.append(f'@keyframes {k}{{{body}}}.{k}{{animation:{k} {fmt(D,3)}s linear both;{"transform-box:fill-box;" if box else ""}{"transform-origin:"+origin+";" if origin else ""}}}'); return k
    def show(s,spans,css='opacity'):
        """hard on/off"""
        st=[(0,f'{css}:0','step-end')]; 
        for a,b in spans: st+= [(a,f'{css}:1','step-end'),(b,f'{css}:0','step-end')]
        d={}; 
        for q in st: d[round(q[0],4)]=q
        return s.a(list(d.values()))
    def free(s,name,body,rule):
        n24=lambda m,k:f'{fmt(round(float(m[1])*s.fps)/s.fps,4)}s steps({max(1,round(float(m[1])*s.fps*k))}) infinite'
        rule=re.sub(r'(\d*\.?\d+)s linear infinite',lambda m:n24(m,1),rule); rule=re.sub(r'(\d*\.?\d+)s ease-in-out infinite',lambda m:n24(m,.5),rule); s.css.append(f'@keyframes {name}{{{body}}}.{name}{{animation:{name} {rule}}}'); return name
BOIL='@keyframes bo{0%{visibility:visible}25%,100%{visibility:hidden}}.b0,.b1,.b2,.b3{animation:bo .5s step-end infinite}.b1{animation-delay:-.375s}.b2{animation-delay:-.25s}.b3{animation-delay:-.125s}'
BR=json.loads((HERE/'brush.json').read_text())
def boil(name,id=None,k=4,extra=''):
    """four drawings of one stroke shown in turn; give id once, then reuse with <use>"""
    P=BR[name]; k=min(k,len(P)); return ''.join(f'<path{f" id={chr(34)}{id}{i}{chr(34)}" if id else ""} class="b{i}"{" visibility=\"hidden\"" if i else ""} d="{P[i]}"{extra}/>' for i in range(k))
# ---------- pictures
def webp(im,q=60): b=io.BytesIO(); im.save(b,'WEBP',quality=q,method=6); return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
def tex(name,box=None,ow=None,q=58,fn=None):
    im=Image.open(TEX/f'{name}.webp').convert('RGB')
    if box: im=im.crop(tuple(int(v) for v in box))
    if ow: im=im.resize((ow,round(im.height*ow/im.width)),Image.LANCZOS)
    if fn: im=fn(im)
    return webp(im,q)
def file(p,q=None): p=pathlib.Path(p); return f'data:image/{p.suffix[1:].replace("jpg","jpeg")};base64,'+base64.b64encode(p.read_bytes()).decode()
def flat(cmds,F=lambda p:p,n=6):
    R=[];cur=[]
    for op,P in to_curves(cmds):
        if op=='M': cur=[F(P[0])]
        elif op=='L': cur.append(F(P[1]))
        elif op=='C': a,b,c,d=P; cur+=[F(tuple((1-t)**3*a[i]+3*(1-t)**2*t*b[i]+3*(1-t)*t*t*c[i]+t**3*d[i] for i in(0,1))) for t in (j/n for j in range(1,n+1))]
        else: R.append(cur); cur=[]
    return R
@functools.lru_cache(None)
def worn(text,quad,n='abril',small=None,track=-.045,sx=None,wear=1.0,seed=1,k=2.6,eps=.9):
    """a title with dry-brush wear cut into the outline itself, so no mask is needed at run time"""
    from paint import noise,norm
    L,w=lay(text,n,100,sx,small,track); F=homography(w,-caph(n)*100,0,quad); xs=[p[0] for p in quad]; ys=[p[1] for p in quad]; x0,y0=min(xs)-14,min(ys)-24; W,H=int((max(xs)-x0+14)*k),int((max(ys)-y0+30)*k); m=np.zeros((H,W),np.uint8)
    for c,_,_,ch in L:
        g=np.zeros_like(m); cv2.fillPoly(g,[np.array([((p[0]-x0)*k,(p[1]-y0)*k) for p in r],np.float32).round().astype(np.int32) for r in flat(c,F) if len(r)>2],1); m|=g
    R=np.random.default_rng(seed); s=cv2.resize(noise(R,H,max(8,W//9),5*k,3),(W,H)); f=noise(R,H,W,4*k,3); z=norm(noise(R,H,W,150*k,3)); edge=cv2.GaussianBlur(m.astype(np.float32),(0,0),3.2*k); v=norm(s)*.55+norm(f)*.45+z*.34-edge*.10; m[v>np.quantile(v,1-.045*wear)]=0
    c,_=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); o=[]
    for p in c:
        if cv2.contourArea(p)<7*k: continue
        q=cv2.approxPolyDP(p,eps,True)[:,0,:]/k
        if len(q)>2: o.append('M'+'L'.join(f'{fmt(x+x0)} {fmt(y+y0)}' for x,y in q)+'Z')
    return ''.join(o)
def title(text,clk,y0=-6,y1=96,x0=-8,x1=1008,n='abril',seed=1,t=(0,),fill='#f7f7f5',wear=1.0,track=-.045): return f'<path d="{worn(text,((x0,y0),(x1,y0),(x1,y1),(x0,y1)),n,None,track,None,wear,seed)}" fill="{fill}"/>'
# ---------- marks
def circ(x,y,r): return f'M{fmt(x-r)} {fmt(y)}a{fmt(r)} {fmt(r)} 0 1 0 {fmt(2*r)} 0a{fmt(r)} {fmt(r)} 0 1 0 {fmt(-2*r)} 0Z'
def ringseg(x,y,r,w,parts,seed=1):
    """broken, hand-cut ring: [(start deg, end deg)]"""
    R=random.Random(seed); o=[]
    for a,b in parts:
        n=max(2,int((b-a)/7)); A=[math.radians(a+(b-a)*i/n) for i in range(n+1)]; j=lambda q:q+R.uniform(-.10,.10)*w
        P=[(x+math.cos(t)*j(r+w/2),y+math.sin(t)*j(r+w/2)) for t in A]+[(x+math.cos(t)*j(r-w/2),y+math.sin(t)*j(r-w/2)) for t in reversed(A)]; o.append('M'+'L'.join(f'{fmt(p[0])} {fmt(p[1])}' for p in P)+'Z')
    return ''.join(o)
def rough(x,y,w,h,seed=1,skew=.18,rag=9,rows=None):
    """torn plate: union of bristle rows with ragged ends"""
    R=random.Random(seed); n=rows or max(8,round(h/1.9)); L=[];Q=[]; a=R.random()*rag; b=R.random()*rag
    for i in range(n+1):
        t=i/n; a=max(0,min(rag,a+(R.random()-.5)*rag*.8)); b=max(0,min(rag,b+(R.random()-.5)*rag*.8)); s=(1-t)*h*skew; L.append((x+s+a*(1 if R.random()>.16 else .3),y+h*t)); Q.append((x+w+s-b*(1 if R.random()>.16 else .3),y+h*t))
    p=L[:1]
    for u,v in zip(Q,Q[1:]): p+=[u,(u[0],v[1])]
    for u,v in zip(L[::-1],L[::-1][1:]): p+=[u,(u[0],v[1])]
    return 'M'+'L'.join(f'{fmt(a)} {fmt(b)}' for a,b in p)+'Z'
def glyphs(x,y,h,n,seed,fill='#fff',o=.16):
    """my own invented runes, only a texture"""
    R=random.Random(seed); w=h*.62; P=''
    for i in range(n):
        X=x+i*w*1.35
        if R.random()<.12: continue
        P+=f'M{fmt(X)} {fmt(y)}V{fmt(y+h)}'; s=R.random()
        P+=[f'M{fmt(X)} {fmt(y)}H{fmt(X+w)}V{fmt(y+h*.5)}',f'M{fmt(X)} {fmt(y+h*.5)}H{fmt(X+w)}V{fmt(y+h)}',f'M{fmt(X)} {fmt(y)}L{fmt(X+w)} {fmt(y+h*.5)}L{fmt(X)} {fmt(y+h)}',f'M{fmt(X+w)} {fmt(y)}V{fmt(y+h)}M{fmt(X)} {fmt(y+h*.33)}H{fmt(X+w)}',f'M{fmt(X+w)} {fmt(y)}V{fmt(y+h*.66)}H{fmt(X)}'][int(s*5)]
    return f'<path d="{P}" fill="none" stroke="{fill}" stroke-width="{fmt(h*.13)}" opacity="{o}"/>'
def cell(x,y,w,h,fill='#12282e',o=.86):
    """the party-list cell: dark leaf cut out of a white frame, with the swooping lower-left corner"""
    return f'M{fmt(x)} {fmt(y+3)}Q{fmt(x+3)} {fmt(y+h*.52)} {fmt(x+w*.26)} {fmt(y+h*.86)}Q{fmt(x+w*.40)} {fmt(y+h*.985)} {fmt(x+w*.62)} {fmt(y+h)}H{fmt(x+w)}V{fmt(y+h*.20)}Q{fmt(x+w)} {fmt(y)} {fmt(x+w-h*.22)} {fmt(y)}H{fmt(x+4)}Q{fmt(x)} {fmt(y)} {fmt(x)} {fmt(y+3)}Z'
def leaf(x,y,w,h):
    """same leaf with a tighter corner, for small cells that hold wide words"""
    return f'M{fmt(x)} {fmt(y+3)}Q{fmt(x+1)} {fmt(y+h*.66)} {fmt(x+w*.10)} {fmt(y+h*.86)}Q{fmt(x+w*.17)} {fmt(y+h*.99)} {fmt(x+w*.34)} {fmt(y+h)}H{fmt(x+w)}V{fmt(y+h*.24)}Q{fmt(x+w)} {fmt(y)} {fmt(x+w-h*.24)} {fmt(y)}H{fmt(x+4)}Q{fmt(x)} {fmt(y)} {fmt(x)} {fmt(y+3)}Z'
def slab(clk,times,x,w=5,slant=0,h=600,dur=.20,frm=-.42,big=.40,fill='#fbfbfa',keep=True):
    """the white slab: enters as a wide plank, crosses the panel and thins into the divider that stays"""
    st=[(0,f'transform:translateX({fmt(x)}px) scaleX({fmt(w/1000,4)});opacity:1')]
    for t in times: st+=[(t-.001,f'transform:translateX({fmt(x)}px) scaleX({fmt(w/1000,4)});opacity:1','step-end'),(t,f'transform:translateX({fmt(frm*1000)}px) scaleX({big});opacity:1','cubic-bezier(.3,.1,.5,1)'),(t+dur*.55,f'transform:translateX({fmt(x*.62)}px) scaleX({fmt(big*.42,3)});opacity:1','cubic-bezier(.2,.7,.2,1)'),(t+dur,f'transform:translateX({fmt(x)}px) scaleX({fmt(w/1000,4)});opacity:1')]
    return f'<g transform="skewX({slant})"><path class="{clk.a(st)}" d="M0 -20H1000V{h+20}H0Z" fill="{fill}" transform="translate({fmt(x)} 0) scale({fmt(w/1000,4)} 1)"/></g>'
def doc(name,h,body,clk,defs='',label='',css='',w=1000,snug=False):
    # snug: fill the box to the edge, or Safari leaves a gap between neighbours; Chrome then needs width and height to know the shape
    own=f' width="{w}" height="{h}" preserveAspectRatio="none"' if snug else ''
    label=label.replace('&','&amp;').replace('<','&lt;').replace('"','&quot;')
    used=set(re.findall(r'href="#g(\w+)"',body+defs)); defs+=''.join(f'<path id="g{k}" d="{GL[k]}"/>' for k in GL if k in used); GL.clear()
    st=BOIL+css+''.join(clk.css); s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"{own} role="img" aria-label="{label}"><title>{label}</title><style>{"".join(clk.stat)}@media (prefers-reduced-motion:no-preference){{{st}}}</style><defs><clipPath id="fr"><path d="M0 0H{w}V{h}H0Z"/></clipPath>{defs}</defs><g clip-path="url(#fr)">{body}</g></svg>'
    (OUT/f'{name}.svg').write_text(s,encoding='utf-8'); print(f'{name:22} {len(s)//1024:4} KB  T={clk.T}s'); return s
