import random,sys,time
import numpy as np
import kernel,optimizer
from common import *
path=Path(sys.argv[1]);folder=path.parent;start=time.monotonic();data=read(path);assert set(data)=={'rows','ring','seed'} and data['ring']==ring() and len(data['rows'])==9 and sum(map(len,data['rows']))==688
rows,labels=canonical(data['rows']);C=kernel.counts(rows);assert C.sum()==679;k=kernel.stationary(data['ring']);q0,eigen=kernel.spectral(C,k['H']);np.savez(folder/'kernel.npz',counts=C,P=k['P'],pi=k['pi'],H=k['H'],W=k['W']);save(folder/'spectral.json',dict(q=q0.tolist(),labels=labels,**eigen))
# Warm compilation occurs before restart time accounting, within parent limit.
optimizer.anneal(np.zeros((3,3),np.int64),np.zeros(3),np.arange(3,dtype=np.int64),1,1)
G=[next(d for d in range(1,115) if data['ring'][(p-d)%114]==data['ring'][p]) for p in range(114)];profiles=[];candidates=[]
for restart in range(8):
    if time.monotonic()-start>=90:raise TimeoutError('UNKNOWN_WORKER_RESTART_WALL_LIMIT')
    rng=random.Random(seed(f"{data['seed']}|initial|{restart}"));initial=q0.copy() if restart==0 else np.array(rng.sample(range(83),83),dtype=np.int64);state=seed(f"{data['seed']}|proposals|{restart}")&0xffffffff or 1
    current,best,total,bestscore,terminal,accepted,_,_=optimizer.anneal(C,k['W'],initial,state,250000);fresh=float(optimizer.score(C,k['W'],best));assert abs(fresh-bestscore)<1e-5
    profiles.append(dict(restart=restart,initial=initial.tolist(),best=best.tolist(),final=current.tolist(),fresh_score=fresh,accumulated_best=float(bestscore),accumulated_final=float(total),proposal_seed=state,terminal_rng=int(terminal),accepted=int(accepted),steps=250000))
    for shift in range(83):
        q=(best+shift)%83;invalid=0;squared=0
        for row in rows:
            op=0;ip=0
            for raw in row:
                d=(int(q[raw])-op)%83 or 83;ip=(ip+d)%114;excess=max(0,d-G[ip]);invalid+=int(excess>0);squared+=excess*excess;op=int(q[raw])
        candidates.append(dict(restart=restart,shift=shift,invalid=invalid,squared_excess=squared,score=fresh))
winner=min(candidates,key=lambda c:(c['invalid'],c['squared_excess'],-c['score'],c['restart'],c['shift']));canonq=(np.array(profiles[winner['restart']]['best'])+winner['shift'])%83;q=[int(canonq[labels.index(v)]) for v in range(83)]
save(folder/'profiles.json',profiles);save(folder/'candidates.json',candidates)
result=dict(status='HEURISTIC_CANDIDATE',q=q,key_sha256=digest(q),selected=winner,proposals=2000000,seconds=time.monotonic()-start,stationary_iterations=k['iterations'],stationary_residual=k['residual'],input_sha256=sha(path),hashes={f:sha(folder/f) for f in ['kernel.npz','spectral.json','profiles.json','candidates.json']},code={f:sha(HERE/f) for f in ['PROTOCOL.md','common.py','kernel.py','optimizer.py','worker.py']},global_optimum=False)
print(json.dumps(result,separators=(',',':')),flush=True)
