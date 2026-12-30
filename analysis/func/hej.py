import sys
s=open('analysis/func/flip12j.py').read().split("    print(lab,'線'")[0]
exec(s+'''
    H=np.stack([np.load(f'data/analysis/func/he/{k}{i:02d}.npy') for i in ids]);t=((H[:,:,0]*-cy-H[:,:,1]*cx)/np.maximum(rr,1))[:,:,M0].mean(2).reshape(n,2,4)
    g3=(t[:,:,0]-t[:,:,1]).mean(1)/2;g12=(t[:,:,2]-t[:,:,3]).mean(1)/2;ok=g3>0;nl=g/np.maximum(g3/3,1e-9);ok2=g12>0;nl2=g/np.maximum(g12/12,1e-9)
    print(lab,'線',th0,'利き3度 中央',np.median(g3).round(4),'正',ok.sum(),'12度',np.median(g12).round(4),'正',ok2.sum(),'/',n,'打ち消す速さ 中央',np.median(nl[ok]).round(1),np.median(nl2[ok2]).round(1),'度/秒')
    print('  利き3と|c|',S(g3,g),ci(lambda j:R(g3[j],g[j])),'利き12と|c|',S(g12,g),'| 利きと打ち消す速さ 3度',S(g3[ok],nl[ok]),'12度',S(g12[ok2],nl2[ok2]))
    print('  機能(速さ2の向き)と 利き3',S(x,g3),'利き12',S(x,g12),'打ち消す速さ3',S(x[ok],nl[ok]),'12',S(x[ok2],nl2[ok2]))
''',globals())
