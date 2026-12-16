"""Calibrate redundancy of shifted, deranged isomorphs under N2024's column null."""
from pathlib import Path
from hashlib import sha256
import json
import numpy as np
from numba import njit
from rare_symbols_column_occupancy import tables,draw,verify_sample

@njit
def scan(rows,lengths):
    best=0;where=(0,0,0,0,0)
    # A maximal compatible interval ending at each column dominates its suffixes.
    for a in range(len(rows)):
        for b in range(a,len(rows)):
            for delta in range(1-lengths[a],lengths[b]):
                if delta==0 or (a==b and delta<0):continue
                lo=max(0,-delta);end=min(lengths[a],lengths[b]-delta)
                forward=np.full(83,-1);reverse=np.full(83,-1);count=np.zeros(83,np.int64)
                distinct=0
                for i in range(lo,end):
                    x=rows[a,i];y=rows[b,i+delta]
                    while lo<i and (x==y or (forward[x]!=-1 and forward[x]!=y) or (reverse[y]!=-1 and reverse[y]!=x)):
                        u=rows[a,lo];v=rows[b,lo+delta];lo+=1
                        count[u]-=1
                        if not count[u]:
                            forward[u]=-1;reverse[v]=-1;distinct-=1
                    if x==y:
                        lo=i+1
                        continue
                    if not count[x]:distinct+=1
                    count[x]+=1;forward[x]=y;reverse[y]=x
                    r=i-lo+1-distinct
                    if r>best or (r==best and i-lo+1>where[4]):
                        best=r;where=(a,lo,b,lo+delta,i-lo+1)
    return best,where

def brute(rows):
    best=0
    for a,v in enumerate(rows):
        for b,w in enumerate(rows[a:],a):
            for i in range(len(v)):
                for j in range(len(w)):
                    if i==j or (a==b and i>j):continue
                    f={};rev={}
                    for n,(x,y) in enumerate(zip(v[i:],w[j:]),1):
                        if x==y or f.get(x,y)!=y or rev.get(y,x)!=x:break
                        f[x]=y;rev[y]=x;best=max(best,n-len(f))
    return best

def stat(rows,a,i,b,j,n):
    x=rows[a][i:i+n];y=rows[b][j:j+n]
    assert len(set(zip(x,y)))==len(set(x))==len(set(y)) and all(p!=q for p,q in zip(x,y))
    return n-len(set(x))

def main():
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'rare_symbols_column_occupancy.py',Path(__file__)]
    corpus=json.loads(files[0].read_bytes())['full']
    rows=list(corpus.values())
    rng=np.random.default_rng(20250)
    for k in range(100):
        toy=[rng.integers(8,size=rng.integers(5,15)).tolist() for _ in range(3)]
        if k==0:toy=[[0,1,0,2,0,1],[9,4,5,4,6,4,5]]
        tv,tg,ts,to,tb=tables(toy)
        assert scan(to.T.copy(),np.array(list(map(len,toy))))[0]==brute(toy)
    v,g,s,orig,bounds=tables(rows)
    ns=np.array(list(map(len,rows)))
    score,where=scan(orig.T.copy(),ns)
    wins=[('E4',57,'E5',58,33),('E4',68,'E5',69,30),('E4',68,'W4',71,34),('E2',39,'E2',74,32)]
    vals=[]
    for a,i,b,j,n in wins:
        vals.append(dict(window=[a,i,b,j,n],redundancy=stat(corpus,a,i,b,j,n)))
    hist=np.zeros(150,int)
    for seed in range(2000):
        *_,sample=draw(v,g,s,bounds,1,202500+seed)
        if seed%100==0:verify_sample(orig,sample)
        score_i,_=scan(sample.T.copy(),ns)
        hist[score_i]+=1
    for r in vals:r['controls_anywhere_at_least']=int(hist[r['redundancy']:].sum())
    out=dict(observed=score,where=where,windows=vals,max_histogram=hist[:1+np.flatnonzero(hist)[-1]].tolist(),
             runs=2000,seeds=[202500,204500],coords='All nine raw[0:end), zero-based, same and cross-panel, offsets unequal, strictly deranged bijection at every cell. R=length-distinct. Maxima over same full search for target and controls. Column multisets, panel equality groups, all same-offset literal agreement, no adjacent doubles held fixed. Unshifted comparisons omitted. Historically exposed windows and score; shifted copies and individual panel bigrams not preserved.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=1))
    print(score,where,vals,out['max_histogram'])
if __name__=='__main__':main()
