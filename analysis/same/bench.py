"""55番で学習の速さを測る。引数: 名前 種 回数"""
import sys,time,logging,torch,numpy as np
from hydra import compose,initialize_config_dir
import flyvis
from datamate import set_root_context
from flyvis.solver import MultiTaskSolver
from flyvis_cli.training.train_single import prepare_config
name,seed,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
torch.manual_seed(seed);np.random.seed(seed)
with initialize_config_dir(flyvis.__path__[0]+'/config',version_base='1.1'):
    a=compose('solver.yaml',overrides=[f'ensemble_and_network_id={name}','task_name=flow',"description='bench'",f'network.node_config.bias.seed={seed}',f'task.n_iters={N}'])
c=prepare_config(a);t=time.time()
with set_root_context(flyvis.results_dir):
    s=MultiTaskSolver(config=c);print('準備',round(time.time()-t,1),'1周の束',len(s.task.train_data),flush=True)
    if len(sys.argv)>4:
        from fast import Fast
        f=Fast(s.network);o=s.network.forward;s.network.forward=lambda x,dt,state=None,as_states=False:(o(x,dt,state,as_states) if state is None or as_states else f(x,dt,state))
    s.checkpoint=lambda:None;torch.cuda.synchronize();t=time.time();s.train(initial_checkpoint=False);torch.cuda.synchronize()
print('学習と最後の試験',round(time.time()-t,1),'秒',N,'回。loss 初め/終わり',np.mean(s.dir.loss[:20]).round(3),np.mean(s.dir.loss[-20:]).round(3),'最大メモリMB',torch.cuda.max_memory_allocated()//2**20,'学習だけ',float(s.dir.time_trained[()]))
