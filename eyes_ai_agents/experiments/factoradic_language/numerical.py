import hashlib
import json
import math
import time
import numpy as np
from primitives import anneal

def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def layout(segments):
    grams=np.array([row[j:j+4] for row in segments for j in range(len(row)-3)],dtype=np.int64).reshape(-1,4)
    counts=np.bincount(np.concatenate(segments),minlength=60).astype(np.int64);affected=np.zeros((60,len(grams)),dtype=np.int64);sizes=np.zeros(60,dtype=np.int64)
    for label in range(60):
        ids=np.flatnonzero(np.any(grams==label,axis=1));sizes[label]=len(ids);affected[label,:len(ids)]=ids
    return grams,counts,affected,sizes
def monogram(length,p):
    result=np.zeros((len(p),length+1),dtype=np.float64);counts=np.arange(1,length+1,dtype=np.float64)
    result[:,1:]=-counts[None,:]*np.log(counts[None,:]/(length*p[:,None]));return result
def score(decoded,quad,p):
    size=len(p);a=[np.asarray(row,dtype=np.int64) for row in decoded];g=np.array([row[j:j+4] for row in a for j in range(len(row)-3)],dtype=np.int64).reshape(-1,4)
    codes=((g[:,0]*size+g[:,1])*size+g[:,2])*size+g[:,3];markov=float(np.sum(quad[codes]));counts=np.bincount(np.concatenate(a),minlength=size);N=int(sum(counts));present=counts>0
    prior=-float(np.sum(counts[present]*np.log(counts[present]/(N*p[present]))))
    return dict(total=markov+prior,markov=markov,monogram_prior=prior,chars=N,windows=len(g),per_character=(markov+prior)/N)
def fit(prefix,quad,p,seed,log=lambda x:None):
    arrays=[np.asarray(row,dtype=np.int64) for row in prefix];grams,counts,affected,sizes=layout(arrays);mono=monogram(sum(map(len,arrays)),p);started=time.monotonic();restarts=[]
    # Zero-proposal warmup only; never an optimization candidate.
    anneal(grams,counts,affected,sizes,quad,mono,p,0,0);log('WARMUP_EXIT')
    for i in range(8):
        if time.monotonic()-started>=600:return dict(status='UNKNOWN_TIMEOUT',restarts=restarts,seconds=time.monotonic()-started)
        value,key,accepted=anneal(grams,counts,affected,sizes,quad,mono,p,250000,seed+i)
        checked=score([key[row] for row in arrays],quad,p);assert math.isclose(value,checked['total'],abs_tol=1e-5)
        restarts.append(dict(index=i,seed=seed+i,mapping=key.tolist(),key_sha256=digest(key.tolist()),score=checked,accepted=int(accepted),proposals=250000));log('RESTART_'+str(i)+'_EXIT')
    selected=max(range(8),key=lambda i:restarts[i]['score']['total']);key=restarts[selected]['mapping']
    return dict(status='HEURISTIC_CANDIDATE',mapping=key,key_sha256=digest(key),selected_restart=selected,restarts=restarts,
        training_score=restarts[selected]['score'],selection='firsthighesttrainingobjectiveonly',seconds=time.monotonic()-started,global_optimum=False)
