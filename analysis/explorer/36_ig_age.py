"""年齢と錯視の量・速さ(val)。人の間の「遅い=小さい」が年齢差にも当てはまるかの記述。計画の外"""
import importlib
from common import *
from scipy.stats import spearmanr
g0=importlib.import_module('30_ig_load'); v=g0.val().groupby('P').agg(Age=('Age','first')); R=pd.read_csv(OUT+'ig_person.csv').groupby(['P','ill'])[['ba','lr','loga']].mean().reset_index().merge(v,on='P'); print(v.Age.describe().round(1).to_dict())
for i,g in R.groupby('ill'): 
    r=lambda a,b:spearmanr(g[a],g[b])[0]; ab,al,bl=r('ba','Age'),r('lr','Age'),r('ba','lr'); print(i.ljust(20),f'年齢×錯視 {ab:+.2f} 年齢×遅さ {al:+.2f} 年齢×錯視(速さを除く) {(ab-al*bl)/((1-al**2)*(1-bl**2))**.5:+.2f}')
