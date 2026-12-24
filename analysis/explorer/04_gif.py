"""動く GIF の時間構造: コマの長さ、コマ数、1周の長さ、コマ間変化の時間非対称"""
from common import *
from PIL import Image, ImageSequence
from multiprocessing import Pool
def job(t):
    pic,rel=t; o=dict(picture=pic)
    try:
        im=Image.open(DISK+rel); n=im.n_frames; o['n']=n; du=[]; fr=[]
        for k in range(min(n,240)):
            im.seek(k); du.append(im.info.get('duration',0)); g=im.convert('L').copy(); g.thumbnail((128,128)); fr.append(np.asarray(g,np.float32))
        du=np.array(du,float); eff=np.where(du<=10,100,du) # ブラウザは10ms以下を100msとして表示
        o.update(med=np.median(eff),mn=eff.min(),mx=eff.max(),uniq=len(np.unique(eff)),loop=eff.sum()*n/len(du),read=len(du))
        F=np.stack(fr); D=np.diff(np.concatenate([F,F[:1]]),axis=0); e=np.abs(D).mean((1,2)); o['chg_mean']=e.mean(); o['chg_cv']=e.std()/(e.mean()+1e-6)
        o['ton_skew']=float((D**3).mean()/((D**2).mean()**1.5+1e-6)); m=F.mean((1,2)); o['flick']=float(m.std())
        # コマ列の周期: 平均差で戻るまでのコマ数
        q=[np.abs(F-F[(np.arange(len(F))+s)%len(F)]).mean() if s else 9 for s in range(1,min(len(F),60))]; o['cyc']=int(np.argmin(q)+1) if q and min(q)<.25*max(q) else np.nan
        # 時間反転の非対称: 画素ごとの上昇/下降の速さの違い
    except Exception as e: o['err']=repr(e)[:100]
    return o
if __name__=='__main__':
    os.nice(10); m=load_meta(); d=m[(m.frames>1)&(m.ext=='gif')]
    with Pool(2) as P: R=pd.DataFrame(P.map(job,list(zip(d.picture,d.rel_path)),chunksize=8))
    R=R.merge(d[['picture','grp','K','fam','name','category_main','half','page','year']],on='picture'); R.to_csv(OUT+'gif.csv',index=False)
    print(len(R),R.err.notna().sum() if 'err' in R else 0)
