"""Classify repeated-input pairs in W1[30:57) under N1394 training assumptions."""
from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
import seeded_passage_tied_completion as tied
from seeded_passage_tied_completion import base

def main():
    data=json.loads(base.SRC.read_bytes())['full']
    w=json.loads(base.SYNC.read_bytes())['witness']
    deck=json.loads(base.H5.read_bytes())['results']['27']['full']
    rng=base.rng(int(w['seed']))
    rows=[base.shuffled(83,rng) for _ in range(3)]
    cls=w['classes']
    ends={'E1':50,'W1':57,'E2':62}
    dom,root,reads=base.train(data,deck,ends,rows,cls,'classes')
    def states(k):
        state=list(range(83))
        result={}
        for t,h in enumerate(reads[k],1):
            result[t]=state
            state=[rows[cls[h]][s] for s in state]
        return result
    ws=states('W1')
    es=states('E2')
    def mapping(a,b):
        inverse=sorted(range(83),key=b.__getitem__)
        return [inverse[s] for s in a]
    common=mapping(ws[30],es[35])
    links=[(c,d,common) for c,d in zip(data['W1'][30:57],data['E2'][35:62])]
    def trial(d,edges):
        groups=tied.components(d,edges)
        return tied.solve(groups,[],rows,cls,50000)
    def check(r):
        got={k:base.replay(data[k][1:end],r,rows,cls) for k,end in ends.items()}
        for k,end in ends.items():
            assert base.encrypt(got[k],r,rows,cls)==data[k][1:end]
            assert [cls[h] for h in got[k]]==[cls[h] for h in reads[k]]
        assert got['W1'][29:56]==got['E2'][34:61]
        return got['W1']
    heads=check(root)
    results=[]
    for i,j in combinations(range(30,57),2):
        c,d=data['W1'][i],data['W1'][j]
        equal=heads[i-1]==heads[j-1]
        perm=mapping(ws[i],ws[j])
        if not equal:
            status,_,r=trial(dom,links+[(c,d,perm)])
        else:
            status='no'
            for v in range(83):
                if not dom[c]>>v&1:continue
                allowed=dom.copy()
                allowed[c]&=1<<v
                allowed[d]&=~(1<<perm[v])
                s,_,r=trial(allowed,links)
                if s=='yes':
                    status=s
                    break
                if s=='unknown':status=s
        if status=='yes':
            hs=check(r)
            assert (hs[i-1]==hs[j-1])!=equal
        results.append(dict(i=i,j=j,same_class=cls[heads[i-1]]==cls[heads[j-1]],
                            outcome='both' if status=='yes' else 'unknown' if status=='unknown' else
                            'forced_equal' if equal else 'forced_different'))
    counts=Counter((r['same_class'],r['outcome']) for r in results)
    print(counts)
    print([r for r in results if r['outcome']=='forced_equal'])
    # Is the single forced repeat explained by the fitted classes alone?
    ablations={}
    for pair in (r for r in results if r['outcome']=='forced_equal'):
        i,j=pair['i'],pair['j']
        c,d=data['W1'][i],data['W1'][j]
        perm=mapping(ws[i],ws[j])
        for name,edges in [('without_H5',[]),('with_H5',links)]:
            groups=tied.components(dom,edges)
            slots={}
            for label,t in [(c,i),(d,j)]:
                g=next(g for g in groups if label in g[0][1])
                slots[t]=sorted({ws[t][opt[label]] for _,opt in g})
            can_differ='no'
            for v in range(83):
                if not dom[c]>>v&1:continue
                allowed=dom.copy()
                allowed[c]&=1<<v
                allowed[d]&=~(1<<perm[v])
                status,_,_=trial(allowed,edges)
                if status=='yes':
                    can_differ='yes'
                    break
                if status=='unknown':can_differ=status
            ablations[name]=dict(local_heads=slots,can_differ=can_differ)
    print(ablations)
    distinct=[30,31,32,34,36,37,38,39,40,41,43,44,45,46,47,48,49,50,55]
    rejected={(p['i'],p['j']) for p in results if p['outcome']=='forced_different'}
    assert set(combinations(distinct,2))<=rejected
    files=[base.SRC,base.H5,base.SYNC,Path(__file__),Path(base.__file__),Path(tied.__file__),base.HERE/'pair_seed_calendar.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(pairs=results,ablations=ablations,distinct_certificate=distinct,
        scope='W1 raw zero-based positions 30..56; N1394 classes fixed, H5 tied. Other six panels withheld from constraints, previously exposed.',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':main()


