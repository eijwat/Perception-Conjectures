"""【注意】この低コントラスト試験は無効とわかった(滑らかな系では正しい二成分でも比が0へ向かう)。c0032_adaptation.py を見ること。記録として残す。
C0032: コントラスト c を灰色のまわりで縮めたときの、つり合い図形 S の動き ÷ 奇の部分。知覚のデータではない。
一つの滑らかな輝度関数だけで S の動きを出すモデルでは、比が c とともに 0 へ向かう。"""
import numpy as np, c0032_symmetry as M
q=lambda c,g:.5+c*(np.array(g,float)-.5)           # 黒,g1,白,g2 を縮める
def bach(L,p=2.,k=1.76):                            # 相関型検出器+飽和(奇だけ)+ 輝度のべき乗
    b,g1,w,g2=np.array(L)**p; h=lambda z:np.tanh(k*z*.5)  # 灰色からの出現
    return h(b-g1)+h(g1-w)+h(w-g2)+h(g2-b)
def point(L):                                       # 時間とともに輝度の曲線が変わり、第一調和の位相がずれる型
    f=lambda x:x+.6*x**2.2*(1-x)
    ph=lambda v:np.arctan2(v[3]-v[1],v[2]-v[0]); return ph(f(np.array(L)))-ph(np.array(L))
def two(L):                                         # コントラスト遅延(偶)+ 明暗の利得差(奇)
    v=(np.array(L)-.5)*2; return M.m1(np.array([v[k//16] for k in M.u]),d=.3)
P,Pm=[0,.13,1,.37],[0,.63,1,.87]; S=[0,.25,1,.75]
if __name__=="__main__":
    for n,m in(("奇だけ+べき2",bach),("一つの輝度曲線",point),("偶+奇",two)):
        r=[]
        for c in(1,.5,.25,.125):
            e=m(q(c,S)); o=(m(q(c,P))-m(q(c,Pm)))/2; r.append(e/o)
        print(n,"S/奇 (c=1,.5,.25,.125):",np.round(r,3)," c=1 との比",np.round(np.array(r)/r[0],2))
