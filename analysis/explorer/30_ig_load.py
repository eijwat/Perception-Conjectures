"""公開データ Illusion Game (Makowski ら) の読みこみ。正答の向きを+にそろえる: d=物理の差(>0), s=錯視の強さ(+:正答をさまたげる向き)"""
from common import *
D=ROOT+'data/literature/illusiongame/'
C=['P','ill','trial','block','s','d','err','rt']
def val():
    x=pd.concat([pd.read_csv(D+f'IllusionGameValidation_data_study2_part{k}.csv',low_memory=False) for k in(1,2)],ignore_index=True); x['P']='V'+x.Participant; return x.rename(columns=dict(Illusion_Type='ill',Trial='trial',Block='block',Illusion_Strength='s',Illusion_Difference='d',Error='err',RT='rt'))
def rel():
    o=[]
    for k in('illusion1','illusion2'):
        x=pd.read_csv(D+f'IllusionGameReliability_data_preprocessed_{k}.csv',low_memory=False); x['P']='R'+x.Participant; x['ses']=k; o.append(x)
    x=pd.concat(o).rename(columns=dict(Illusion_Type='ill',Trial='trial',Block='block',Illusion_Strength='s',Illusion_Difference='d',Error='err',RT='rt')); x['rt']*=1000; return x
def com():
    x=pd.concat([pd.read_csv(D+f'IllusionGameComputational_data_illusion_part{k}.csv',low_memory=False) for k in(1,2,3)]); return x.rename(columns=dict(Participant='P',Illusion_Type='ill',Trial='trial',Block='block',Illusion_Strength='s',Illusion_Difference='d',Error='err',RT='rt'))
if __name__=='__main__':
    for n,f in(('val',val),('rel',rel),('com',com)):
        x=f(); print('##',n,len(x),x.P.nunique()); 
        if n=='com': print(x.groupby('Dataset').agg(n=('P','size'),P=('P','nunique'),ill=('ill',lambda v:list(v.unique()))).to_string())
        for i,g in x.groupby('ill'): print(i,len(g),g.P.nunique(),'d',np.unique(g.d.abs().round(4)).size,round(g.d.abs().min(),3),round(g.d.abs().max(),3),'負d',round((g.d<0).mean(),2),'s',np.unique(g.s.round(3)).size,g.s.min().round(2),g.s.max().round(2),'err s<0,>0:',round(g.err[g.s<0].mean(),3),round(g.err[g.s>0].mean(),3),'s*sgn(d):',round(g.err[g.s*np.sign(g.d)<0].mean(),3),round(g.err[g.s*np.sign(g.d)>0].mean(),3),'RT',round(g.rt.median(),3))
