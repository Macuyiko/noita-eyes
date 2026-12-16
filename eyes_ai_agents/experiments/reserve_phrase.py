"""Exact additive placement on a mixed-header, one-class 43-cycle opening."""
import csv
import hashlib
import itertools
import json
from pathlib import Path
import random
import re
from collections import Counter, defaultdict
from rotating_reserve_opening import ROOT, row_for


def euler(text,rng):
    if not text:
        return text
    edges=defaultdict(list)
    for a,b in zip(text,text[1:]):
        edges[a].append(b)
    for v in edges.values():
        rng.shuffle(v)
    trail=[text[0]]
    out=[]
    while trail:
        v=trail[-1]
        if edges[v]:
            trail.append(edges[v].pop())
        else:
            out.append(trail.pop())
    result=''.join(reversed(out))
    assert Counter(zip(text,text[1:]))==Counter(zip(result,result[1:]))
    return result


def relations(pt,ct,n):
    graph=defaultdict(list)
    for t,(a,b) in enumerate(zip(pt,ct)):
        graph[b].append((a,t))
        graph[a].append((b,-t))
    seen=set()
    pieces=[]
    for first in graph:
        if first in seen:
            continue
        shifts={first:0}
        todo=[first]
        while todo:
            a=todo.pop()
            for b,d in graph[a]:
                x=(shifts[a]+d)%n
                if b in shifts and shifts[b]!=x:
                    return
                if b not in shifts:
                    shifts[b]=x
                    todo.append(b)
        seen.update(shifts)
        p=[v for k,v in shifts.items() if isinstance(k,str)]
        c=[v for k,v in shifts.items() if isinstance(k,int)]
        if len(set(p))!=len(p) or len(set(c))!=len(c):
            return
        pieces.append((shifts,p,c))
    return pieces


def layouts(k,r):
    for holes in itertools.combinations(range(r),r-k):
        if holes!=min(tuple(sorted((x+i)%r for x in holes)) for i in range(r)):
            continue
        p=row_for(2,sorted(set(range(r))-set(holes)),k,r)
        cycle=[2*k]
        while p[cycle[-1]]!=cycle[0]:
            cycle.append(p[cycle[-1]])
        assert len(cycle)==k+r
        yield holes,cycle,sum(1<<i for i,h in enumerate(cycle) if h<3*k)


def solve(parts,chart,k,r):
    n=k+r
    full=(1<<n)-1
    options=[]
    minimum=0
    for idx,(_,p,c) in enumerate(parts):
        pm=sum(1<<v for v in p)
        cm=sum(1<<v for v in c)
        opts=[]
        for x in range(n):
            if not pm&~chart:
                debt=(cm&~chart).bit_count()
                if debt<=r-k:
                    opts.append((debt,pm,cm,x))
            pm=((pm<<1)&full)|(pm>>(n-1))
            cm=((cm<<1)&full)|(cm>>(n-1))
        if not opts:
            return
        minimum+=min(q[0] for q in opts)
        if minimum>r-k:
            return
        options.append((idx,sorted(opts)))
    options.sort(key=lambda g:len(g[1]))
    def visit(i,p,c,debt):
        if i==len(options):
            return {}
        idx,opts=options[i]
        for price,pm,cm,x in opts:
            if price+debt>r-k:
                break
            if not (p&pm or c&cm):
                rest=visit(i+1,p|pm,c|cm,debt+price)
                if rest is not None:
                    rest[idx]=x
                    return rest
    return visit(0,0,0,0)


def witness(pt,ct,parts,placement,cycle,k,r):
    slots={a:cycle[(v+placement[i])%(k+r)] for i,(sh,_,_) in enumerate(parts) for a,v in sh.items()}
    letters=set(pt)
    labels=set(ct)
    assert len({slots[a] for a in letters})==len(letters)
    assert len({slots[b] for b in labels})==len(labels)
    assert all(2*k<=slots[a]<3*k for a in letters)
    assert sum(slots[b]>=3*k for b in labels)<=r-k
    physical={s:cycle[(i+1)%len(cycle)] for i,s in enumerate(cycle)}
    pos={b:slots[b] for b in labels}
    for a,b in zip(pt,ct):
        assert slots[a]==pos[b]
        pos={c:physical[x] for c,x in pos.items()}
    return dict(letters={a:slots[a] for a in letters},cards={b:slots[b] for b in labels})


if __name__=='__main__':
    corpus=ROOT/'data/corpus.json'
    source=ROOT/'experiments/book_source/resources/common.csv'
    rng=random.Random(1398)
    with source.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.reader(f)
        en=next(reader).index('en')
        fields={v[0]:re.sub('[^a-z]','',v[en].lower()) for v in reader if v and
                ('book' in v[0].lower() or 'tablet' in v[0].lower())}
    assert len(fields)==63
    ct=json.loads(corpus.read_text())['full']['E1'][1:25]
    shapes=list(layouts(20,23))
    # Construct true positive words from a physical mixed header: 20 initially
    # agreed active slots plus three spare reserve slots shared by both headers.
    for holes,cycle,chart in rng.sample(shapes,10):
        chosen=[x for x in range(43) if (chart>>x)&1]
        chosen+=rng.sample([x for x in range(43) if not (chart>>x)&1],3)
        p=[]
        c=[]
        for t in range(24):
            available=[x for x in chosen if chart>>((x+t)%43)&1]
            if not available:
                break
            x=rng.choice(available)
            c.append(x)
            p.append(chr(65+(x+t)%43))
        parts=relations(p,c,43)
        answer=solve(parts,chart,20,23)
        assert answer is not None
        witness(p,c,parts,answer,cycle,20,23)
    results={}
    for name,pool in [('books',fields),('bigram_control',{k:euler(v,rng) for k,v in fields.items()})]:
        candidates=structural=0
        fits=[]
        for field,s in pool.items():
            for start in range(len(s)-23):
                word=s[start:start+24]
                candidates+=1
                parts=relations(word,ct,43)
                if parts is None:
                    continue
                structural+=1
                for holes,cycle,chart in shapes:
                    answer=solve(parts,chart,20,23)
                    if answer is not None:
                        fits.append(dict(field=field,start=start,word=word,holes=holes,
                                         witness=witness(word,ct,parts,answer,cycle,20,23)))
                        break
        print(name,candidates,structural,len(fits),flush=True)
        results[name]=dict(candidates=candidates,structural=structural,fits=fits)
    files=[source,corpus,Path(__file__),Path(__file__).with_name('rotating_reserve_opening.py')]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        coords='raw E1/W1/E2[1:25); source offsets in lowercase ASCII letters per field, zero-based',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})))
