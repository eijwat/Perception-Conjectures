"""色の直角成分の符号の意味を、合成した「蛇の回転」配列(黒→青→白→黄)で確かめる"""
import importlib
from common import *
b=importlib.import_module('05_biphase'); f2=b.f2; from scipy import ndimage as nd
def mk(cols,p=40,rev=False):
    k=(np.arange(300)//(p//len(cols)))%len(cols); r=np.array(cols,np.uint8)[k]; 
    if rev: r=r[::-1]
    im=np.broadcast_to(r,(300,300,3)); _,L,a,bb=f2.lab(im); return [nd.gaussian_filter(np.array(z,dtype=np.float32),.8) for z in(L,a,bb)]
def show(n,cols,**k):
    L,a,bb=mk(cols,**k); q=b.tiles(L,a,bb,128,np.random.RandomState(0)); s=np.nanmean(q,0); print(n.ljust(26),f'S={s[2]:+.2f} |A|={s[3]:.2f} a in/qu {s[4]:+.2f}/{s[5]:+.2f} b in/qu {s[6]:+.2f}/{s[7]:+.2f}')
    l=L[150]; from scipy.signal import hilbert; x=l[20:260]-l[20:260].mean(); print(' '*26,'右向き(配列順)の A の符号:',np.sign((np.imag(hilbert(x))**3).mean()))
K,B,W,Y=(0,0,0),(0,0,255),(255,255,255),(255,255,0)
show('黒→青→白→黄',[K,B,W,Y]); show('同じ、左右逆',[K,B,W,Y],rev=True); show('黒→黄→白→青(色だけ入替)',[K,Y,W,B]); show('黒→灰→白→灰(白黒)',[K,(90,)*3,W,(200,)*3]); show('黒→紫→白→黄緑',[K,(130,0,160),W,(190,220,0)]); show('黒青白黄(2相)',[B,Y])
