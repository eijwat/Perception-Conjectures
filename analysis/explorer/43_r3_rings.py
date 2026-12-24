"""橙と緑の輪(作者「謎」): 輝度だけを使う標準の説明(低い対比ほど応答が遅い→運動エネルギー)で、左右の図の向きが両方当たるか。
画像は読むだけ。各輪を円周に開く。＋=時計回り。報告: 左上と右下=時計回り、右上と左下=反時計回り(左右の図とも)"""
import sys,sqlite3,numpy as np,warnings; warnings.filterwarnings('ignore'); sys.path.insert(0,'/home/deephp/Claude/Perception-Conjectures')
from PIL import Image; from scipy.ndimage import map_coordinates as mc; from tools.models import motion as M; from tools.stimuli import Stimulus
c=sqlite3.connect('file:/home/deephp/Claude/illusions/work/illusions.db?mode=ro',uri=True); d,p=c.execute("select m.disk,m.rel_path from items i join images m on m.sha256=i.image_sha256 where i.id=22293").fetchone()
b=np.array(Image.open(f'/run/media/deephp/{d}/illusions/{p}').convert('RGB'))/255.; b=np.where(b<=.04045,b/12.92,((b+.055)/1.055)**2.4); H,W=b.shape[:2]
ch={'輝度':[.2126,.7152,.0722],'L錐体':[.3139,.6395,.0465],'M錐体':[.1553,.7579,.0867],'赤−緑(L−M)':[.1586,-.1184,-.0402]}
for nm,w in ch.items():
    for dark in((1.,'明るい所'),(0,'暗い所(桿体寄り: 緑青に高感度)')) if nm=='輝度' else ((1.,''),):
        ww=np.array(w) if dark[0] else np.array([.02,.6,.38]); L=b@ww
        for side,x0 in(('左の図',0),('右の図',W//2)):
            r=[]
            for pos,cx,cy,rep in(('左上',.25,.25,1),('右上',.75,.25,-1),('左下',.25,.75,-1),('右下',.75,.75,1)):
                X=x0+cx*W/2; Y=cy*H; th=np.linspace(0,2*np.pi,360,endpoint=False); rr=np.linspace(.08*H,.2*H,24); U=mc(L,[Y+rr[:,None]*np.sin(th),X+rr[:,None]*np.cos(th)],order=1) # 右=時計回り(画面のyは下向き)
                U=np.concatenate([U[:,-60:],U,U[:,:60]],1); s=Stimulus('ring',U,20.); v=[M.net_motion(M.latency_movie(s),0.,sf=sf) for sf in(.5,1.,2.)]; r.append((pos,rep,[round(q,2) for q in v]))
            print(nm,dark[1],side,[(a,'報告'+('時計' if q>0 else '反時計'),z) for a,q,z in r])
