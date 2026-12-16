import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import time
import numpy as np

HERE=Path(__file__).resolve().parent;ROOT=HERE.parent.parent;OLD=ROOT/'experiments/pair_readout'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def matrix(total,included,edges):
    g=np.zeros((total,total),np.int64)
    for i in included:g[i,i]=2
    for a,b in edges:g[a,b]=g[b,a]=1
    return g
def quadratic(g,v):return int(v@g@v)

def certificate(g):
    eigenvalues,eigenvectors=np.linalg.eigh(g.astype(float));minimum=float(eigenvalues[0])
    if minimum>=-1e-8:return dict(status='NO_NEGATIVE_PROPOSAL',minimum_eigenvalue=minimum)
    direction=eigenvectors[:,0];direction/=max(abs(direction));initial=None
    for scale in (16,32,64,128,256,512,1024):
        v=np.rint(scale*direction).astype(np.int64)
        if quadratic(g,v)<0:initial=v.copy();break
    if initial is None:return dict(status='UNKNOWN',minimum_eigenvalue=minimum)
    trace=[];v=initial.copy();value=quadratic(g,v)
    while True:
        gv=g@v;choices=[]
        for i in np.flatnonzero(v):
            after=value-2*int(v[i])*int(gv[i])+int(g[i,i])*int(v[i])**2
            if after<0:choices.append((after,int(i)))
        if not choices:break
        after,i=min(choices);trace.append(dict(index=i,coefficient=int(v[i]),before=value,after=after))
        v[i]=0;value=after
    common=math.gcd(*map(int,v));v//=common
    if next(int(x) for x in v if x)<0:v=-v
    value=quadratic(g,v);assert value<0
    active_terms=[[int(i),2*int(v[i])**2] for i in np.flatnonzero(v)]
    adjacency_terms=[[i,j,2*int(v[i])*int(v[j])] for i,j in itertools.combinations(map(int,np.flatnonzero(v)),2)]
    return dict(status='CERTIFICATE',minimum_eigenvalue=minimum,proposal_scale=scale,initial=initial.tolist(),initial_value=quadratic(g,initial),
                deletion_trace=trace,normalization_gcd=common,vector=v.tolist(),value=value,support=int(np.count_nonzero(v)),
                active_terms=active_terms,adjacency_terms=adjacency_terms)

def true_chart(edges):
    b=np.zeros((len(edges),13),np.int64)
    for i,p in enumerate(edges):
        if p is not None:
            for v in p:b[i,v]=1
    return b

def main():
    start=time.perf_counter();degree=json.loads((OLD/'degree.json').read_bytes());geometry=json.loads((OLD/'geometry.json').read_bytes())
    candidates=[]
    for i,p in enumerate(degree['plants']):
        candidates.append(dict(name=f'N614_source{i}',maps=p['maps'],included=p['fit']['included'],relation_edges=p['fit']['relation_edges']))
    for r in degree['results']:
        candidates.append(dict(name='N614_actual_'+('full' if r['full'] else 'main'),maps=r['maps'],included=r['fit']['included'],relation_edges=r['fit']['relation_edges']))
    old=geometry['plants'][0];first=next(r for r in old['fit']['trace'] if 'relation_edges' in r)
    candidates.append(dict(name='N615_source_candidate0',maps=old['maps'],included=first['included'],relation_edges=first['relation_edges']))
    assert len(candidates)==6
    for c in candidates:
        g=matrix(83,c['included'],c['relation_edges']);c['certificate']=certificate(g)
        print(json.dumps(dict(name=c['name'],status=c['certificate']['status'],value=c['certificate'].get('value'),support=c['certificate'].get('support'))),flush=True)
    positives=[];pairs=list(itertools.combinations(range(13),2))
    for j in range(16):
        rng=random.Random(685000+j);labels=rng.sample(range(83),83);edges=[None]*83
        for label,pair in zip(labels,pairs):edges[label]=list(pair)
        positives.append(dict(name=f'fresh{j}',seed=685000+j,edges=edges))
    for j,p in enumerate(degree['plants']):positives.append(dict(name=f'N614_truth{j}',edges=p['truth']['edges']))
    for p in positives:
        b=true_chart(p['edges']);g=b@b.T;a=np.sum(b,axis=1)//2
        assert np.array_equal(g@g,11*g+4*np.outer(a,a))
        spectrum=np.linalg.eigvalsh(g.astype(float));expected=np.array([0.]*70+[11.]*12+[24.])
        p['rank_diagnostic']=int(np.count_nonzero(spectrum>1e-7))
        p['spectrum_max_error']=float(np.max(np.abs(spectrum-expected)))
        assert p['rank_diagnostic']==13 and p['spectrum_max_error']<1e-7
        p['proposal']=certificate(g);assert p['proposal']['status']=='NO_NEGATIVE_PROPOSAL'
        p['chart_sha256']=digest(p['edges']);p['cut_values']=[]
        for c in candidates:
            if c['certificate']['status']!='CERTIFICATE':continue
            v=np.array(c['certificate']['vector'],np.int64);sums=b.T@v;value=int(sums@sums)
            assert value==quadratic(g,v)>=0;p['cut_values'].append(value)
    # Explicit K1,5 candidate: G=2I+adjacency, v=(2,-1,-1,-1,-1,-1) gives -2.
    bad=matrix(6,list(range(6)),[(0,j) for j in range(1,6)]);v=np.array([2,-1,-1,-1,-1,-1],np.int64)
    assert quadratic(bad,v)==-2
    positive=np.array([[2,1],[1,2]],np.int64);assert certificate(positive)['status']=='NO_NEGATIVE_PROPOSAL'
    cross=[]
    for c in candidates:
        row=[]
        if c['certificate']['status']=='CERTIFICATE':
            v=np.array(c['certificate']['vector'],np.int64)
            for d in candidates:row.append(quadratic(matrix(83,d['included'],d['relation_edges']),v))
        cross.append(row)
    result=dict(status='PASS',seconds=time.perf_counter()-start,numpy=np.__version__,candidates=candidates,positives=positives,cross_values=cross,
                tiny_negative=dict(included=list(range(6)),edges=[(0,j) for j in range(1,6)],vector=[2,-1,-1,-1,-1,-1],value=-2),
                coordinates='historical graph label coordinates; raw corpus zero-based/header-inclusive/half-open',
                actual_fits=0,recovery_claim=False)
    files=[ROOT/'data/corpus.json',OLD/'degree.json',OLD/'geometry.json',HERE/'PLAN.md',HERE/'run.py']
    result['hashes']={p.relative_to(ROOT).as_posix():sha(p) for p in files}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(status='PASS',certificates=sum(c['certificate']['status']=='CERTIFICATE' for c in candidates),positives=len(positives),seconds=result['seconds'])),flush=True)

if __name__=='__main__':main()
