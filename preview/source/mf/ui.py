from kit import *
EASE='cubic-bezier(.1,.8,.2,1)'; SPRING='cubic-bezier(.2,1.5,.4,1)'; OUTE='cubic-bezier(.6,0,.9,.4)'
def crop(name,y,h,q=54,x=0,w=1000,dark=None):
    fn=(lambda im:im.point(lambda v:int(v*dark))) if dark else None
    return f'<image width="{w}" height="{h}" preserveAspectRatio="none" href="{tex(name,(x,y,x+w,y+h),None,q,fn)}"/>'
def enter(clk,t,dx=0,dy=0,dur=.2,out=None,rot=0,sc=1,ease=EASE,origin='center',back=True):
    T=clk.T; out=T-.44 if out is None else out; far=f'opacity:0;transform:translate({fmt(dx)}px,{fmt(dy)}px) rotate({rot}deg) scale({sc})'; near='opacity:1;transform:translate(0px,0px) rotate(0deg) scale(1)'
    return clk.a([(0,far),(t,far,ease),(t+dur,near)]+([(out,near,OUTE),(out+.17,far)] if back else [])+[(T,far if back else near)],box=True,origin=origin)
def grow(clk,t,dur=.22,axis='X',origin='0% 50%',out=None,ease=EASE,frm=0):
    T=clk.T; out=T-.40 if out is None else out; f=lambda v:f'transform:scale{axis}({v})'
    return clk.a([(0,f(frm)),(t,f(frm),ease),(t+dur,f(1)),(out,f(1),'ease-in'),(out+.14,f(frm)),(T,f(frm))],box=True,origin=origin)
class Scene:
    """one panel: ground -> content that shows up behind the white slab -> dark strokes that close the loop"""
    def __init__(s,name,h,ground,gy,T=14,t0=.10,dur=.36,slant=-9,dark=None,shade=''):
        s.name,s.h,s.clk,s.t0,s.dur=name,h,Clock(T),t0,dur; k=s.clk; ez='cubic-bezier(.35,.1,.65,1)'; tx=lambda v,e='':f'transform:translateX({v}px){e}'
        s.mv=k.a([(0,tx(-1720)),(t0,tx(-1720),ez),(t0+dur,tx(0)),(T,tx(0))]); s.defs=f'<clipPath id="wk" transform="skewX({slant})"><path class="{s.mv}" d="M-3000 -60H1300V{h+60}H-3000Z"/></clipPath><clipPath id="wr" transform="skewX({slant})"><path class="{k.a([(0,tx(-1720)),(t0,tx(-1720),ez),(t0+dur,tx(0),"step-end"),(T-.6,tx(-1720)),(T,tx(-1720))])}" d="M1300 -60H4600V{h+60}H1300Z"/></clipPath>'
        thin=k.a([(0,'transform:scaleX(1)'),(t0,'transform:scaleX(1)','ease-in'),(t0+dur,'transform:scaleX(.18)'),(T,'transform:scaleX(.18)')],box=True,origin='100% 50%'); vis=k.show([(t0-.02,t0+dur)])
        s.slab=f'<g class="{vis}" opacity="0"><g transform="skewX({slant})"><g class="{s.mv}"><path class="{thin}" d="M1000 -60H1360V{h+60}H1000Z" fill="#fbfbfa"/></g></g></g>'
        n=max(3,round(h/84)); st=''; R=random.Random(name)
        for i in range(n):
            a=T-.36+R.random()*.12; c=['#081518','#0d2226','#143238','#050c0e'][i%4]; o='100% 50%' if i%2 else '0% 50%'
            st+=f'<g transform="translate(-20 {fmt((i-.35)*h/n)}) scale(1.06 {fmt(h/n/36,2)})"><g class="{k.a([(0,"transform:scaleX(1)","step-end"),(1,"transform:scaleX(0)"),(a,"transform:scaleX(0)","cubic-bezier(.2,.7,.3,1)"),(a+.16,"transform:scaleX(1)"),(T,"transform:scaleX(1)")],box=True,origin=o)}"><path d="{BR["bandL"][i%4]}" fill="{c}"/></g></g>'
        s.sweep=f'<g class="{k.show([(0,t0+dur),(T-.5,T)])}" opacity="0"><g clip-path="url(#wr)">{st}</g></g>'
        s.ground=crop(ground,gy,h,dark=dark)+shade; s.under='' ; s.body=''; s.over=''
    def add(s,x): s.body+=x; return s
    def at(s,x): return s.t0+s.dur*max(0,min(1,(x+420)/1720*1.0+.02))     # when the slab passes x
    def save(s,label,css=''): return doc(s.name,s.h,f'{s.ground}{s.under}<g clip-path="url(#wk)">{s.body}</g>{s.sweep}{s.slab}{s.over}',s.clk,s.defs,label,css)
def titleletters(sc,text,x0,x1,y0,y1,n='abril',seed=1,wear=1.0,track=-.045,fill='#f7f7f5',fade=True):
    """each letter drops into place as the slab passes and flies apart when the screen closes"""
    k=sc.clk; T=k.T; o=''; FL=[(-70,-60,-38),(46,80,30),(-26,96,64),(90,-40,-52),(20,-90,22),(-84,40,48)]
    for i,(d,cx) in enumerate(wornletters(text,((x0,y0),(x1,y0),(x1,y1),(x0,y1)),n,track,wear,seed)):
        t=sc.at(cx); fx,fy,r=FL[i%6]; e=T-.46+((i*3)%5)*.03; near='opacity:1;transform:translate(0px,0px) rotate(0deg) scale(1,1)'; j=f'opacity:1;transform:translate({3 if i%2 else -3}px,{-4 if i%3 else 4}px) rotate({2 if i%2 else -2}deg) scale(1,1)'; far=f'opacity:0;transform:translate({fx}px,{fy}px) rotate({r}deg) scale(1,1)'
        o+=f'<path class="{k.a([(0,"opacity:1;transform:translate(0px,-34px) rotate(-3deg) scale(1.02,1.1)"),(t,"opacity:1;transform:translate(0px,-34px) rotate(-3deg) scale(1.02,1.1)",SPRING),(t+.20,near),(e-.10,near,"step-end"),(e-.05,j,"step-end"),(e,near,OUTE),(e+.17,far),(T,far)],box=True,origin="center")}" d="{d}"/>'
    return f'<g fill="{fill}">{o}</g>'
def wornletters(text,quad,n,track,wear,seed,k=2.4,eps=1.0):
    from paint import noise,norm
    L,w=lay(text,n,100,None,None,track); F=homography(w,-caph(n)*100,0,quad); xs=[p[0] for p in quad]; ys=[p[1] for p in quad]; x0,y0=min(xs)-14,min(ys)-24; W,H=int((max(xs)-x0+14)*k),int((max(ys)-y0+30)*k); R=np.random.default_rng(seed)
    s=cv2.resize(noise(R,H,max(8,W//9),5*k,3),(W,H)); f=noise(R,H,W,4*k,3); z=norm(noise(R,H,W,150*k,3)); base=norm(s)*.55+norm(f)*.45+z*.34; out=[]; ms=[]; allm=np.zeros((H,W),np.uint8)
    for c,a,b,ch in L:
        if ch==' ': continue
        g=np.zeros((H,W),np.uint8); cv2.fillPoly(g,[np.array([((p[0]-x0)*k,(p[1]-y0)*k) for p in r],np.float32).round().astype(np.int32) for r in flat(c,F) if len(r)>2],1); ms.append((g,F(((a+b)/2,-caph(n)*50))[0])); allm|=g
    v=base-cv2.GaussianBlur(allm.astype(np.float32),(0,0),3.2*k)*.10; q=np.quantile(v,1-.045*wear)
    for g,cx in ms:
        g[v>q]=0; c,_=cv2.findContours(g,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); o=''
        for p in c:
            if cv2.contourArea(p)<7*k: continue
            a=cv2.approxPolyDP(p,eps,True)[:,0,:]/k
            if len(a)>2: o+='M'+'L'.join(f'{fmt(x+x0)} {fmt(y+y0)}' for x,y in a)+'Z'
        out.append((o,cx))
    return out
def sweepband(clk,t,x,y,sx,sy,col,name='bandL',out=None,over=1.05,id=None):
    """selection band: shoots in from the left edge, overshoots, settles, then keeps boiling"""
    T=clk.T; out=T-.44 if out is None else out; f=lambda a,b=1:f'transform:scale({a},{b})'
    return f'<g transform="translate({x} {y}) scale({fmt(sx,3)} {fmt(sy,3)})"><g class="{clk.a([(0,f(0,.6)),(t,f(0,.6),"cubic-bezier(.1,.7,.3,1)"),(t+.13,f(over,1.12),"ease-out"),(t+.24,f(1)),(out,f(1),"ease-in"),(out+.14,f(0,.5)),(T,f(0,.5))],origin="0px 35px")}" fill="{col}">{boil(name)}</g></g>'
def paintin(sc,id,art,x,y,w,h,t,row=30,out=None):
    """picture arrives as dry horizontal strokes that fill up, then is swapped for a plain copy so the mask costs nothing"""
    k=sc.clk; T=k.T; out=T-.44 if out is None else out; n=max(4,round(h/row)); g=''
    for j in range(n):
        a=t+((j*5)%n)/n*.14; e=out+((j*3)%n)/n*.08; o='0% 50%' if j%2 else '100% 50%'
        g+=f'<g transform="translate({fmt(x-w*.06)} {fmt(y+(j-.45)*h/n)}) scale({fmt(w*1.16/620,3)} {fmt(h/n/19,2)})"><g class="{k.a([(0,"transform:scaleX(0)"),(a,"transform:scaleX(0)","cubic-bezier(.3,.6,.4,1)"),(a+.19,"transform:scaleX(1)"),(e,"transform:scaleX(1)","ease-in"),(e+.14,"transform:scaleX(0)"),(T,"transform:scaleX(0)")],box=True,origin=o)}"><path d="{BR["band"][j%4]}"/></g></g>'
    sc.defs+=f'<g id="{id}">{art}</g><mask id="{id}m" maskUnits="userSpaceOnUse" x="{fmt(x-60)}" y="{fmt(y-60)}" width="{fmt(w+120)}" height="{fmt(h+120)}"><g fill="#fff">{g}</g></mask>'
    return f'<g class="{k.show([(t+.34,out)])}"><use href="#{id}"/></g><g class="{k.show([(t,t+.34),(out,out+.24)])}" opacity="0"><g mask="url(#{id}m)"><use href="#{id}"/></g></g>'
def ragline(x0,y0,x1,y1,w=2.2,seed=1,c='#fbfbfa'):
    """hand-ruled line whose thickness breathes"""
    R=random.Random(seed); n=max(6,int(math.dist((x0,y0),(x1,y1))/46)); A=[];B=[]; L=math.dist((x0,y0),(x1,y1)); nx,ny=-(y1-y0)/L,(x1-x0)/L
    for i in range(n+1):
        t=i/n; e=w*(.35+.65*min(1,8*t,8*(1-t)))*R.uniform(.55,1.25)/2; px,py=x0+(x1-x0)*t,y0+(y1-y0)*t; A.append((px+nx*e,py+ny*e)); B.append((px-nx*e,py-ny*e))
    return f'<path d="M{"L".join(f"{fmt(a)} {fmt(b)}" for a,b in A+B[::-1])}Z" fill="{c}"/>'
def ring(clk,x,y,r,col='#fff',o=.85,secs=60,seed=3,w=13,parts=((8,104),(118,196),(214,300),(312,356)),name='rg'):
    k=f'{name}{int(x)}_{int(r)}'; clk.free(k,'to{transform:rotate(360deg)}',f'{secs}s linear infinite;transform-origin:{fmt(x)}px {fmt(y)}px') if k not in [m for m in getattr(clk,'_f',[])] else None; clk._f=getattr(clk,'_f',[])+[k]
    return f'<g class="{k}" opacity="{o}"><path d="{ringseg(x,y,r,w,parts,seed)}" fill="{col}"/></g>'
def wrap(text,maxw,size,n='noto',**k):
    o=[];l=''
    for w in text.split(' '):
        if l and width(l+' '+w,size,n,**k)>maxw: o.append(l); l=w
        else: l=(l+' '+w).strip()
    return o+[l]
