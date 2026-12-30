"""図3〜5を ../data/networks.csv から作る。使い方: python make_results.py"""
import csv,os
import numpy as np
from scipy.stats import rankdata
from scipy.ndimage import gaussian_filter,map_coordinates
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation,PillowWriter
os.chdir(os.path.dirname(os.path.abspath(__file__)))
plt.rcParams.update({'font.family':'Noto Sans CJK JP','font.size':11,'text.color':'#191919','axes.labelcolor':'#444444','xtick.color':'#666666','ytick.color':'#666666','axes.edgecolor':'#cccccc','axes.spines.top':False,'axes.spines.right':False})
B,O='#257de0','#f47230'
# ---- 網の結果
R=list(csv.reader(open('../data/networks.csv',encoding='utf-8-sig')));Hd=R[0];R=R[1:];grp=np.array([r[0] for r in R]);D={h:np.array([float(r[j]) for r in R]) for j,h in enumerate(Hd) if j>1}
G=['公開50','前40','新40'];GN=dict(zip(G,('公開群(50個)','学習群1(40個)','学習群2(40個)')));w=D['蛇4段の回転'];il=abs(w);co=abs(D['見本の組の中の動き']);IX=[np.where(grp==q)[0] for q in G]
rho=lambda a,b:np.corrcoef(rankdata(a),rankdata(b))[0,1];rk=lambda v:(rankdata(v)-(len(v)+1)/2)/len(v)
pool=lambda f,h,I:np.corrcoef(np.concatenate([rk(f[i]) for i in I]),np.concatenate([rk(h[i]) for i in I]))[0,1]
rng=np.random.default_rng(3);bs=[[rng.choice(i,len(i)) for i in IX] for _ in range(3000)];pc=lambda v:np.percentile(v,[2.5,97.5])
fig,ax=plt.subplots(2,3,figsize=(11,7.4),sharex=True,sharey=True,layout='constrained');x=D['speed2 向']
for i,(y,col,n) in enumerate(((il,B,'蛇の並び\n錯視量'),(co,O,'静止対照\n応答の大きさ'))):
    for j,q in enumerate(IX):
        A=ax[i,j];A.grid(color='#efefef');A.set_axisbelow(True);A.set_xlim(.58,.93);s=w[q]>0
        if i: A.scatter(x[q],y[q],s=38,c=col,edgecolors='#fff',linewidths=1);A.set_xlabel('雲の動きの向きの正しさ(1が満点)')
        else:
            A.scatter(x[q][~s],y[q][~s],s=38,c=col,edgecolors='#fff',linewidths=1,label='錯視の向きが人と逆の網');A.scatter(x[q][s],y[q][s],s=42,facecolors='#fff',edgecolors='#191919',linewidths=1.5,label='錯視の向きが人と同じ網',zorder=3);A.set_title(GN[G[j]],fontsize=13)
        A.text(.03,.96,f'順位相関 {rho(x[q],y[q]):.2f}',transform=A.transAxes,va='top',fontsize=12)
        if j==0: A.set_ylabel(n,fontsize=12)
fig.legend(*ax[0,0].get_legend_handles_labels(),loc='outside upper right',ncols=2,frameon=False);fig.savefig('figures/fig3_scatter.png',dpi=150);plt.close(fig)
def forest(rows,fn,xl,size):
    fig,A=plt.subplots(figsize=size,layout='constrained');n=len(rows);pr=[]
    for k,(lab,a,ca,b_,cb) in enumerate(rows):
        y=n-1-k
        for v,ci_,dy,col,mk,l in ((a,ca,.14,B,'o','蛇の並び(錯視量)'),(b_,cb,-.14,O,'D','静止対照')):
            A.plot(ci_,[y+dy]*2,color=col,lw=2.2,solid_capstyle='round');A.scatter(v,y+dy,s=70,c=col,marker=mk,edgecolors='#fff',zorder=3,label=l if k==0 else None);A.text(1.0,y+dy,f'{v:.2f}',va='center',ha='right',fontsize=10.5,color='#191919')
        pr.append((lab,round(a,2),np.round(ca,2),round(b_,2),np.round(cb,2)))
    A.axvline(0,color='#999999',lw=1);A.set_yticks(range(n),[r[0] for r in rows][::-1],fontsize=12);A.tick_params(axis='y',colors='#191919',length=0);A.set_xlim(-.25,1.02);A.set_ylim(-.5,n-.5);A.set_xticks(np.arange(-.2,1,.2));A.grid(axis='x',color='#efefef');A.set_axisbelow(True);A.set_xlabel(xl);fig.legend(loc='outside upper right',ncols=2,frameon=False);fig.savefig(fn,dpi=150);plt.close(fig)
    for p in pr: print(*p)
rows=[]
for j,(f,l) in enumerate((('speed2 向','速さ2'),('scale6 向','細かい模様'),('speed2 向','速さ2'))):
    q=IX[j];z=D[f];e=[(rho(z[i[j]],il[i[j]]),rho(z[i[j]],co[i[j]])) for i in bs];e=np.array(e);rows.append((f'{GN[G[j]]}\n選ばれた指標: 雲の動きの向きの正しさ({l})',rho(z[q],il[q]),pc(e[:,0]),rho(z[q],co[q]),pc(e[:,1])))
forest(rows,'figures/fig4_heldout.png','残した一群での順位相関(横線は95%信頼区間)',(9.5,3.9))
rows=[]
for f,l in (('speed2 向','雲の動きの向きの正しさ(速さ2)'),('scale6 向','雲の動きの向きの正しさ(細かい模様)'),('noise0.1 向','雲の動きの向きの正しさ(雑音の中)'),('turn 向','雲の動きの向きの正しさ(折り返し)'),('rotate 向','雲の動きの向きの正しさ(回転)'),('speed1 大','雲の動きへの応答の大きさ(速さ1)'),('speed4 大','雲の動きへの応答の大きさ(速さ4)'),('still 誤動','静止した雲への誤った応答'),('flicker 誤動','ちらつきへの誤った応答')):
    e=np.array([(pool(D[f],il,i),pool(D[f],co,i)) for i in bs]);rows.append((l,pool(D[f],il,IX),pc(e[:,0]),pool(D[f],co,IX),pc(e[:,1])))
forest(rows,'figures/fig5_functions.png','130個の網での順位相関(横線は95%信頼区間)',(9.5,7.2))
