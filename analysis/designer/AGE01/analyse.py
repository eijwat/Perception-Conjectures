"""AGE01: PLAN.md のとおり"""
import json,glob,numpy as np,pandas as pd
D=pd.concat([pd.DataFrame(json.load(open(p))) for p in sorted(glob.glob('data/analysis/age01/n*.json'))]); D['v']=D.v.astype(float)
SL,CO=['slow0.03','slow0.01','slow0.003'],['con0.1','con0.03','con0.01']; rng=np.random.default_rng(0)
B=D[D.kind=='base'].set_index('net'); G=D.groupby(['kind','net','v'])
MN=D.drop(columns='seed').groupby(['kind','net','v']).mean().reset_index()
MN['A48']=(MN.ring48o-MN.ring48m)/2; MN['A207']=(MN.ring207o-MN.ring207m)/2; BB=MN[MN.kind=='base'].set_index('net')
use=[n for n in BB.index if BB.W[n]>=.002]
pick={n:[min(c,key=lambda k:abs(np.log(max(abs(BB[k][n]),1e-12)/BB.W[n]))) for c in(SL,CO)] for n in BB.index}
def at(n,kind,key,cols,T):
    """key の比がはじめて T になる所での cols の比。届かない/発散は文字で返す"""
    g=MN[(MN.kind==kind)&(MN.net==n)].sort_values('v',ascending=kind in('blur','noise','tau')); r=lambda c:np.r_[1.,(g[c]/BB[c][n]).values]
    m=r(key); 
    for j in range(1,len(m)):
        if not np.isfinite(m[j]) or m[j]>3: return '発散'
        if m[j]<=T: w=(m[j-1]-T)/(m[j-1]-m[j]); return [float(np.clip(r(c)[j-1]*(1-w)+r(c)[j]*w,-1,3)) for c in cols]
    return '届かず'
def boot(x,q=99.4): x=np.asarray(x); b=np.median(x[rng.integers(len(x),size=(10000,len(x)))],1); return np.median(x),*np.percentile(b,[(100-q)/2,100-(100-q)/2])
def table(key,T,wc='W'):
    print(f'\n■ {key} の比が {T} の所、錯視={wc}')
    for k in['lum','con','blur','noise','tau','inh','exc','all']:
        z={n:at(n,k,key,[wc,*pick[n],'cos','gain','rot'],T) for n in use}; bad=[v for v in z.values() if isinstance(v,str)]; Z=np.array([v for v in z.values() if not isinstance(v,str)])
        if len(Z)<10: print(f'{k:6s} 使えた網 {len(Z)} 届かず {bad.count("届かず")} 発散 {bad.count("発散")} → 決められない',np.median(Z,0).round(2) if len(Z) else ''); continue
        a,b=boot(Z[:,0]-Z[:,1]),boot(Z[:,0]-Z[:,2]); w=boot(Z[:,0])
        v='錯視だけ先に消える' if a[0]<=-.2 and b[0]<=-.2 and a[2]<0 and b[2]<0 and w[0]<=.5 else '錯視のほうが残る' if a[0]>=.2 and b[0]>=.2 and a[1]>0 and b[1]>0 else '小さい答えは何でも' if w[2]<T and a[1]<=0<=a[2] and b[1]<=0<=b[2] else '決められない'
        f=lambda q:'%.2f [%.2f, %.2f]'%q; print(f'{k:6s} n={len(Z)} (届かず{bad.count("届かず")} 発散{bad.count("発散")}) 錯視 {f(w)} 遅 {np.median(Z[:,1]):.2f} 薄 {np.median(Z[:,2]):.2f} 差:遅 {f(a)} 差:薄 {f(b)} | cos {np.median(Z[:,3]):.2f} 流れ {np.median(Z[:,4]):.2f} 回転 {np.median(Z[:,5]):.2f} → {v}')
if __name__=='__main__':
    print('網',len(BB),'使う網',len(use),use); print(BB[['W','A48','A207','rot','full',*SL,*CO,'gain','cos']].round(4).to_string()); print('選んだ対照',{n:pick[n] for n in use})
    table('rot',.7); table('gain',.7); table('rot',.5); table('rot',.7,'A48'); table('rot',.7,'A207')
    print('\n■ 段ごとの比の中央値(使う網の全部)')
    P=MN[MN.net.isin(use)&(MN.kind!='base')].copy(); P['slow']=[r[pick[r.net][0]]/BB[pick[r.net][0]][r.net] for _,r in P.iterrows()]; P['thin']=[r[pick[r.net][1]]/BB[pick[r.net][1]][r.net] for _,r in P.iterrows()]
    for c in('W','rot','gain','cos'): P[c+'_r']=P[c]/P.net.map(BB[c])
    print(P.groupby(['kind','v'])[['W_r','slow','thin','rot_r','gain_r','cos_r']].median().round(2).to_string())
    S=D[(D.kind=='noise')&D.net.isin(use)]; s=S.groupby(['net','v'])[['W','rot',*SL,*CO]].agg(['mean','std']); print('\n■ 雑音: 平均/種ごとのSD(対には同じ雑音)の中央値')
    o=[(v,*[np.median([s[c]['mean'][n,v]/s[c]['std'][n,v] for n in use]) for c in('W','rot')],*[np.median([s[pick[n][j]]['mean'][n,v]/s[pick[n][j]]['std'][n,v] for n in use]) for j in(0,1)]) for v in(.3,.6,1.,1.5)]; print(pd.DataFrame(o,columns=['雑音','W','回転','遅','薄']).round(1).to_string(index=False))
