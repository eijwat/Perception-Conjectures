"""網を学習させる。引数: 受け持ち番号 受け持ちの数 はじめの番号 終わりの番号 止める回数
もとの作り方のまま(学習率の予定も25万回用)。ちがうのは torch と numpy の種だけ。公開の50個と同じく bias の種は0。"""
import sys,os,logging,torch,numpy as np,time,shutil
from hydra import compose,initialize_config_dir
import flyvis
from datamate import set_root_context
from flyvis.solver import MultiTaskSolver
from flyvis_cli.training.train_single import prepare_config
logging.disable(logging.INFO)
w,W,lo,hi,STOP=map(int,sys.argv[1:6])
class Stop(Exception): pass
def one(i):
    done=f'{flyvis.root_dir}/done_{i:04d}'
    if os.path.exists(done): return
    torch.manual_seed(1000+i);np.random.seed(1000+i)
    with initialize_config_dir(flyvis.__path__[0]+'/config',version_base='1.1'):
        a=compose('solver.yaml',overrides=[f'ensemble_and_network_id=0100/{i:04d}','task_name=flow',f"description='same behaviour, seed {1000+i}'",'delete_if_exists=true'])
    c=prepare_config(a);t=time.time()
    with set_root_context(flyvis.results_dir):
        s=MultiTaskSolver(config=c,delete_if_exists=True);L=len(s.task.train_data);s.config.scheduler.chkpt_every_epoch=max(1,round(5000/L));o=s.checkpoint;seen=[-1]
        def ck():
            if s.iteration==seen[0]: return
            seen[0]=s.iteration;o();print(time.strftime('%m-%d %H:%M'),'網',i,'回',s.iteration,'検証の誤差',round(float(s.dir.validation.loss[-1]),4),'経過分',round((time.time()-t)/60,1),flush=True)
            if s.iteration>=STOP: raise Stop
        s.checkpoint=ck
        try: s.train()
        except Stop: open(done,'w').write(str(s.iteration))
        except OverflowError as e: print('網',i,'発散',e,flush=True);open(done,'w').write('exploded')
for i in range(lo+w,hi,W): one(i)
