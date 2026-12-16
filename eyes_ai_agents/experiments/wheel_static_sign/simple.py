import itertools
import json
import random
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from run import ALL, CORPUS, HERE, N, OLD, propagate, rejected, sha


def mirror(bits):
    return tuple(1-x for x in reversed(bits))


def sign_tables(k):
    cases={}
    for cuts in range(3):
        for pivots in itertools.combinations(range(1,k),cuts):
            for first in (0,1):
                bits=tuple((first+sum(h>=i for i in pivots))%2 for h in range(k))
                cases.setdefault(min(bits,mirror(bits)),set()).add('few_changes')
    for period in range(1,7):
        for key in itertools.product((0,1),repeat=period):
            bits=tuple(key[i%period] for i in range(k))
            cases.setdefault(min(bits,mirror(bits)),set()).add('periodic')
    return cases


def generate(rows,k,step,style,seed):
    rng=random.Random(seed)
    order=rng.sample(range(N),N)
    if style=='few_changes':
        i,j=sorted(rng.sample(range(2,k-1),2))
        bit=tuple(int(i<=h<j) for h in range(k))
    else:
        base=(0,1,1,0,1)
        bit=tuple(base[h%len(base)] for h in range(k))
    chart=[order.index(c) for c in range(N)]
    canonical=min(bit,mirror(bit))
    seen={(): ((),0)}
    choices={}
    for row in rows:
        for t in range(len(row)):
            prefix,node=tuple(row[:t]),tuple(row[:t+1])
            if node in seen:
                continue
            stem,phase=seen[prefix]
            used=choices.setdefault(prefix,set())
            h=rng.choice([h for h in range(k) if h not in used])
            used.add(h)
            symbol=order[(h-phase)%N]
            seen[node]=stem+(symbol,),(phase+step*(2*bit[h]-1))%N
    ciphertext=[seen[tuple(row)][0] for row in rows]
    if canonical!=bit:
        chart=[(k-1-r)%N for r in chart]
    for row in ciphertext:
        p=0
        for c in row:
            h=(chart[c]+p)%N
            assert h<k
            p=(p+step*(2*canonical[h]-1))%N
    return ciphertext,chart,canonical


def job(spec):
    kind,raw,k,rows,truth=spec
    tree=OLD['WHEEL']['build_trie'](rows)
    templates=sign_tables(k)
    scan=[]
    counts=Counter()
    for bits,groups in sorted(templates.items()):
        status,ranks,actual,trace=propagate(tree,k,k,bits,16)
        assert tuple(actual)==bits
        if truth and bits==tuple(truth['bits']):
            assert not rejected(status) and all((v>>r)&1 for v,r in zip(ranks,truth['chart']))
        scan.append(dict(bits=''.join(map(str,bits)),status=status,remaining=trace[-1][0] if trace else None))
        for group in groups:
            counts[group,status]+=1
    assert not truth or tuple(truth['bits']) in templates
    coverage={kind: {stat:v for (name,stat),v in counts.items() if name==kind} for kind in ('few_changes','periodic')}
    return dict(kind=kind,k=k,raw=raw,known=truth,counts=coverage,scan=scan,
                ciphertext_sha256=sha(json.dumps(rows).encode()))


def main():
    raw=CORPUS.read_bytes()
    ct=json.loads(raw)
    full=[ct['full'][n] for n in ct['names']]
    assert sum(map(len,full))==1036
    jobs=[]
    for f in (0,1):
        rows=[r[f:] for r in full]
        for s in range(21,41):
            jobs.append(('eyes',f,s,rows,None))
        for s,style in itertools.product((27,37),('few_changes','periodic')):
            control,chart,bits=generate(rows,s,s,style,119700+10*f+s)
            jobs.append((style,f,s,control,dict(chart=chart,bits=bits)))
    out=dict(corpus_sha256=sha(raw),code_sha256=sha(Path(__file__).read_bytes()),
             support_sha256=sha((HERE/'run.py').read_bytes()),cases=[])
    with ProcessPoolExecutor(max_workers=8) as pool:
        for row in pool.map(job,jobs):
            out['cases'].append(row)
            dest=HERE/'simple.json'
            staged=dest.with_suffix('.tmp')
            staged.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
            staged.replace(dest)
            print(row['kind'],row['raw'],row['k'],row['counts'],flush=True)


if __name__=='__main__':
    main()
