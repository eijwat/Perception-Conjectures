"""まわりとの差→明暗→HRC。1列ずつ、2.5msでなく5msきざみ。全タイル。"""
import numpy as np,itertools
Z=np.load('data/analysis/tiles/tiles.npz');R=Z['R'];mir=Z['mir'];s=np.repeat(.8*(R.astype('f4')-.5),12,1)       # 1こま60ms=12きざみ, 周期48
T=48;f=np.fft.fftfreq(T,.005)*2*np.pi;S=np.fft.fft(s,axis=1);ro=lambda x,k:np.roll(x,k,2);re=lambda x:np.maximum(x,0)
def run(c,tl,th,ts,w,dc):
    lp=lambda t:1/(1+1j*f*t);sur=(ro(S,1)+ro(S,-1))/2*lp(ts)[None,:,None];Y=(S-c*sur)*(1-dc*lp(th))[None,:,None];x=np.fft.ifft(Y,axis=1).real;o=0
    for sg,g in ((1,1),(-1,w)): r=re(sg*x);d=np.fft.ifft(np.fft.fft(r,axis=1)*lp(tl)[None,:,None],axis=1).real;o=o+g*(ro(d,1)*r-ro(d,-1)*r).mean((1,2))
    return (o-o[mir])/2
P=list(itertools.product((0,.5,1),(.02,.05,.15),(.05,.2),(.005,.03,.1),(.5,1,2),(.5,1)))
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(8) as p: M=np.array(p.starmap(run,P),'f4')
    np.savez('data/analysis/tiles/model2.npz',M=M,P=np.array(P));print(M.shape)
