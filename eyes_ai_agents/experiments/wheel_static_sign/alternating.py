import itertools
import json
import random
from pathlib import Path

from run import ALL, CORPUS, HERE, N, OLD, indices, rotate, sha
from simple import mirror


def patterns(rows,names,raw):
    result={}
    for line,name in zip(rows,names):
        for i in range(len(line)-11):
            data=line[i:i+12]
            norm={c:id for id,c in enumerate(dict.fromkeys(data))}
            word=tuple(norm[c] for c in data)
            repeats=[(a,b) for a,b in itertools.combinations(range(12),2) if word[a]==word[b]]
            if any(word[a]!=word[c] and max(a,c)<min(b,d)
                   for (a,b),(c,d) in itertools.combinations(repeats,2)):
                result.setdefault(word,(name,i+raw))
    return result


def matching(domains):
    assigned={}
    def push(c,used):
        for r in indices(domains[c]):
            if r in used:
                continue
            used.add(r)
            if r not in assigned or push(assigned[r],used):
                assigned[r]=c
                return True
        return False
    if not all(push(c,set()) for c in sorted(range(len(domains)),key=lambda i:domains[i].bit_count())):
        return None
    out=[None]*len(domains)
    for r,c in assigned.items():
        out[c]=r
    return out


def local(word,u,s):
    q=[ALL]*(1+max(word))
    domains=[[rotate(sum(1<<h for h,x in enumerate(u) if x==d),-phase) for phase in range(N)] for d in (0,1)]
    def walk(i,phase):
        if i==len(word):
            return matching(q)
        c=word[i]
        before=q[c]
        for d in (0,1):
            mask=before&domains[d][phase]
            if mask:
                q[c]=mask
                win=walk(i+1,(phase+s*(2*d-1))%N)
                if win is not None:
                    return win
        q[c]=before
        return None
    return walk(0,0)


def literal(word,u,s):
    allowed=[{h for h,x in enumerate(u) if x==d} for d in (0,1)]
    for signs in itertools.product((0,1),repeat=len(word)):
        poss=[set(range(N)) for _ in range(1+max(word))]
        phase=0
        for c,d in zip(word,signs):
            poss[c].intersection_update((h-phase)%N for h in allowed[d])
            if not poss[c]:
                break
            phase=(phase+s*(2*d-1))%N
        else:
            if matching([sum(1<<x for x in domain) for domain in poss]) is not None:
                return True
    return False


def replay(word,u,s,q):
    assert len(q)==len(set(q))
    phase=0
    for c in word:
        h=(phase+q[c])%N
        assert h<len(u)
        phase=(phase+s*(2*u[h]-1))%N


def control(rows,k,seed):
    rng=random.Random(seed)
    labels,links,routes=OLD['WHEEL']['build_trie'](rows)
    order=rng.sample(range(N),N)
    q=[order.index(c) for c in range(N)]
    u=tuple(h%2 for h in range(k))
    actual=[-1]*len(labels)
    phase=[0]*len(labels)
    for i,children in enumerate(links):
        for child,h in zip(children.values(),rng.sample(range(k),len(children))):
            actual[child]=order[(h-phase[i])%N]
            phase[child]=(phase[i]+k*(2*u[h]-1))%N
    result=[[actual[c] for c in route] for route in routes]
    for row in result:
        replay(row,u,k,q)
    return result,q,u


def main():
    data=CORPUS.read_bytes()
    ct=json.loads(data)
    all_rows=[ct['full'][name] for name in ct['names']]
    assert sum(map(len,all_rows))==1036
    receipt=dict(corpus_sha256=sha(data),code_sha256=sha(Path(__file__).read_bytes()),cases=[],oracle=[])
    for raw in (0,1):
        rows=[r[raw:] for r in all_rows]
        for kind,samples in [('eyes',range(21,41)),('plant',(27,37))]:
            for s in samples:
                suite=rows
                truth=None
                if kind=='plant':
                    suite,truth,u=control(rows,s,1197500+s*2+raw)
                options={min(b,mirror(b)) for i in (0,1) for b in [tuple((i+h)%2 for h in range(s))]}
                if kind=='plant':
                    options={u}
                available=patterns(suite,ct['names'],raw)
                for u in sorted(options):
                    passed=[]
                    failed=[]
                    for word,(panel,start) in available.items():
                        chart=local(word,u,s)
                        if chart is None:
                            failed.append(dict(panel=panel,start=start,word=word))
                        else:
                            replay(word,u,s,chart)
                            passed.append(dict(panel=panel,start=start,word=word,chart=chart))
                    if kind=='plant':
                        assert not failed
                    sample=(failed or passed)[0]
                    oracle=literal(sample['word'],u,s)
                    assert oracle==('chart' in sample)
                    receipt['oracle'].append(dict(kind=kind,raw=raw,s=s,bits=u,case=sample,feasible=oracle))
                    receipt['cases'].append(dict(raw=raw,kind=kind,s=s,bits=u,passed=passed,failed=failed,
                                                 data_sha256=sha(json.dumps(suite).encode()),plant_chart=truth))
        print(raw,sum(bool(r['failed']) for r in receipt['cases'] if r['raw']==raw),flush=True)
    (HERE/'alternating.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
