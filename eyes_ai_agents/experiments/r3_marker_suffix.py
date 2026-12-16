"""Exact bounded-history ambiguity for a trigger selected by one head on a rotating deck."""
from collections import Counter
from pathlib import Path
import hashlib,json,random
from r3_visible_boundary import Clock,ROOT,HERE
from r3_marker_return_law import conflict
from r3_marker_head_frames import head_frames


def drift(k,s,q):
    normal=set(range(k))-{q}
    for delay in range(1,83):
        delta=delay*s%83
        # Starting times t and t+delay. Same card iff left = right+delta.
        shared=[(a,(a-delta)%83) for a in normal if (a-delta)%83 in normal]
        final=[(a,(a-delta)%83) for a in range(k) if (a-delta)%83<k and ((a==q)!=((a-delta)%83==q))]
        if shared and final:return delay,shared,final
    raise AssertionError


def main():
    corpus=ROOT/'data/corpus.json'
    rows=list(json.loads(corpus.read_bytes())['full'].values())
    assert sum(map(len,rows))==1036
    rng=random.Random(143403)
    results=[]
    for k in (27,37):
        for s in range(1,42):
            for q in range(k):
                if any((h-s)%83<k for h in range(k) if h!=q):continue
                delay,shared,final=drift(k,s,q)
                root=rng.sample(range(83),83)
                left,right=root[:],root[:]
                for _ in range(delay):right=right[s:]+right[:s]
                word=[rng.choice(shared) for _ in range(100)]
                last=rng.choice(final)
                for a,b in word+[last]:
                    assert left[a]==right[b]
                    left=left[s:]+left[:s];right=right[s:]+right[:s]
                results.append(dict(k=k,s=s,q=q,d=delay,branch=len(shared),last=last))
    # Real fixed shuffled boundary action. Inputs clipped to the visible class
    # only on the realized messages; the underlying cipher has no global mask.
    controls=[]
    for k,s,q in [(27,35,0),(37,36,36),(37,39,12)]:
        order=rng.sample(range(83),83);G=rng.sample(range(83),83)
        landing=rng.randrange(k,83);idx=G.index(q);G[idx],G[landing]=G[landing],G[idx]
        m=set(rng.sample(range(83),12));ct=[]
        for row in rows:
            d=order[:];v=[]
            for _ in row:
                h=q if d[q] in m else rng.choice([h for h in range(k) if h!=q and d[h] not in m])
                v.append(d[h])
                d=[d[i] for i in G] if h==q else d[s:]+d[:s]
            ct.append(v)
        residue=(1+(landing-q)*pow(s,-1,83))%83
        assert conflict(ct,m,residue) is None and Clock(k,s).validate(ct,m,True) is None
        assert head_frames(ct,m,k,s,q,landing)
        controls.append(dict(k=k,s=s,q=q,landing=landing,residue=residue,events=sum(v in m for row in ct for v in row),
                             key_hash=hashlib.sha256(bytes(order+G+sorted(m))).hexdigest()))
    for k in (27,37):
        v=[r for r in results if r['k']==k]
        print(k,Counter(r['d'] for r in v),'least branching',min(r['branch'] for r in v))
    paths=[corpus,Path(__file__),HERE/'r3_visible_boundary.py',HERE/'r3_marker_return_law.py',HERE/'r3_marker_head_frames.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(cases=results,controls=controls,
      coords='constructor from common raw0 reset, different absolute read indices; 100 shared ordinary outputs before shared next output',
      hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))

if __name__=='__main__':main()
