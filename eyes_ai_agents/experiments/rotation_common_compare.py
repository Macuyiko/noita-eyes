"""Common raw0 start by completing four still-unassigned row permutations."""
from rotation_lower import *
import numpy as np
from collections import defaultdict
def main():
    data=json.loads(CORPUS.read_bytes())['full']
    p=Path(__file__);prior=p.with_name('rotation_physical_compare.json')
    doc=json.loads(prior.read_bytes())
    inputs=doc['inputs'];key=doc['key']
    aligned=WINDOWS.copy();aligned['W1S']=('W1',34,'W1',64,32)
    edges=defaultdict(set)
    for a,i,b,j,n in aligned.values():
        for t in range(n+1):
            edges[a,i+t].add((b,j+t));edges[b,j+t].add((a,i+t))
    states={}
    for v in sorted(edges):
        if v in states:continue
        queue=[v];idx=len(set(states.values()));states[v]=idx
        for x in queue:
            for y in edges[x]:
                if y not in states:states[y]=idx;queue.append(y)
    R=np.array(key['rows']);D=np.array([list(r).index(h) for h,r in enumerate(R)])
    assert len(set(D))==83
    start=dict(W1=29,E2=34,E4=68,W4=71)
    roots={};links={};fixed=set()
    for k,i in start.items():
        deck=np.array(key['roots'][k])
        for h in inputs[k][1:i]:deck=deck[R[h]]
        roots[k]=deck
        while (k,i+1) in states:
            h=inputs[k][i]
            a,b=states[k,i],states[k,i+1]
            assert links.setdefault(h,(a,b))==(a,b)
            fixed.add((a,h));fixed.add((b,D[h]))
            i+=1
    assert sorted(links)==list(range(77))
    rng=np.random.default_rng(2092)
    src,dest=np.array([links[h] for h in range(77)]).T
    n=max(states.values())+1
    indices=np.arange(83)
    for trial in range(20000):
        vals=rng.random((n,83))
        for a,b in fixed:vals[a,b]=2
        perm=vals.argsort(axis=1,kind="stable")
        # Uniform permutations of unfixed slots with all pinned slots unchanged.
        order=np.argsort(np.where(vals==2,100+indices,indices),axis=1)
        perm=np.take_along_axis(perm,order.argsort(axis=1),axis=1)
        assert all(perm[a,b]==b for a,b in fixed)
        inv=perm.argsort(axis=1)
        rows=R.copy()
        rows[:77]=np.take_along_axis(inv[src],np.take_along_axis(R[:77],perm[dest],axis=1),axis=1)
        back=rows.argsort(axis=1).tolist();pre=D.argsort().tolist()
        seen=set();entry={}
        for k,i in start.items():
            d=roots[k][perm[states[k,i]]].tolist()
            for c in reversed(data[k][1:i]):
                h=pre[d.index(c)]
                if h>=77:seen.add(h)
                if len(seen)>2:break
                d=[d[j] for j in back[h]]
            if len(seen)>2:break
            entry[k]=d
        if len(seen)<=2:break
    else:raise TimeoutError
    print(trial,seen)
    heads=dict(zip(start,sorted(set(range(77,83))-seen)))
    deck=list(range(83))
    for k,h in heads.items():
        ix=deck.index(data[k][0]);deck[h],deck[ix]=deck[ix],deck[h]
    for k,h in heads.items():rows[h]=[deck.index(c) for c in entry[k]]
    rows=rows.tolist()
    recovered={}
    for k,row in data.items():
        d=deck;recovered[k]=[]
        for c in row:
            h=d.index(c);recovered[k].append(h)
            d=[d[j] for j in rows[h]]
    weak,opt=setup(data)
    failed=[name for name,((a,i),(b,j)) in (weak|opt).items() if recovered[a][i]!=recovered[b][j]]
    assert failed==[('W1S',0)]
    print(failed,len(set(sum(recovered.values(),[]))))
    key=dict(deck=deck,rows=rows)
    p.with_suffix('.json').write_text(json.dumps(dict(seed=2092,trial=trial,coordinates='raw zero-based header-inclusive common raw0',windows=WINDOWS,key=key,key_hash=sha256(json.dumps(key).encode()).hexdigest(),inputs=recovered,failed=failed,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [p,CORPUS,prior,p.with_name('rotation_lower.py')]}),indent=1))
if __name__=='__main__':main()
