"""FlyVis を呼ぶ小さな道具。刺激の作り方と A の測り方は arXiv 2612.02908 の方法の節に合わせた。"""
import warnings;warnings.filterwarnings('ignore')
import logging;logging.disable(logging.WARNING)
import numpy as np,torch
from flyvis.network import NetworkView
from flyvis.datasets.rendering import BoxEye
EYE=BoxEye(extent=15,kernel_size=13)
def rc():
    c=EYE.receptor_centers;c=c.cpu().numpy() if hasattr(c,'cpu') else np.array(c)
    c=c.reshape(-1,2).astype(float);return c-c.mean(0)      # 行(下向き), 列(右向き)
def ring(levels,rep,n=382,ri=55/2,ro=191,phase=0.):
    y,x=np.mgrid[:n,:n]-(n-1)/2;r=np.hypot(x,y);th=np.degrees(np.arctan2(y,x))%360   # y下向きなので増える向き=時計回り
    k=len(levels)*rep;s=(((th-phase)%360)/(360/k)).astype(int)%len(levels)
    im=np.array(levels,float)[s]/255;im[(r>ro)|(r<ri)]=1.;return im
def render(ims):
    t=torch.tensor(np.array(ims),dtype=torch.float32)[:,None];o=EYE(t);return o.reshape(len(ims),1,1,-1)
def load(i):
    nv=NetworkView(f'flow/0000/{i:03d}');net=nv.init_network();dec=nv.init_decoder()['flow'];net.eval();dec.eval();return net,dec
@torch.no_grad()
def run(net,dec,mov,dt=.02):
    st=net.fade_in_state(1.0,dt,mov[:,0]);a=net.simulate(mov,dt,initial_state=st);return a,dec(a)
def tang(flow):
    c=rc();dy,dx=c[:,0],c[:,1];r=np.hypot(dx,dy);m=(r>=.14*r.max())&(r<=.98*r.max())
    f=flow[:,10:].mean(1).cpu().numpy();u,v=f[:,0],-f[:,1]     # y下向きの座標での v
    return ((u*(-dy/np.where(r>0,r,1))+v*(dx/np.where(r>0,r,1)))[:,m]).mean(1)
