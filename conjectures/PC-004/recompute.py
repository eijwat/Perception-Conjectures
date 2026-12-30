"""data/networks.csv だけから、主な数字と図を作り直す。使い方: python recompute.py (numpy scipy matplotlib が要る)"""
import csv,os
import numpy as np
from scipy.stats import rankdata,spearmanr
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
os.chdir(os.path.dirname(os.path.abspath(__file__)))
rows=list(csv.reader(open('data/networks.csv',encoding='utf-8-sig')));H=rows[0];R=rows[1:]
grp=np.array([r[0] for r in R]);X={h:np.array([float(r[j]) for r in R]) for j,h in enumerate(H) if j>1}
G=['公開50','前40','新40'];FN=H[7:-1];c=abs(X['蛇4段の回転']);a=abs(X['見本の組の中の動き']);rho=lambda u,v:spearmanr(u,v)[0]
def pool(u,v):   # 組の中で順位にしてからまとめる
    f=lambda z:np.concatenate([(rankdata(z[grp==g])-((grp==g).sum()+1)/2)/(grp==g).sum() for g in G]);return np.corrcoef(f(u),f(v))[0,1]
out=[]
for h in G:
    o=[g for g in G if g!=h];z=[np.mean([np.arctanh(rho(X[f][grp==g],c[grp==g])) for g in o]) for f in FN];f=FN[int(np.argmax(np.abs(z)))]
    out.append(f'残した組 {h}: 選ばれた機能 {f}、当たり {rho(X[f][grp==h],c[grp==h]):.2f}、動かない見本 {rho(X[f][grp==h],a[grp==h]):.2f}')
S=[('speed2 向','向きの正しさ(速さ2)'),('scale6 向','向きの正しさ(細かい模様)'),('turn 向','向きの正しさ(折り返し)'),('rotate 向','向きの正しさ(回転)'),('noise0.1 向','向きの正しさ(雑音の中)'),('speed1 大','答えの大きさ(遅い動き、速さ1)'),('speed4 大','答えの大きさ(速さ4)'),('still 誤動','止まった模様へのまちがい'),('flicker 誤動','ちらつきへのまちがい')]
T=[(l,pool(X[f],c),pool(X[f],a)) for f,l in S]
out+=['130個をまとめた順位相関(錯視の量 / 動かない見本)']+[f'{l}: {p:.2f} / {q:.2f}' for l,p,q in T]
x=X['speed2 向'];out.append('向きの正しさの下から4分の1を外した時の順位相関(錯視の量 / 見本): '+'、'.join(f"{g} {rho(x[q],c[q]):.2f} / {rho(x[q],a[q]):.2f}" for g in G for q in [(grp==g)&(x>=np.quantile(x[grp==g],.25))]))
open('results/recompute.txt','w').write('\n'.join(out)+'\n');print('\n'.join(out))
plt.rcParams.update({'font.family':'Noto Sans CJK JP','font.size':11,'text.color':'#191919','axes.labelcolor':'#666666','xtick.color':'#666666','ytick.color':'#666666','axes.edgecolor':'#cccccc','axes.spines.top':False,'axes.spines.right':False})
B,O='#257de0','#f47230'
fig,ax=plt.subplots(2,3,figsize=(11,7.2),sharex=True,sharey=True,layout='constrained')
for i,(y,col,n) in enumerate(((c,B,'蛇の並び\n回転の答えの大きさ'),(a,O,'動かない見本\n残った小さな動き'))):
    for j,g in enumerate(G):
        q=grp==g;A=ax[i,j];A.scatter(X['speed2 向'][q],y[q],s=38,c=col,edgecolors='#ffffff',linewidths=1);A.grid(color='#efefef');A.set_axisbelow(True);A.set_xlim(.58,.93)
        A.text(.03,.95,f'順位相関 {rho(X["speed2 向"][q],y[q]):.2f}',transform=A.transAxes,va='top',color='#191919')
        if i==0: A.set_title({'公開50':'公開の50個','前40':'育てた40個(前)','新40':'育てた40個(新)'}[g],fontsize=12)
        if j==0: A.set_ylabel(n)
        if i==1: A.set_xlabel('動きの向きの正しさ(1が満点)')
ax[0,0].text(.03,.86,'枠の外に網1個(-0.01, 0.00)',transform=ax[0,0].transAxes,va='top',color='#666666',fontsize=9);fig.suptitle('向きを正しく言える網ほど、蛇の回転も大きい。点1つが網1個',fontsize=14);fig.savefig('figures/scatter.png',dpi=150)
fig,A=plt.subplots(figsize=(9,5.2),layout='constrained')
for k,(l,p,q) in enumerate(T[::-1]):
    A.plot([p,q],[k,k],color='#cccccc',lw=2,zorder=1);A.scatter(p,k,s=80,c=B,zorder=3,edgecolors='#fff',label='蛇の並び' if k==0 else None);A.scatter(q,k,s=80,c=O,marker='D',zorder=2,edgecolors='#fff',label='動かない見本' if k==0 else None)
A.set_yticks(range(len(T)),[t[0] for t in T[::-1]]);A.tick_params(axis='y',colors='#191919',length=0);A.axvline(0,color='#999999',lw=1);A.set_xlim(-.1,.8);A.grid(axis='x',color='#efefef');A.set_axisbelow(True);A.set_xlabel('130個の網での順位相関');A.set_title('どの機能が、錯視の量と一緒に大きくなるか',loc='left',fontsize=14);A.legend(frameon=False,loc='lower right');fig.savefig('figures/functions.png',dpi=150)
def disk(lv,n=600):
    y,x=np.mgrid[:3*n,:3*n]-(3*n-1)/2;r=np.hypot(x,y)/(1.5*n);t=np.degrees(np.arctan2(y,x))%360;im=np.array(lv,float)[(t/(360/len(lv))).astype(int)%len(lv)];im[(r>1)|(r<27.5/191)]=255;return im.reshape(n,3,n,3).mean((1,3))
L=[0,64,255,192];fig,ax=plt.subplots(1,3,figsize=(12,4.9),layout='constrained')
for A,lv,t in zip(ax,(L*12,L[::-1]*12,(L+L[::-1])*6),('蛇の並び','逆回り(鏡)','動かない見本\n(ひと組ごとに交互に逆)')): A.imshow(disk(lv),cmap='gray',vmin=0,vmax=255);A.set_title(t,fontsize=13);A.axis('off')
fig.savefig('figures/stimuli.png',dpi=130)
