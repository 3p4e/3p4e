import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
H='/tmp/claude-0/s/542939347617/scratchpad/hero/'; R='/tmp/claude-0/s/542939347617/scratchpad/rep/'
im=Image.open(H+'emperor_king.png').convert('RGB'); a=np.asarray(im,float); L=a.mean(2); yy,xx=np.mgrid[0:928,0:1664]
sat=a.max(2)-a.min(2); blue=a[...,2]-a[...,0]
m=(L<np.where(yy<680,118,74)); m&=~((yy>560)&((xx<540)|(xx>1180))); m&=~((yy>690)&(blue<-4))          # below the feet only the blue tail counts, not the stone
m=nd.binary_opening(m,iterations=1); l,n=nd.label(m); s=nd.sum(m,l,range(1,n+1)); m=l==(1+np.argmax(s)); f=nd.binary_fill_holes(m)
hole=f&~m; hl,hn=nd.label(hole)
for i in range(1,hn+1):
    h=hl==i; c=a[h].mean(0)
    if c[2]>c[0]*.93 and c.mean()>125 or (np.nonzero(h)[0].mean()>560 and h.sum()>400): f&=~h           # sky or stone seen through a gap stays open
f=nd.binary_erosion(f,iterations=1); al=Image.fromarray((f*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1)); cut=im.convert('RGBA'); cut.putalpha(al); cut.save(H+'king_cut.png')
bg=Image.new('RGBA',im.size,(255,0,255,255)); bg.alpha_composite(cut); bg.convert('RGB').resize((1280,714)).save(H+'cut_look.jpg')
k=.36; p=Image.open(R+'place_9001.png').convert('RGBA'); c=cut.resize((int(1664*k),int(928*k)),Image.LANCZOS); p.alpha_composite(c,(int(642-814*k),int(462-690*k))); p.convert('RGB').save(H+'kale_paste.png')
