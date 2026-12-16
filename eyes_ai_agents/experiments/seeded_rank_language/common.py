import hashlib
import json
import numpy as np

def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def layout(segments):
    grams=np.array([row[j:j+4] for row in segments for j in range(len(row)-3)],dtype=np.int64).reshape(-1,4)
    counts=np.bincount(np.concatenate(segments),minlength=82).astype(np.int64);affected=np.zeros((82,len(grams)),dtype=np.int64);sizes=np.zeros(82,dtype=np.int64)
    for label in range(82):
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
