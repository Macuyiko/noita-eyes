"""Find and independently certify a one-transposition ambiguous key pair."""
import hashlib
import json
from pathlib import Path
from tail import probe
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def replay(deck,row):
    pos={c:i for i,c in enumerate(deck)}
    words=[]
    before=[]
    for c in row:
        h=pos[c]
        if h>=41:
            return words,before,h
        before.append(pos.copy())
        words.append(h)
        partner=(h+33)%83
        for k,v in pos.items():
            pos[k]=((partner if v==h else h if v==partner else v)+8)%83
    return words,before,None

def forward(key,heads):
    deck=key.copy()
    out=[]
    for h in heads:
        out.append(deck[h])
        p=(h+33)%83
        deck[h],deck[p]=deck[p],deck[h]
        deck=deck[-8:]+deck[:-8]
    return out

def main():
    full=json.loads((ROOT/'data/corpus.json').read_text())['full']
    pairs=[full[n] for n in ('E1','W1')]
    examples=json.loads((HERE/'headers.json').read_text())
    old=json.loads((HERE/'actual.json').read_text())
    # Start from an independently replayed different-head case, then change one pair of slots.
    b=examples['witness']['key']
    def inspect(k):
        assert sorted(k)==list(range(83))
        data=[replay(k,row) for row in pairs]
        words=[tr[0][:50] for tr in data]
        if not all(len(w)==50 for w in words):
            return None
        for w,r in zip(words,pairs):
            assert forward(k,w)==r[:50]
        diff=[i for i in range(37,50) if words[0][i]!=words[1][i]]
        return dict(key=k,key_sha256=hashlib.sha256(bytes(k)).hexdigest(),inputs=words,reunion_disagreements=diff,
                    deck_distance_at_37=sum(data[0][1][37][c]!=data[1][1][37][c] for c in range(83)),
                    first_illegal_raw=[len(tr[0]) for tr in data],first_illegal_head=[tr[2] for tr in data])
    mismatch=inspect(b)
    assert mismatch['reunion_disagreements']==[41]
    res=None
    for j in range(83):
        a=b.copy()
        i=b.index(44)
        a[i],a[j]=a[j],a[i]
        cand=inspect(a)
        if cand is None or cand['reunion_disagreements']:
            continue
        if any(u[:41]!=v[:41] for u,v in zip(cand['inputs'],mismatch['inputs'])):
            continue
        res=dict(equal=cand,different=mismatch,swap_slots=[i,j],swap_labels=[b[i],b[j]])
        break
    assert res is not None
    for datum in (old,json.loads((HERE/'control.json').read_text())):
        for h,r,heads in zip(datum['headers'],datum['rows'],datum['inputs']):
            assert forward(datum['key'],heads)==[h]+r
    # Count both masks independently by direct forward deck replay for every legal
    # placement of the only new tail symbols. Distinct unseen fillers are interchangeable.
    root=mismatch['key']
    known=set(pairs[0][:37]+pairs[1][:37])
    free=[i for i,c in enumerate(root) if c not in known]
    new=sorted(set(pairs[0][37:50]+pairs[1][37:50])-known)
    assert new==[44,47]
    import itertools
    hist={}
    for i,j in itertools.permutations(free,2):
        k=[c if c in known else None for c in root]
        k[i],k[j]=new
        unused=iter(sorted(set(range(83))-known-set(new)))
        k=[next(unused) if c is None else c for c in k]
        traces=[replay(k,r[:50])[0] for r in pairs]
        if min(map(len,traces))<50:
            continue
        mask=sum(1<<(t-37) for t in range(37,50) if traces[0][t]!=traces[1][t])
        hist[mask]=hist.get(mask,0)+1
    assert hist=={0:422,16:20}
    res['conditional_partial_assignments']=hist
    res['hashes']={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in [ROOT/'data/corpus.json',HERE/'actual.json',HERE/'control.json',HERE/'tail.json',HERE/'headers.json',HERE/'run.py',HERE/'headers.py',HERE/'blocks.py',HERE/'tail.py',Path(__file__),ROOT/'experiments/naugam_resync_pairing/run.py']}
    (HERE/'comparison.json').write_text(json.dumps(res,indent=2))
    print(res['swap_slots'],res['swap_labels'],[(r['inputs'][0][41],r['inputs'][1][41],r['first_illegal_raw']) for r in (res['equal'],res['different'])])
if __name__=='__main__':
    main()
