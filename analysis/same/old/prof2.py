import sys,time,logging,torch,numpy as np
exec(open('bench.py').read().split("c=prepare_config(a)")[0].replace("sys.argv[1],int(sys.argv[2]),int(sys.argv[3])","'prof/%d'%int(time.time()),0,60"))
logging.disable(50);c=prepare_config(a);acc={}
def wrap(o,n,lab):
    f=getattr(o,n)
    def g(*x,**k):
        torch.cuda.synchronize();t=time.time();r=f(*x,**k);torch.cuda.synchronize();acc[lab]=acc.get(lab,0)+time.time()-t;return r
    setattr(o,n,g)
with set_root_context(flyvis.results_dir):
    s=MultiTaskSolver(config=c);s.checkpoint=lambda:None
    wrap(s.network,'forward','網の前向き');wrap(s.network,'steady_state','定常');wrap(torch.Tensor,'backward','後ろ向き(罰も)');wrap(s.optimizer,'step','更新');wrap(s.decoder['flow'],'forward','読み手')
    wrap(type(s.penalty),'activity_penalty_step','罰: 活動');wrap(type(s.penalty),'param_penalty_step','罰: 値')
    d=type(s.task.dataset);wrap(d,'__getitem__','データ')
    t=time.time();s.train(initial_checkpoint=False);T=time.time()-t
n=s.iteration;print('1回 ms',round(T/n*1000,1),{k:round(v/n*1000,1) for k,v in acc.items()})
