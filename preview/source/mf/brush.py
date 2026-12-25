"""Flat-colour brush shapes with flame-like, bristly edges. Each shape comes as n slightly different drawings, shown in turn so the paint 'boils'."""
import numpy as np, cv2, json, pathlib, sys
from paint import noise, norm
def _paths(m,k,minA,eps):
    c,h=cv2.findContours((m>0).astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); o=[]
    for i,p in enumerate(c):
        if cv2.contourArea(p)<minA: continue
        q=cv2.approxPolyDP(p,eps,True)[:,0,:].astype(float)/k
        if len(q)<3: continue
        o.append('M'+'L'.join(f'{x:.1f} {y:.1f}'.replace('.0','') for x,y in q)+'Z')
    return ''.join(o)
def shape(seed,w,h,caps,n=4,amp=1.0,streak=(46,5),fine=(15,3.2),ang=0.0,change=.30,solid=.34,drops=26,reach=1.0,k=2.2,eps=1.5,minA=9,pad=30):
    """caps: tapered capsules (x0,y0,x1,y1,r0,r1). streak/fine: noise cell along and across the stroke."""
    R=np.random.default_rng(seed); W,H=int((w+2*pad)*k),int((h+2*pad)*k); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); X,Y=xx/k-pad,yy/k-pad
    d=np.full((H,W),1e9,np.float32); rmax=max(max(c[4],c[5]) for c in caps)
    for x0,y0,x1,y1,r0,r1 in caps:
        vx,vy=x1-x0,y1-y0; L=vx*vx+vy*vy+1e-6; t=np.clip(((X-x0)*vx+(Y-y0)*vy)/L,0,1); e=np.hypot(X-(x0+t*vx),Y-(y0+t*vy))-(r0+(r1-r0)*t); d=np.minimum(d,e)
    a=np.deg2rad(ang); U,V=X*np.cos(a)+Y*np.sin(a),-X*np.sin(a)+Y*np.cos(a); U-=U.min(); V-=V.min()
    def an(cu,cv):
        g=R.random((int(V.max()/cv)+5,int(U.max()/cu)+5),np.float32); return cv2.remap(g,(U/cu+1).astype(np.float32),(V/cv+1).astype(np.float32),cv2.INTER_CUBIC)-.5
    s0,s1=an(*streak),an(*fine); b0=an(streak[0]*2.1,streak[1]*4); out=[]
    drop=[(R.random(),R.random(),R.random(),R.random()) for _ in range(drops)]
    for i in range(n):
        f=d+amp*rmax*(b0*.75+(s0+change*an(*streak))*.95+(s1+change*an(*fine))*.55); f=np.minimum(f,d+solid*rmax); m=(f<0).astype(np.uint8)
        for p,q,r,s in drop:   # flung drops, stretched along the stroke
            c=caps[int(p*len(caps))]; t=q; x=c[0]+(c[2]-c[0])*t; y=c[1]+(c[3]-c[1])*t; rr=c[4]+(c[5]-c[4])*t; th=r*6.283; dist=rr*(1.02+reach*s*s*.75); px,py=x+np.cos(th)*dist*1.25+R.normal(0,1.2),y+np.sin(th)*dist+R.normal(0,1.2); sz=(.5+2.6*(1-s)**2)*rmax/34; cv2.ellipse(m,(int((px+pad)*k),int((py+pad)*k)),(max(1,int(sz*k*1.7)),max(1,int(sz*k))),ang+R.normal(0,16),0,360,1,-1)
        out.append(_paths(m,k,minA,eps))
    # contours were traced in padded space
    import re
    return [re.sub(r'(-?[\d.]+) (-?[\d.]+)',lambda g:f'{float(g[1])-pad:.1f} {float(g[2])-pad:.1f}'.replace('.0 ',' ').removesuffix('.0'),p) for p in out]
LIB={
 'menuA':dict(seed=5,w=640,h=300,caps=[(-40,120,330,150,92,80),(330,150,560,176,78,46),(-40,200,150,190,70,52)],streak=(40,9),fine=(10,3.2),ang=5,drops=40),
 'menuB':dict(seed=9,w=640,h=300,caps=[(-40,170,300,140,96,82),(300,140,556,110,80,44),(-40,80,120,110,58,50)],streak=(40,9),fine=(10,3.2),ang=-7,drops=40),
 'menuS':dict(seed=5,w=640,h=300,caps=[(-40,120,330,150,92,80),(330,150,560,176,78,46),(-40,200,150,190,70,52)],streak=(40,9),fine=(10,3.2),ang=5,drops=26,k=1.5,eps=1.7,minA=40),
 'band':dict(seed=12,w=640,h=60,caps=[(-30,30,540,30,19,18),(540,30,600,31,15,9)],streak=(70,4),fine=(22,2.4),amp=.85,drops=22,change=.45),
 'bandL':dict(seed=17,w=1040,h=70,caps=[(-30,35,900,35,23,22),(900,35,985,36,18,9)],streak=(80,5),fine=(24,2.6),amp=.8,drops=26,change=.45),
 'tag':dict(seed=23,w=220,h=34,caps=[(12,17,204,17,12.5,12.5)],streak=(24,3),fine=(9,1.8),amp=.42,drops=6,change=.25,n=1),
 'plate':dict(seed=31,w=460,h=44,caps=[(16,22,440,22,18,18)],streak=(40,3),fine=(12,2),amp=.42,drops=8,change=.25,n=1),
 'splash':dict(seed=41,w=420,h=260,caps=[(150,130,270,130,74,66),(270,130,360,120,50,22),(60,140,150,130,26,60)],streak=(34,8),fine=(12,4),ang=-3,drops=46,reach=1.5),
}
if __name__=='__main__':
    L={k:shape(**v) for k,v in LIB.items()}; pathlib.Path('brush.json').write_text(json.dumps(L)); print({k:[len(p)//102/10 for p in v] for k,v in L.items()})
    B=[('menuA','#f34556',0,0),('menuB','#f16f1c',660,0),('band','#b74bbb',0,320),('bandL','#d4aa01',0,390),('tag','#07090c',0,470),('plate','#fafafa',240,470),('splash','#0e9361',720,460)]
    s=''.join(f'<g transform="translate({x+30} {y+30})"><path d="{L[n][i%len(L[n])]}" fill="{c}"/></g>' for n,c,x,y in B for i in [0])
    s+=''.join(f'<g transform="translate({40+i*330} 760) scale(.5)"><path d="{L["menuA"][i]}" fill="#d74293"/></g>' for i in range(4))
    pathlib.Path('out/_brush.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1380 930"><path fill="#3d7f83" d="M0 0H1380V930H0Z"/>{s}</svg>')
