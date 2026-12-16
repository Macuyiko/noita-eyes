import os
for v in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[v]='1'
import importlib.util
import itertools
import json
from pathlib import Path
from hashlib import sha256
import numpy as np

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
spec=importlib.util.spec_from_file_location('rank_method',HERE/'run.py')
M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)

def exact_witness(w,labels,maps,gram=None):
    q={int(a):tuple(e) for a,e in w['chart'].items()}
    assert set(q)==set(labels)
    assert len(set(q.values()))==len(q)
    assert all(len(e)==2 and 0<=e[0]<e[1]<13 for e in q.values())
    for p,m in zip(w['permutations'],maps,strict=True):
        assert sorted(p)==list(range(13))
        for a,b in m.items():
            if a in q:assert sorted(p[v] for v in q[a])==list(q[b])
    if gram is not None:
        assert all(gram[i,j]==len(set(q[a])&set(q[b]))
                   for i,a in enumerate(labels) for j,b in enumerate(labels))

def main():
    out=json.loads((HERE/'result.json').read_bytes())
    for name,h in out['hashes'].items():
        assert sha256((ROOT/name).read_bytes()).hexdigest()==h
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    actual=[]
    for a,s,e,b,t,f in out['windows']:
        edges=list(zip(rows[a][s:e],rows[b][t:f],strict=True));d=dict(edges)
        assert all(d[x]==y for x,y in edges) and len(set(d.values()))==len(d)
        actual.append(d)
    assert len(M.component(actual))==68
    source=json.loads((ROOT/'experiments/pair_linear_graph/source.json').read_bytes())
    maps=[{int(a):b for a,b in d.items()} for d in source['direct']]
    labels=M.component(maps);assert len(labels)==67
    pairs=list(itertools.combinations(range(13),2))
    q={a:pairs[source['positions'][a]] for a in labels}
    g=np.array([[len(set(q[a])&set(q[b])) for b in labels] for a in labels],float)
    truth=dict(chart={str(a):list(e) for a,e in q.items()},permutations=source['permutations'])
    exact_witness(truth,labels,maps,g)
    for m in maps:
        edges=[(a,b) for a,b in m.items() if a in q]
        for (a,b),(c,d) in itertools.combinations(edges,2):
            assert len(set(q[a])&set(q[c]))==len(set(q[b])&set(q[d]))
    exact_witness(M.reconstruct(g,labels,maps),labels,maps,g)
    # An independent exhaustive nearest-binary-matrix oracle for P_A.
    rng=np.random.default_rng(747999);small=[{0:1,1:2,2:0}]
    ij,classes,counts=M.classes(small,list(range(4)))
    oracle_checks=0
    for _ in range(32):
        x=rng.normal(size=(4,4));x=(x+x.T)/2
        result=M.project_a(x,ij,classes,counts)
        distance=np.sum((x-result)**2)
        for bits in itertools.product((0,1),repeat=len(counts)):
            a=np.eye(4)*2
            for i,j in itertools.combinations(range(4),2):
                k=list(zip(*ij)).index((i,j));a[i,j]=a[j,i]=bits[classes[k]]
            assert distance<=np.sum((x-a)**2)+1e-10
            oracle_checks+=1
    # Independent SVD-based projection onto PSD rank<=13.
    spectral_checks=0
    for n in (4,13,17,25):
        for _ in range(8):
            x=rng.normal(size=(n,n));x=(x+x.T)/2
            u,s,v=np.linalg.svd(x)
            signed=np.array([u[:,i]@x@u[:,i] for i in range(n)])
            keep=sorted(range(n),key=lambda i:signed[i],reverse=True)[:13]
            expected=sum((max(signed[i],0)*np.outer(u[:,i],u[:,i]) for i in keep),np.zeros((n,n)))
            assert np.max(np.abs(expected-M.project_b(x)))<1e-10
            spectral_checks+=1
    # Exact replay of returned roots, including the low-degree exceptional star.
    root_checks=0
    for missing in range(12):
        for star in (False,True):
            deleted=set(pairs[i] for i in rng.choice(len(pairs),missing,replace=False)) if not star else {(0,i) for i in range(1,missing+1)}
            edges=[p for p in pairs if p not in deleted];rng.shuffle(edges)
            gram=np.array([[len(set(a)&set(b)) for b in edges] for a in edges],float)
            ids=list(range(len(edges)));empty=[{} for _ in range(4)]
            exact_witness(M.reconstruct(gram,ids,empty),ids,empty,gram)
            root_checks+=1
    malformed_checks=0
    for _ in range(16):
        a,b=sorted(rng.choice(len(labels),2,replace=False));bad=g.copy()
        bad[a,b]=bad[b,a]=1-bad[a,b]
        assert M.reconstruct(bad,labels,maps) is None
        malformed_checks+=1
    fit=json.loads((HERE/'paired_source.json').read_bytes())
    assert fit['labels']==labels and len(fit['results'])==16
    assert [r['seed'] for r in fit['results']]==list(range(747000,747016))
    for r in fit['results']:
        assert r['iterations']>0 and r['history'] and r['history'][0][0]==100
        assert all(a[0]<b[0] and a[2]>b[2] for a,b in zip(r['history'],r['history'][1:]))
        assert r['best_squared_rank_psd_defect']==r['history'][-1][2]>=0
        if r['witness']:exact_witness(r['witness'],labels,maps)
    gate=any(r['witness'] for r in fit['results'])
    assert out['paired_gate']==gate
    assert not out['actual_admitted'] and out['full_physical_keys']==0
    # Native optimization trajectories are diagnostic, not independently replayed.
    receipt=dict(status='PASS',binary_projection_oracle_comparisons=oracle_checks,
                 svd_projection_checks=spectral_checks,exact_partial_root_checks=root_checks,
                 malformed_gram_rejections=malformed_checks,unknown_source_recovery=gate,
                 full_physical_keys=0,actual_admitted=False,
                 result_sha256=sha256((HERE/'result.json').read_bytes()).hexdigest(),
                 auditor_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                 numerical_search_trajectories_independently_replayed=False)
    (HERE/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt))

if __name__=='__main__':main()
