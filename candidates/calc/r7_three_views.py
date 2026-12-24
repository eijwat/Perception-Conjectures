"""主観色の『もう片方の弧』: 三つの説の予測。RGBの直線の計算(灰色=0.5)。人のデータではない。
M=動くものの平均, B=背景の平均, f=動くものの割合, N=無彩色に見える点。色相はHSVの角度。
ア: 弧1=M-N, 弧2=-(M-N), N=固定の灰色   イ: 弧1=M-N, 弧2=B-N
ウ: E[色|パターン]=pM+(1-p)B から全体の平均 fM+(1-f)B を引く -> (p-f)(M-B)。弧1=M-B, 弧2=B-M
ア': アと同じだが N=環境の平均(完全順応)。M-N=(1-f)(M-B) なので、ウと同じ線になる"""
import numpy as np, colorsys
g=np.full(3,.5)
def hue(v):
    x,y=v[0]-(v[1]+v[2])/2,np.sqrt(3)/2*(v[1]-v[2])       # 六角形の色度面。-v は必ず180度反対
    return None if np.hypot(x,y)<1e-9 else np.degrees(np.arctan2(y,x))%360
def col(h,s): return g+s*(np.array(colorsys.hsv_to_rgb(h/360,1,1))-.5)
fm=lambda h:' 無彩 ' if h is None else '%5.0f '%h
sp=lambda a,b: None if a is None or b is None else abs((a-b+180)%360-180)
M=col(0,.6); print('動くもの=赤(0度, 強さ0.6)。各説の 弧1/弧2/間の角度')
for nm,B in [('灰色',g)]+[(f'{h}度 強さ{s}',col(h,s)) for h,s in((120,.3),(240,.3),(60,.3),(180,.3),(0,.3),(0,.9))]:
    r=[(hue(M-g),hue(g-M)),(hue(M-g),hue(B-g)),(hue(M-B),hue(B-M))]
    print('背景 %-14s'%nm,' | '.join(k+fm(a)+fm(b)+fm(sp(a,b)) for k,(a,b) in zip('アイウ',r)))
print('\n中立点が環境へ ρ だけ寄るとき(N=(1-ρ)灰色+ρ平均, f=0.2, 背景240度 0.3)の弧2')
B=col(240,.3); mu=.2*M+.8*B
for r in(0,.25,.5,.75,1): print(' ρ',r,fm(hue(((1-r)*g+r*mu)-M)))
print(' ウ  ',fm(hue(B-M)))
print('\n論文の2つの角度の二等分線(両方の弧に同じ色のずれが乗るときの、ずれの向きの目安。弧の強さが同じと仮定)')
for k,a,b in(('2次元 赤 ccw',327.7,202.6),('2次元 赤 cw',330.9,203.1),('3次元 ccw',308.0,208.3),('3次元 cw',301.1,209.6),('人 ccw',53.3,260.3),('人 cw',63.2,268.5)):
    m=np.degrees(np.angle(np.exp(1j*np.radians(a))+np.exp(1j*np.radians(b))))%360; print(' %-12s 間の角度%4.0f 二等分線%4.0f'%(k,sp(a,b),m))
