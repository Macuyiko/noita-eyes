import hashlib
import itertools
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']


def objhash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def domains(rows,m,n=83):
    L=n-2;first={c:[] for c in range(n)}
    for p,row in enumerate(rows):
        seen=set()
        for t,c in enumerate(row):
            if c not in seen:
                first[c].append((p,t));seen.add(c)
    out=[]
    for c in range(n):
        active=[q for q in range(L) if all((q-t)%L<m for _,t in first[c])]
        held=[L,L+1] if all(t>0 for _,t in first[c]) else []
        out.append(active+held)
    return out,first


def matching(sets):
    owner={}
    def augment(c,seen):
        for q in sets[c]:
            if q in seen:
                continue
            seen.add(q)
            if q not in owner or augment(owner[q],seen):
                owner[q]=c;return True
        return False
    matched=[]
    for c in sorted(range(len(sets)),key=lambda c:(len(sets[c]),c)):
        if not augment(c,set()):
            # Reachable alternating component gives a literal Hall certificate.
            left={c};right=set();pending=[c]
            while pending:
                x=pending.pop()
                for q in sets[x]:
                    if q not in right:
                        right.add(q)
                        if q in owner and owner[q] not in left:
                            left.add(owner[q]);pending.append(owner[q])
            assert len(right)<len(left)
            return dict(status='HALL_DEFICIT',cards=sorted(left),positions=sorted(right))
        matched.append(c)
    position=[None]*len(sets)
    for q,c in owner.items():
        position[c]=q
    assert len(set(position))==len(sets)
    return dict(status='RELAXED_MATCHING',card_to_initial=position)


def encode(initial,m,codes):
    L=len(initial)-2;A=initial[:L];H=initial[L:];out=[]
    for p in codes:
        b=p%2;out.append(A[p]);A[p],H[b]=H[b],A[p];A=A[1:]+A[:1]
    return out


def tiny():
    count=0
    for n in range(3,7):
        L=n-2
        for m in range(1,L+1):
            for codes in itertools.product(range(m),repeat=6):
                row=encode(list(range(n)),m,codes)
                sets,_=domains([row],m,n)
                assert all(c in sets[c] for c in range(n))
                assert matching(sets)['status']=='RELAXED_MATCHING'
                count+=1
    return count


def main():
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert len(full)==9 and sum(map(len,full.values()))==1036
    raw=[full[p] for p in NAMES];checks=tiny();controls=[]
    for i,m in enumerate((1,2,5,13,27,37,55,81)):
        rng=random.Random(633000+i);initial=rng.sample(range(83),83)
        codes=[[rng.randrange(m) for _ in range(len(row)-1)] for row in raw]
        rows=[encode(initial,m,code) for code in codes];sets,_=domains(rows,m)
        assert all(initial.index(c) in sets[c] for c in range(83))
        assert matching(sets)['status']=='RELAXED_MATCHING'
        controls.append(dict(seed=633000+i,m=m,source_sha256=objhash(rows),input_sha256=objhash(codes),
                             key_sha256=objhash(initial),status='PASS'))
    results=[]
    for h in (0,1,2):
        rows=[row[h:] for row in raw];cases=[]
        for m in range(1,82):
            sets,first=domains(rows,m);answer=matching(sets)
            cases.append(dict(m=m,domains=sets,result=answer))
        minimum=min(c['m'] for c in cases if c['result']['status']=='RELAXED_MATCHING')
        results.append(dict(payload_raw_offset=h,payload_symbols=sum(map(len,rows)),
                            minimum_relaxed_window=minimum,cases=cases))
        print('offset',h,'minimum relaxed window',minimum,flush=True)
    files=[ROOT/'data/corpus.json',HERE/'PLAN.md',Path(__file__)]
    out=dict(hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
             coordinates='zero-based header-inclusive half-open; explicit payload offset',
             full_corpus_symbols=1036,tiny_words=checks,controls=controls,results=results)
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
