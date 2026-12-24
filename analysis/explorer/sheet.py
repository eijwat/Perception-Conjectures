"""目視確認用のコンタクトシート(リポジトリーには入れない) 引数: 出力png i,i,i..."""
from common import *
from PIL import Image, ImageDraw
def sheet(ids,out,nc=10,t=150,lab=None):
    m,X,S=cache(); nr=-(-len(ids)//nc); W=Image.new('RGB',(nc*t,nr*(t+12)),'white'); dr=ImageDraw.Draw(W)
    for k,i in enumerate(ids):
        H,w=S[i]; im=Image.fromarray(np.array(X[i,:H,:w])); im.thumbnail((t-4,t-4)); p=((k%nc)*t,(k//nc)*(t+12)); W.paste(im,p); dr.text((p[0],p[1]+t-3),(str(lab[k]) if lab is not None else f'{i}')[:25],fill='black')
    W.save(out)
