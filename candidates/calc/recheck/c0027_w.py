import sys; sys.argv=['x']
src=open('c0027_additive.py').read().split('# m,n,k')[0]; exec(src)
print('W の区間(300人、4錯視、信頼性0.5/0.6)と、前提の線ちょうどの床を含む場合')
for m in('const','late'):
    W=[stats(np.cov(np.hstack(data(m,300,4,.5,.5,2.5,.04,.5)).T),4)[4] for _ in range(1000)]
    print(m,'W 中央値 %.2f [%.2f, %.2f]'%tuple(np.percentile(W,[50,2.5,97.5])))
print('利得 G ごとの対立説(後から加わるものなし)の真の値: r10=0.5, L=1')
for G in(1.5,2,2.5,3,4): print(f'G={G} r500={.5/(.5+.5*G*G):.2f} 分散比={.5+.5*G*G:.2f} W={(.5+.5*G)/np.sqrt(.5+.5*G*G):.2f}')
print('短い光の成分と残る成分が半々に混ざる場合: L=0.5')
