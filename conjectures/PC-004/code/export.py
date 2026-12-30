"""PC-004 のフォルダーの表を作る。130個の網 × (錯視の量など5つ + 機能79)。"""
import csv
s=open('analysis/func/flip12j.py').read().split("    print(lab,'線'")[0]
exec(s.replace("l0=np.zeros(len(QQ))","l0=(np.full(50,np.nan) if k=='p' else np.array([float(np.load(f'data/analysis/same_new/S{i:04d}.npz')['loss']) for i in ids]))")+'''
    G=globals().setdefault('ROW',[]);oldW=wp if k=='p' else [(lambda A:(A[1]-A[0])/2)(np.load(f'data/analysis/same_new/S{i:04d}.npz')['A'][0].astype(float)) for i in ids]
    for r,i in enumerate(ids): G.append([lab,f'{k}{i:02d}',QQ[r,2],QQ[r,0],QQ[r,1],QQ[r,3],oldW[r],*M[r]])
''',globals())
D='conjectures/PC-004/data/';w=csv.writer(open(D+'networks.csv','w',encoding='utf-8-sig'))
w.writerow(['組','網','蛇4段の回転','見本の組の中の動き','見本の局所の大きさ','蛇の局所の大きさ','蛇3段の回転W',*K]);w.writerows([[f'{v:.6g}' if not isinstance(v,str) else v for v in r] for r in ROW])
np.savez_compressed(D+'disk_flow.npz',flow=np.stack([np.load(f'data/analysis/func/flip12/{r[1]}.npy') for r in ROW]).astype('f4'),net=[r[1] for r in ROW],rc=c)
print(len(ROW),len(ROW[0]))
