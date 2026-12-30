"""網に見せた円盤(蛇の並び1枚とでたらめ30枚)を、人が見るページにする。並びは newS2.py と同じ種。"""
import numpy as np,io,base64
from PIL import Image
g=np.random.default_rng(20261228);P=[np.arange(72)]+[g.permutation(72) for _ in range(30)]
def png(l,n=800,s=3):
    N=n*s;k=N/382;y,x=np.mgrid[:N,:N]-(N-1)/2;r=np.hypot(x,y);th=np.degrees(np.arctan2(y,x))%360
    a=np.array(l,'f4')[(th/5).astype(int)%72];a[(r>191*k)|(r<27.5*k)]=255
    im=Image.fromarray(a.reshape(n,s,n,s).mean((1,3)).round().astype('u1'));b=io.BytesIO();im.quantize(32).save(b,'PNG',optimize=True);return im,'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
h='';T=Image.new('L',(8*200,4*200),255)
for j,p in enumerate(P):
    a,b=[png(np.tile([0,C,255],24)[p]) for C in (48,207)];T.paste(a[0].resize((190,190)),(j%8*200,j//8*200))
    h+=f'<figure><figcaption>{"蛇の並び（くらべる用）" if j==0 else j}</figcaption><img class=d src="{a[1]}"><img class=l src="{b[1]}"></figure>'
T.save('data/analysis/func/view/check.png')
open('data/analysis/func/view/disks.html','w').write('''<!DOCTYPE html><html lang=ja><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>でたらめな円盤</title><style>
body{margin:0;background:#fff;color:#222;font:18px sans-serif}header{position:sticky;top:0;background:#fff;padding:12px 20px;border-bottom:1px solid #ccc;z-index:1}button{font-size:18px;padding:8px 16px}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:50px 40px;padding:30px}figure{margin:0;text-align:center}figcaption{margin-bottom:10px}img{width:100%;max-width:560px}.l{display:none}.light .l{display:inline}.light .d{display:none}</style>
<body><header><button onclick="document.body.classList.toggle('light');this.textContent=document.body.classList.contains('light')?'いま: 明るい灰色（押すと暗い灰色）':'いま: 暗い灰色（押すと明るい灰色）'">いま: 暗い灰色（押すと明るい灰色）</button></header><main>'''+h+'</main></body></html>')
