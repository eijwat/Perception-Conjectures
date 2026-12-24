"""第4回: 生のデータを眺める。眺める分と確かめる分を、中を開く前に決める。
単位は研究室(ファイル名の筆頭著者)。sha256('round4:'+著者) の先頭が偶数=眺める、奇数=確かめる。向きを再現する課題は記録番号で同じ規則。
確かめる分は取得もしない。"""
import re,hashlib,json
L=[l.split() for l in open('/tmp/claude-1000/s/935508698358/scratchpad/explorer/cdb.txt') if l.strip().startswith('data_') and '.csv' in l]
h=lambda k: int(hashlib.sha256(('round4:'+k).encode()).hexdigest(),16)%2
o={'confdb':{'見':[],'確':[]},'zenodo':{'見':[],'確':[]}}
for n,s,u in L: o['confdb']['確' if h(n.split('_')[1].lower()) else '見'].append([n,int(s),u])
for z in('7940513','4632855','5158542','12515047','12699374','4362291'): o['zenodo']['確' if h(z) else '見'].append(z)
json.dump(o,open('gaze_split.json','w'),ensure_ascii=False,indent=0)
for a in o: print(a,{b:(len(v),v if a=='zenodo' else sum(x[1] for x in v)//10**6) for b,v in o[a].items()})
