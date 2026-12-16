import gzip
import hashlib
import itertools
import json
import random
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
LIMITS=dict(states=250000,tests=20000000,seconds=120)


def objhash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


class Stop(Exception):
    pass


class Found(Exception):
    def __init__(self,q,S):
        self.q=q;self.S=S


def first_times(rows,n):
    return [[row.index(c) for row in rows if c in row] for c in range(n)]


def search(rows,n,cap,limits):
    L=n-2;times=first_times(rows,n)
    patterns=[[sum(1<<p for p in {(q-t)%L for t in times[c]}) for q in range(L)]
              for c in range(n)]
    held=[all(t>0 for t in times[c]) for c in range(n)]
    anchor=rows[0][0];order=sorted(range(n),key=lambda c:(-len(set(t%L for t in times[c])),c))
    assignment=[-1]*n;assignment[anchor]=0;nodes=[];memo={};tests=0;states=0;hits=0
    started=time.monotonic()
    def dfs(R,U,S):
        nonlocal tests,states,hits
        state=(R,U,S)
        if state in memo:
            hits+=1;return memo[state]
        if states>=limits['states']:
            raise Stop('STATE_CAP')
        if time.monotonic()-started>limits['seconds']:
            raise Stop('TIME_SAFETY')
        states+=1
        if R==0:
            raise Found(assignment[:],S)
        variable=None;best=None
        for c in [c for c in order if R>>c&1][:4]:
            possible=[]
            for q in range(n):
                if U>>q&1 or (q>=L and not held[c]):
                    continue
                if tests>=limits['tests']:
                    raise Stop('TEST_CAP')
                tests+=1;union=S|(patterns[c][q] if q<L else 0)
                if union.bit_count()<=cap:
                    possible.append((union.bit_count(),q,union))
            if not possible:
                nodes.append(dict(R=hex(R),U=hex(U),S=hex(S),variable=c,kind='empty',children=[]))
                memo[state]=len(nodes)-1;return len(nodes)-1
            if best is None or len(possible)<len(best):
                variable=c;best=possible
        children=[]
        for _,q,union in sorted(best):
            assignment[variable]=q
            child=dfs(R^(1<<variable),U|(1<<q),union)
            children.append([q,child])
        assignment[variable]=-1
        nodes.append(dict(R=hex(R),U=hex(U),S=hex(S),variable=variable,kind='branch',children=children))
        memo[state]=len(nodes)-1;return len(nodes)-1
    R=((1<<n)-1)^(1<<anchor);S=patterns[anchor][0]
    answer=dict(n=n,L=L,cap=cap,anchor=anchor,times=times,held_allowed=held)
    try:
        if S.bit_count()>cap:
            answer.update(status='UNSAT_ANCHOR',root=None)
        else:
            answer.update(status='UNSAT',root=dfs(R,1,S))
    except Found as e:
        answer.update(status='SAT',q=e.q,S=[p for p in range(L) if e.S>>p&1],root=None)
    except Stop as e:
        answer.update(status='UNKNOWN',limit=str(e),root=None)
    answer.update(nodes=nodes,states=states,tests=tests,memo_hits=hits,
                  seconds=time.monotonic()-started,limits=limits.copy())
    return answer


def oracle(rows,n,cap):
    L=n-2;times=first_times(rows,n);count=0
    for q in itertools.permutations(range(n)):
        heads=set();ok=True
        for c in range(n):
            if q[c]>=L:
                if any(t==0 for t in times[c]):
                    ok=False;break
            else:
                heads.update((q[c]-t)%L for t in times[c])
        count+=int(ok and len(heads)<=cap)
    return count


def encode(initial,inputs):
    L=len(initial)-2;A=initial[:L];H=initial[L:];out=[]
    for p in inputs:
        b=p%2;out.append(A[p]);A[p],H[b]=H[b],A[p];A=A[1:]+A[:1]
    return out


def tiny():
    results=[]
    for i in range(16):
        rng=random.Random(634100+i);n=5;cap=1+i%3;key=rng.sample(range(n),n)
        heads=rng.sample(range(3),cap)
        if i<8:
            rows=[encode(key,[rng.choice(heads) for _ in range(5)]) for _ in range(3)]
        else:
            rows=[]
            for _ in range(3):
                row=[]
                for _ in range(5):
                    row.append(rng.choice([c for c in range(n) if not row or c!=row[-1]]))
                rows.append(row)
        count=oracle(rows,n,cap);answer=search(rows,n,cap,LIMITS)
        assert answer['status'] in ('SAT','UNSAT','UNSAT_ANCHOR')
        assert (answer['status']=='SAT')==bool(count)
        results.append(dict(seed=634100+i,rows=rows,cap=cap,oracle_layout_count=count,result=answer))
    return results


def source(seed,lengths):
    rng=random.Random(seed);initial=rng.sample(range(83),83);heads=sorted(rng.sample(range(81),37))
    codes=[[rng.choice(heads) for _ in range(n)] for n in lengths]
    rows=[encode(initial,code) for code in codes]
    q=[initial.index(c) for c in range(83)];times=first_times(rows,83)
    for c in range(83):
        assert all((q[c]-t)%81 in heads for t in times[c]) if q[c]<81 else all(t>0 for t in times[c])
    return dict(seed=seed,rows=rows,initial=initial,heads=heads,inputs=codes,
                source_sha256=objhash(rows),input_sha256=objhash(codes),
                key_sha256=objhash(dict(initial=initial,heads=heads)))


def write_gzip(path,value):
    path.write_bytes(gzip.compress((json.dumps(value,separators=(',',':'))+'\n').encode(),mtime=0))


def main():
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert len(full)==9 and sum(map(len,full.values()))==1036
    rows=[full[p][1:] for p in NAMES];tiny_cases=tiny()
    (HERE/'tiny.json').write_text(json.dumps(tiny_cases,indent=2)+'\n',encoding='utf-8')
    results=[]
    for seed in (634000,634001):
        generated=source(seed,list(map(len,rows)))
        (HERE/f'source_{seed}.json').write_text(json.dumps(generated,indent=2)+'\n',encoding='utf-8')
        answer=search(generated['rows'],83,37,LIMITS)
        assert answer['status'] not in ('UNSAT','UNSAT_ANCHOR')
        filename=f'control_{seed}.json.gz';write_gzip(HERE/filename,answer)
        results.append(dict(case=str(seed),file=filename,status=answer['status'],states=answer['states'],tests=answer['tests']))
        print('control',seed,answer['status'],answer['states'],answer['tests'],flush=True)
    answer=search(rows,83,37,LIMITS);write_gzip(HERE/'target.json.gz',answer)
    results.append(dict(case='target',file='target.json.gz',status=answer['status'],states=answer['states'],tests=answer['tests']))
    files=[ROOT/'data/corpus.json',HERE/'PLAN.md',Path(__file__)]
    out=dict(hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
             coordinates='zero-based header-inclusive half-open; payload=raw-1',
             full_corpus_symbols=1036,payload_symbols=1027,results=results)
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print('target',answer['status'],answer['states'],answer['tests'],flush=True)


if __name__=='__main__':
    main()
