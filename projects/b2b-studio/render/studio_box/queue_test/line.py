import numpy as np
from PIL import Image
H='/tmp/claude-0/s/542939347617/scratchpad/hero/'; A=Image.open(H+'sky_first.png').convert('RGB'); B=Image.open(H+'sky_last_98.png').convert('RGB'); print(A.size,B.size)
g=lambda i: (lambda e: (e-e.mean())/e.std())(np.hypot(*np.gradient(np.asarray(i.convert('L').resize((640,356)),float))))
a=g(A)[205:345,:]
best=(-1,); FIX=(.98,1.02,-2,-8)
for k in ():
    for dx in range(-12,16,2):
        for dy in range(-12,16,2):
            b=B.convert('L').transform((640,356),Image.AFFINE,(2*k,0,(1-k)*640+dx,0,2*k,(1-k)*356+dy),Image.BILINEAR); e=np.hypot(*np.gradient(np.asarray(b,float)))[205:345,:]; c=float((a*((e-e.mean())/e.std())).mean())
            if c>best[0]: best=(c,k,dx,dy)
c,k,dx,dy=FIX
B2=B.transform(A.size,Image.AFFINE,(k,0,(1-k)*640+dx,0,k,(1-k)*356+dy),Image.BICUBIC)
box=(22,20,1248,694)
for i,n in ((A,'sky_a'),(B2,'sky_b')): j=i.crop(box).resize((1280,704),Image.LANCZOS); j.save(H+n+'.png'); j.save(H+n+'.jpg',quality=96,subsampling=0)
print(box)
