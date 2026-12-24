# 点をそのまま打つ小さな作図(matplotlibなしでも動く)
import numpy as np; from PIL import Image,ImageDraw
def panels(L,out,cols=5,w=290,h=230,r=1):
    rows=-(-len(L)//cols); im=Image.new('RGB',(cols*w,rows*h),'white'); d=ImageDraw.Draw(im)
    for i,(t,x,y,xl,yl) in enumerate(L):
        x0,y0=(i%cols)*w,(i//cols)*h; k=np.isfinite(x)&np.isfinite(y); x,y=np.asarray(x)[k],np.asarray(y)[k]
        px=x0+8+(x-xl[0])/(xl[1]-xl[0])*(w-16); py=y0+h-6-(y-yl[0])/(yl[1]-yl[0])*(h-24)
        d.rectangle([x0+4,y0+16,x0+w-4,y0+h-2],outline='#999'); d.text((x0+6,y0+3),t,fill='black')
        if yl[0]<0<yl[1]: z=y0+h-6-(-yl[0])/(yl[1]-yl[0])*(h-24); d.line([x0+4,z,x0+w-4,z],fill='#ddd')
        for a,b in zip(px,py):
            if x0+4<=a<=x0+w-4 and y0+16<=b<=y0+h: d.ellipse([a-r,b-r,a+r,b+r],fill='#0033aa')
    im.save(out)
