import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
H='/tmp/claude-0/s/542939347617/scratchpad/hero/'; im=Image.open(H+'f112.png').convert('RGB'); a=np.asarray(im,float)
sky=nd.gaussian_filter(np.where(a.mean(2)[...,None]>135,a,np.nan_to_num(np.median(a[:, :60],axis=1))[:,None,:]),(25,25,0)); d=np.abs(a-sky).max(2)
m=d>42; l,n=nd.label(m); s=nd.sum(m,l,range(1,n+1)); m=l==(1+np.argmax(s)); m=nd.binary_fill_holes(nd.binary_closing(m,iterations=2)); m=nd.binary_erosion(m,iterations=1)
yy,xx=np.mgrid[0:704,0:1280]
for y in range(600,704):                                             # the tail leaves the frame: let it run out in a point
    r=np.nonzero(m[y])[0]
    if len(r): c=r.mean(); w=(r.max()-r.min())/2*(704-y)/104; m[y]&=np.abs(xx[y]-c)<w
al=Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2)); cut=im.convert('RGBA'); cut.putalpha(al)
k=.34; c=cut.resize((int(1280*k),int(704*k)),Image.LANCZOS); p=Image.open(H.replace('hero/','rep/')+'place_9001.png').convert('RGBA'); p.alpha_composite(c,(735,28)); p.convert('RGB').save(H+'fly_first.png'); p.convert('RGB').crop((700,0,1280,320)).resize((1450,800),Image.LANCZOS).save(H+'fly_look.jpg')
