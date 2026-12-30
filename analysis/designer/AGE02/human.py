"""人の蛇の回転の強さの表(Atala-Gérard & Bach 2017、figshare 3804318。再配布しない)。g1=黒の次、g2=白の次の灰色(輝度の割合)。正=ふつうの向き。"""
import pandas as pd,numpy as np
def load():
    d=pd.read_excel('data/literature/figshare_3804318/rawDataAnonymised.xlsx');d['v']=np.where(d.direction.astype(str).str.strip()=='l',d.v_end,-d.v_end);s=d.grey11>d.grey21
    d['a']=np.where(s,d.grey21,d.grey11).round(4);d['b']=np.where(s,d.grey11,d.grey21).round(4);d['v']=np.where(s,-d.v,d.v);return d
def table(ids): 
    d=load();d=d[d.id.isin(ids)&(d.a<d.b)];return d.groupby(['id','a','b']).v.mean().unstack(0)
if __name__=='__main__':
    for n,i in (('1',[0]),('2',range(1,10)),('3',range(10,21))): t=table(list(i));print('実験',n,'人',t.shape[1],'組',len(t));print(t.mean(1).round(2).to_string() if len(t)<20 else t.mean(1).describe())
    from scipy.stats import spearmanr
    for i in (range(1,10),range(10,21)):
        t=table(list(i)).dropna();m=t.values;print('一人と残りの平均の順位相関',[round(float(spearmanr(m[:,k],np.delete(m,k,1).mean(1))[0]),2) for k in range(m.shape[1])])
