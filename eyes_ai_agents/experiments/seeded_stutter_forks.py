"""Fixed-card tests for E1/W1 under arbitrary common deck and shared-input islands."""
from itertools import combinations, product
from pathlib import Path
import hashlib
import json
import numpy as np
from shuffle_cover import table


def histories(rows,length):
    actions=np.arange(rows.shape[1])[None,:]
    for _ in range(length):
        actions=rows[:,actions].transpose(1,0,2).reshape(-1,rows.shape[1])
    return actions


def inspect(rows,middle,last,common):
    alphabet=range(len(rows))
    fixed=np.array([[np.sum(a==b) for b in rows] for a in rows])
    four=histories(rows,4)
    words=list(product(alphabet,repeat=4))
    largest=0
    candidates=[]
    for i,a in enumerate(four):
        counts=np.sum(four[i+1:]==a,axis=1)
        largest=max(largest,int(counts.max(initial=0)))
        for off in np.flatnonzero(counts>=middle):
            j=i+1+off
            if sum(x!=y for x,y in zip(words[i],words[j]))==2:
                candidates.append((a,four[j]))
    # Either burst as the only divergent burst, or a single fork before the
    # middle island, can be ruled out directly by these two bounds.
    assert largest<last and max(fixed[i,j] for i,j in combinations(alphabet,2))<middle
    tails=[(i,j) for i in alphabet for j in alphabet if i!=j and fixed[i,j]>=common]
    best=-1
    successes=0
    for gap in range(4,8):
        # Common rows during the middle island and before the sole later fork.
        bridge=histories(rows,gap)
        for a,b in candidates:
            shared=np.flatnonzero(a==b)
            for i,j in tails:
                left=rows[i,bridge[:,a]]
                right=rows[j,bridge[:,b]]
                same=left==right
                eligible=np.sum(same[:,shared],axis=1)>=common
                if eligible.any():
                    counts=same[eligible].sum(axis=1)
                    best=max(best,int(counts.max()))
                    successes+=int(np.sum(counts>=last))
    return dict(max_distinct_row_agreement=max(fixed[i,j].item() for i,j in combinations(alphabet,2)),
                max_distinct_four_step_agreement=largest,first_pair_candidates=len(candidates),
                best_last_with_overlap=best,three_fork_survivors=successes)


def oracle():
    rng=np.random.default_rng(1392)
    for _ in range(30):
        rows=np.array([rng.permutation(9) for _ in range(3)])
        a,b=[rng.integers(3,size=4) for _ in range(2)]
        def physical(word):
            state=list(range(9))
            for k in word:
                dest=state.copy()
                for h,c in enumerate(state):
                    dest[rows[k,h]]=c
                state=dest
            return np.argsort(state)
        def index(w):
            return sum(int(v)*3**j for j,v in enumerate(w[::-1]))
        p,q=histories(rows,4)[[index(a),index(b)]]
        assert np.array_equal(p,physical(a)) and np.array_equal(q,physical(b))
        gap=rng.integers(3,size=4)
        bridge=histories(rows,4)[index(gap)]
        eq=rows[1,bridge[p]]==rows[2,bridge[q]]
        assert np.array_equal(eq,physical([*a,*gap,1])==physical([*b,*gap,2]))


if __name__=='__main__':
    oracle()
    root=Path(__file__).resolve().parents[1]
    source=Path(__file__).with_name('shuffle_cover.json')
    corpus=root/'data/corpus.json'
    panels=json.loads(corpus.read_text())['full']
    a,b=[panels[n] for n in ('E1','W1')]
    assert a[1:25]==b[1:25] and a[29:33]==b[29:33] and a[37:50]==b[37:50]
    middle,last=set(a[29:33]),set(a[37:50])
    results={}
    for s,r in json.loads(source.read_text())['results'].items():
        if r['status']=='yes':
            rows=np.array(table(int(s),83,3),dtype=np.uint8)
            results[s]=inspect(rows,len(middle),len(last),len(middle&last))
    print([(s,v['max_distinct_four_step_agreement'],v['best_last_with_overlap'],v['three_fork_survivors']) for s,v in results.items()])
    files=[source,source.with_suffix('.py'),corpus,Path(__file__)]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        coordinates='zero-based raw header-inclusive; common entry raw25; bursts [25:29),[33:37); exact shared inputs [29:33),[37:50)',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
