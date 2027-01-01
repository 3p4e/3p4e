import numpy as np
from PIL import Image, ImageFilter
im=Image.open('bare_veins80_part.png').convert('RGB').resize((1280,704)); a=np.asarray(im,float); L=a.mean(2)
horn=np.asarray(Image.fromarray(((L<118)*255).astype('uint8')).filter(ImageFilter.MedianFilter(7)),float)/255
yy,xx=np.mgrid[0:704,0:1280].astype(float); out=a.copy(); rng=np.random.default_rng(4); noise=np.asarray(Image.fromarray((rng.random((176,320))*255).astype('uint8')).resize((1280,704),Image.BICUBIC),float)/255
# x, y of the ring centre, direction of the horn, horn width, ring thickness
R=[(335,248,1,.42,52,11),(395,276,1,.32,66,17),(384,172,.75,1,50,10),(425,212,1,.72,66,16),(478,236,1,.45,78,12),(497,140,.85,1,58,11),(540,172,1,.62,84,18),(598,200,1,.5,96,13),(602,118,.7,1,36,9),(632,152,.9,1,48,13),(764,116,.3,1,34,9),(783,155,.55,1,46,13),(848,128,.15,1,34,9),(874,172,.3,1,66,16),(868,214,-.1,1,84,12),(966,208,0,1,30,9),(955,243,-.55,1,42,13),(392,362,1,.28,36,9),(446,376,1,.14,42,12)]
for i,(x,y,dx,dy,w,t) in enumerate(R):
    n=np.hypot(dx,dy); dx/=n; dy/=n; u=(xx-x)*dx+(yy-y)*dy; v=-(xx-x)*dy+(yy-y)*dx; r=v/(w/2); u2=u+7*np.clip(1-r**2,0,1)**.5-4      # curved round the horn
    m=np.clip((t/2-np.abs(u2))*.9,0,1)*(np.abs(r)<1.25)*horn
    c=np.clip(1-r**2*.85,0.05,1)**.6; edge=np.clip(1-(np.abs(u2)/(t/2))**4*.55,0,1); light=np.clip(.35+.75*np.exp(-((r-.25)/.45)**2),0,1.1)
    g=(c*edge*light*(.72+.5*noise))[...,None]*np.array([236,178,78.])+np.exp(-((r-.25)/.14)**2)[...,None]*np.array([60,52,34.])*(edge*(np.abs(u2)<t*.22))[...,None]
    sh=np.clip(1-np.abs(u2-t*.75)/(t*.5),0,1)*(np.abs(r)<1.2)*horn*.5
    out=out*(1-sh[...,None]); out=out*(1-m[...,None])+np.clip(g,0,255)*m[...,None]
Image.fromarray(np.clip(out,0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(.7)).save('ring_guide.png')
