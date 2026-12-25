"""Painted grounds: flat teal wash, scraped patches that show a black ground, rust, crimson on the right. All procedural."""
import sys, pathlib, numpy as np, cv2
OUT = pathlib.Path(__file__).resolve().parent/'tex'
def hexc(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in (0,2,4)],np.float32)
def noise(R,h,w,cell,oct=4,gain=.5):
    out=np.zeros((h,w),np.float32); amp=1; tot=0
    for o in range(oct):
        c=max(1.5,cell/2**o); gh,gw=int(h/c)+4,int(w/c)+4; g=R.random((gh,gw),np.float32); big=cv2.resize(g,(int(gw*c),int(gh*c)),interpolation=cv2.INTER_CUBIC); y,x=R.integers(0,int(c)+1,2); out+=amp*big[y:y+h,x:x+w]; tot+=amp; amp*=gain
    return out/tot
def norm(a): lo,hi=np.percentile(a,1),np.percentile(a,99); return np.clip((a-lo)/(hi-lo),0,1)
def sm(a,lo,hi): t=np.clip((a-lo)/(hi-lo),0,1); return t*t*(3-2*t)
def stamps(R,n=26):
    """scrape marks: bristle rows that start and stop at different places"""
    S=[]
    for _ in range(n):
        L,H=int(R.integers(70,190)),int(R.integers(16,58)); y=np.linspace(-1,1,H)[:,None]; x=np.linspace(0,1,L)[None]
        br=cv2.resize(R.random((max(3,H//2),7),np.float32),(L,H),interpolation=cv2.INTER_LINEAR); fine=cv2.resize(R.random((H,L//9+2),np.float32),(L,H),interpolation=cv2.INTER_LINEAR)
        body=(1-np.abs(y)**2.4)*(1-np.abs(2*x-1)**3.2); a=sm(body*1.15+(br-.5)*.95+(fine-.5)*.75,.42,.60); S.append(cv2.copyMakeBorder(a,60,60,20,20,cv2.BORDER_CONSTANT,value=0))
    return S
def put(img,st,x,y,ang,sc,col,op):
    h,w=st.shape; M=cv2.getRotationMatrix2D((w/2,h/2),ang,sc); d=int(np.hypot(h,w)*sc)+2; M[0,2]+=d/2-w/2; M[1,2]+=d/2-h/2
    a=cv2.warpAffine(st,M,(d,d),flags=cv2.INTER_LINEAR)*op; x0,y0=int(x-d/2),int(y-d/2); H,W=img.shape[:2]; X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x0+d),min(H,y0+d)
    if X1<=X0 or Y1<=Y0: return
    a=a[Y0-y0:Y1-y0,X0-x0:X1-x0,None]; img[Y0:Y1,X0:X1]=img[Y0:Y1,X0:X1]*(1-a)+col*a
def ground(name,w,h,seed,split=.70,slope=0.0,dark=0.0,patch=.5,pal=None,pal2=None,q=60,rust=1.0,marks=2600,edge=.9,light=1.0):
    R=np.random.default_rng(seed); yy,xx=np.mgrid[0:h,0:w].astype(np.float32); u,v=xx/w,yy/h
    T=[hexc(c) for c in (pal or ['#2b6266','#3d8488','#54a5a8','#7ac4c4'])]; C=[hexc(c) for c in (pal2 or ['#2a0b09','#4d1512','#74221c','#9c332a'])]; G=[hexc(c) for c in ['#3b4648','#4d5b5d','#63706f','#7d8a88']]
    cloud=norm(noise(R,h,w,w*.32,5,.55)); wash=norm(noise(R,h,w,w*.09,4,.5)); f=np.clip(cloud*.7+wash*.3,0,1)*2.999; i=f.astype(int); t=(f-i)[...,None]
    def ramp(P): P=np.stack(P); return P[i]*(1-t)+P[np.minimum(i+1,3)]*t
    s=u+slope*(v-.5)+(norm(noise(R,h,w,w*.22,4))-.5)*.34; k=sm(s,split-.13,split+.10)[...,None]; g=(np.exp(-((s-split+.10)/.13)**2)*.85)[...,None]
    img=ramp(T)*(1-k)+ramp(C)*k; img=img*(1-g)+ramp(G)*g; img*=(.9+.2*norm(noise(R,h,w,w*.5,2)))[...,None]
    # patches where the paint has been scraped back to black: corners and borders first
    d=np.minimum(np.minimum(u,1-u)*1.55,np.minimum(v,1-v)); m=norm(noise(R,h,w,w*.17,4,.6))+edge*(.16-np.clip(d,0,.16))*3.0; thr=np.percentile(m,100-patch*42); P=sm(m,thr-.05,thr+.10)
    wx,wy=(noise(R,h,w,70,3)-.5)*120,(noise(R,h,w,70,3)-.5)*120; r0=noise(R,h,w,34,5,.66); rid=cv2.remap(1-np.abs(r0*2-1),(xx+wx).astype(np.float32),(yy+wy).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); rag=norm(rid)
    plane=np.zeros((h,w),np.float32)
    for n in range(150):   # broad, barely visible knife planes on the wash
        c=np.array([R.random()*w,R.random()*h]); a=R.random()*6.28; l,b=R.uniform(40,190),R.uniform(14,70); pq=np.array([[-l,-b],[l,-b*R.uniform(.3,1)],[l*R.uniform(.6,1),b],[-l*R.uniform(.5,1),b*R.uniform(.4,1)]])@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])+c; m1=np.zeros((h,w),np.float32); cv2.fillPoly(m1,[pq.astype(np.int32)],1.0,cv2.LINE_AA); plane+=m1*float(R.uniform(-.075,.085))
    img*=(1+plane*(.55+.9*norm(noise(R,h,w,7,3))))[...,None]
    B=sm(P*1.1+(rag-.5)*1.1,.58,.74)*sm(P,.10,.45); img=img*(1-B[...,None]*.95)+np.array([4,8,9],np.float32)*B[...,None]*.95
    S=stamps(R); ys,xs=np.where(cv2.GaussianBlur(P,(0,0),14)>.16); flow=noise(R,h,w,w*.25,2)*360
    for n in range(marks):
        if len(ys)==0: break
        j=int(R.integers(len(ys))); x,y=xs[j]+R.normal(0,16),ys[j]+R.normal(0,16); X,Y=int(np.clip(x,0,w-1)),int(np.clip(y,0,h-1)); a=float(flow[Y,X]+R.normal(0,26)); r=R.random(); red=float(k[Y,X,0])
        if r<.50: c=np.array([4,8,9],np.float32)
        elif r<.50+.02*rust: c=hexc(['#6d2b18','#8a3b1c','#4f2012','#9c5524'][int(R.integers(4))])
        else: b=(C if R.random()<red else T); c=b[int(R.integers(1,4))]*float(R.uniform(.62,1.12))
        put(img,S[int(R.integers(len(S)))],x,y,a,float(R.choice([.12,.17,.24,.34,.5,.72],p=[.22,.24,.22,.17,.10,.05])),c,float(R.uniform(.35,.92)))
    for n in range(int(marks*.05)):   # lone knife marks on the calm wash
        x,y=R.random()*w,R.random()*h; X,Y=int(min(x,w-1)),int(min(y,h-1)); b=img[Y,X]; put(img,S[int(R.integers(len(S)))],x,y,float(flow[Y,X]+R.normal(0,30)),float(R.uniform(.3,1.1)),np.clip(b*float(R.choice([.62,.8,1.16,1.28])),0,255),float(R.uniform(.25,.6)))
    L=np.zeros((h,w),np.float32)
    for n in range(34):
        x,y,a,l=R.random()*w,R.random()*h,R.random()*6.28,R.uniform(20,150); cv2.line(L,(int(x),int(y)),(int(x+np.cos(a)*l),int(y+np.sin(a)*l)),float(R.uniform(.25,.8)),1,cv2.LINE_AA)
    img=img*(1-L[...,None]*.55)
    n=noise(R,h,w,3,2); gx=cv2.Sobel(cv2.GaussianBlur(img.mean(2).astype(np.float32),(0,0),1.0),cv2.CV_32F,1,1,ksize=3); img=img+np.clip(gx,-26,26)[...,None]*.30+(n-.5)[...,None]*9
    vg=1-.42*np.clip(((u-.5)**2*1.5+(v-.5)**2*1.7)*1.9,0,1)
    img=np.clip(img*vg[...,None]*(1-dark)*light,0,255).astype(np.uint8); p=OUT/f'{name}.webp'; cv2.imwrite(str(p),img[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,q]); print(name,img.shape[1],img.shape[0],p.stat().st_size//1024,'KB'); return img
def paper(name,w,h,seed,q=58):
    '''grey-white watercolour sheet for the right-hand panels'''
    R=np.random.default_rng(seed); a=norm(noise(R,h,w,w*.30,5,.55)); b=norm(noise(R,h,w,46,4,.6)); img=np.stack([200+a*46+b*9,201+a*46+b*9,199+a*46+b*9],-1).astype(np.float32); S=stamps(R)
    for n in range(260): c=float(R.choice([252,246,196,182,170],p=[.34,.24,.2,.14,.08])); put(img,S[int(R.integers(len(S)))],R.random()*w,R.random()*h,R.random()*360,float(R.choice([.2,.4,.7,1.2,1.8])),np.array([c,c,c-1],np.float32),float(R.uniform(.12,.42)))
    m=norm(noise(R,h,w,w*.2,4))+np.clip((np.mgrid[0:h,0:w][0]/h-.72),0,1)*1.5; ys,xs=np.where(m>np.percentile(m,90))
    for n in range(420): j=int(R.integers(len(ys))); put(img,S[int(R.integers(len(S)))],xs[j],ys[j],R.random()*360,float(R.choice([.06,.1,.16,.26])),np.array([40,42,44],np.float32),float(R.uniform(.25,.8)))
    img=np.clip(img+(noise(R,h,w,3,2)-.5)[...,None]*10,0,255).astype(np.uint8); f=OUT/f'{name}.webp'; cv2.imwrite(str(f),img[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,q]); print(name,w,h,f.stat().st_size//1024,'KB')
if __name__=='__main__':
    for a in sys.argv[1:]: exec(a)
