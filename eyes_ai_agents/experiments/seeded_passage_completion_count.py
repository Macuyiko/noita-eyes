"""Count common starting decks after freezing three fitted head streams."""
from fractions import Fraction
from itertools import permutations,combinations
from math import factorial
from pathlib import Path
from hashlib import sha256
import json
import random

import seeded_passage_free_completion as base

def ways(dom,free):
    restricted=[mask for mask in dom if mask!=free and mask.bit_count()!=1]
    # Singletons may also have been created by the search.
    used=0
    for mask in dom:
        if not mask:return 0
        if mask.bit_count()==1:
            if used&mask:return 0
            used|=mask
    available=free&~used
    k=len(restricted)
    dp=[0]*(1<<k)
    dp[0]=1
    while available:
        bit=available&-available
        available-=bit
        incl=sum(1<<j for j,mask in enumerate(restricted) if mask&bit)
        for subset in range(len(dp)-1,-1,-1):
            options=incl&~subset
            while options:
                b=options&-options
                options-=b
                dp[subset|b]+=dp[subset]
    remaining=len(dom)-used.bit_count()-k
    return dp[-1]*factorial(remaining)

def count(targets,initial,free,rows,cls,cap):
    nodes=0
    def visit(states,dom):
        nonlocal nodes
        nodes+=1
        if nodes>cap:raise TimeoutError
        if not states:return ways(dom,free)
        best=None
        for seq,state in states:
            label=seq[0]
            options={}
            mask=dom[label]
            while mask:
                b=mask&-mask
                mask-=b
                j=cls[state[b.bit_length()-1]]
                if j>=0:options[j]=options.get(j,0)|b
            if not options:return 0
            if best is None or len(options)<best[0]:best=len(options),label,state,options
        _,label,state,options=best
        total=0
        for j,mask in options.items():
            ds=dom.copy()
            ds[label]=mask
            nxt=tuple(rows[j][h] for h in state)
            tail=[]
            for seq,q in states:
                if q==state and seq[0]==label:
                    if len(seq)>1:tail.append((seq[1:],nxt))
                else:tail.append((seq,q))
            total+=visit(tail,ds)
        return total
    return visit([(s,tuple(range(len(cls)))) for s in targets],initial)

def domains(root,pinned):
    free=sum(1<<v for c,v in enumerate(root) if c not in pinned)
    return [1<<v if c in pinned else free for c,v in enumerate(root)],free

def main():
    rp=random.Random(2046)
    for it in range(32):
        n=6
        root=rp.sample(range(n),n)
        pinned=rp.sample(range(n),it%5)
        dom,free=domains(root,pinned)
        rows=[rp.sample(range(n),n) for _ in range(2)]
        cls=rp.sample([0,0,1,1,-1,-1],n)
        ts=[rp.choices(range(n),k=3) for _ in range(2)]
        truth=sum(all(r[c]==root[c] for c in pinned) and all(len(base.replay(s,list(r),rows,cls))==len(s) for s in ts) for r in permutations(range(n)))
        assert count(ts,dom,free,rows,cls,50000)==truth
    data=json.loads(base.SRC.read_bytes())['full']
    alt=base.HERE/'seeded_passage_alternate_schedule.json'
    new=json.loads(alt.read_bytes())['trials'][-1]['witness']['deck']
    original=json.loads(base.H5.read_bytes())['results']['27']['full']
    key=json.loads(base.SYNC.read_bytes())['witness']
    gen=base.rng(int(key['seed']))
    rows=[base.shuffled(83,gen) for _ in range(3)]
    ends={'E1':50,'W1':57,'E2':62}
    other=[k for k in data if k not in ends]
    pinned={c for k,end in ends.items() for c in data[k][1:end]}
    results={}
    for name,deck in [('original',original),('alternate',new)]:
        root=sorted(range(83),key=deck.__getitem__)
        dom,free=domains(root,pinned)
        denominator=factorial(free.bit_count())
        curve={}
        cores=[]
        for width in range(1,31):
            def freq(names):return count([data[k][1:1+width] for k in names],dom,free,rows,key['classes'],50000)
            try:
                numer=freq(other)
            except TimeoutError:
                curve[width]='unknown'
                break
            curve[width]=str(Fraction(numer,denominator))
            if numer==0:
                for size in range(1,len(other)+1):
                    for names in combinations(other,size):
                        if not any(set(core)<=set(names) for core in cores) and freq(names)==0:
                            cores.append(names)
                break
        print(name,curve,cores,flush=True)
        results[name]=dict(curve=curve,minimal_conflicts=cores,free=free.bit_count())
    # W2's first ten reads contain just one label outside the training set.
    labels=data['W2'][1:11]
    assert set(labels)-pinned=={46}
    cert={}
    for c in set(range(83))-pinned:
        probe=root.copy()
        probe[46],probe[c]=probe[c],probe[46]
        cert[root[c]]=len(base.replay(labels,probe,rows,key['classes']))
    assert max(cert.values())==9
    results['alternate']['W2_single_free_label_46']=cert
    files=[base.SRC,base.H5,base.SYNC,alt,Path(__file__),Path(base.__file__),base.HERE/'pair_seed_calendar.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,scope='Raw1 through width inclusive. All corpus previously exposed. Each fit freezes exact heads at E1[1:50), W1[1:57), E2[1:62).',hashes={f.name:sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':main()

