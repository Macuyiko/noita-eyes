import math
import time
import numpy as np
from common import digest,layout,monogram,score
from core import anneal
from structure import initial,LOW,HIGH

def fit(prefix,quad,p,seed,log=lambda x:None):
    arrays=[np.asarray(row,dtype=np.int64) for row in prefix];grams,counts,affected,sizes=layout(arrays);mono=monogram(sum(map(len,arrays)),p);started=time.monotonic();restarts=[]
    warm=initial(len(p),p,seed);anneal(grams,counts,affected,sizes,quad,mono,p,warm,LOW,HIGH,0,seed);log('WARMUP_EXIT')
    for i in range(8):
        if time.monotonic()-started>=600:return dict(status='UNKNOWN_TIMEOUT',restarts=restarts,seconds=time.monotonic()-started)
        init=initial(len(p),p,seed+i);value,key,accepted,invalid=anneal(grams,counts,affected,sizes,quad,mono,p,init,LOW,HIGH,500000,seed+i)
        checked=score([key[row] for row in arrays],quad,p);assert math.isclose(value,checked['total'],abs_tol=1e-5)
        restarts.append(dict(index=i,seed=seed+i,initial_key_sha256=digest(init.tolist()),mapping=key.tolist(),key_sha256=digest(key.tolist()),score=checked,accepted=int(accepted),invalid_totality=int(invalid),proposals=500000));log('RESTART_'+str(i)+'_EXIT')
    selected=max(range(8),key=lambda i:restarts[i]['score']['total']);key=restarts[selected]['mapping']
    return dict(status='HEURISTIC_CANDIDATE',mapping=key,key_sha256=digest(key),selected_restart=selected,restarts=restarts,training_score=restarts[selected]['score'],selection='firsthighesttrainingobjectiveonly',seconds=time.monotonic()-started,global_optimum=False)
