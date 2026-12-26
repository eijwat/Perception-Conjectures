import sys,time,logging,torch,numpy as np
exec(open('bench.py').read().split("c=prepare_config(a)")[0].replace("sys.argv[1],int(sys.argv[2]),int(sys.argv[3])","'prof/%d'%int(time.time()),0,40"))
logging.disable(50);c=prepare_config(a);acc={}
def wrap(o,n,lab):
    f=getattr(o,n)
    def g(*x,**k):
        torch.cuda.synchronize();t=time.time();r=f(*x,**k);torch.cuda.synchronize();acc[lab]=acc.get(lab,0)+time.time()-t;return r
    setattr(o,n,g)
with set_root_context(flyvis.results_dir):
    s=MultiTaskSolver(config=c);s.checkpoint=lambda:None
    s.train(initial_checkpoint=False);s.task.n_iters=100
    from torch.profiler import profile,ProfilerActivity as PA
    with profile(activities=[PA.CPU,PA.CUDA]) as pr: s.train(initial_checkpoint=False)
print(pr.key_averages().table(sort_by='self_cuda_time_total',row_limit=14,max_name_column_width=40)[:6000]);print(pr.key_averages().table(sort_by='self_cpu_time_total',row_limit=8,max_name_column_width=40)[:4000])
