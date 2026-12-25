"""resize a cut-out, add the loose white contour the game draws around its characters"""
from kit import *
from paint import noise,norm
def cutout(name,H,crop=None,flip=False,line=5,q=74,seed=2,tip=None):
    im=Image.open(TEX/f'me_{name}.png'); 
    if crop: im=im.crop(crop)
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    p=line*3; w=round(im.width*H/im.height); im=im.resize((w,H),Image.LANCZOS); c=Image.new('RGBA',(w+2*p,H+2*p)); c.paste(im,(p,p)); a=np.array(c).astype(np.float32); al=a[...,3]/255; h2,w2=al.shape
    R=np.random.default_rng(seed); n=norm(noise(R,h2,w2,46,3)); d=cv2.distanceTransform((al<.5).astype(np.uint8),cv2.DIST_L2,5); reach=line*(.35+1.15*n); o=np.clip(reach-d+.5,0,1)*(norm(noise(R,h2,w2,9,2))*.5+.62).clip(0,1); o=np.maximum(o,0)
    A=al+o*(1-al); rgb=(a[...,:3]*al[...,None]+np.array([250,250,248],np.float32)*(o*(1-al))[...,None])/np.maximum(A,1e-4)[...,None]
    out=Image.fromarray(np.dstack([rgb.clip(0,255),A*255]).astype(np.uint8),'RGBA'); return webp(out,q),(w2,h2,p)
