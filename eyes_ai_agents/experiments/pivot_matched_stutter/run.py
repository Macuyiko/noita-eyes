import itertools
import json
import random
import time
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
W=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33),(0,34,1,34,16)]
PAIRS=list(itertools.combinations(range(13),2));SLOT={p:i for i,p in enumerate(PAIRS)}
HEADS=list(itertools.combinations(range(1,13),2));CODE={p:i for i,p in enumerate(HEADS)}
TAU=[1,2,0]+list(range(3,13))

def digest(x):return sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def sha(p):return sha256(p.read_bytes()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')

def step(head,op,labels):
    h=head[:]
    if op>=66:return labels[78+op-66],h
    i,j=HEADS[op];eye=labels[SLOT[tuple(sorted((h[i],h[j])))]]
    h[0],h[i],h[j]=h[i],h[j],h[0]
    return eye,h

def stats(rows):
    maps=[dict(zip(rows[a][s:s+n],rows[b][t:t+n],strict=True)) for a,s,b,t,n in W]
    adjacency={i:set() for i in range(83)}
    for m in maps:
        for a,b in m.items():adjacency[a].add(b);adjacency[b].add(a)
    todo=set(adjacency);components=[]
    while todo:
        c={min(todo)};stack=list(c)
        while stack:
            for y in adjacency[stack.pop()]-c:c.add(y);stack.append(y)
        components.append(sorted(c));todo-=c
    return dict(domains=[len(m) for m in maps],fixed=[sum(a==b for a,b in m.items()) for m in maps],
                maps=maps,components=sorted(components,key=lambda c:(-len(c),c)))

def source(seed,lengths,template,deadline):
    transform=lambda s:SLOT[tuple(sorted(TAU[v] for v in PAIRS[s]))]
    fixedslots=[s for s in range(78) if transform(s)==s]
    moved=[s for s in range(78) if transform(s)!=s]
    for attempt in range(1000):
        assert time.monotonic()<deadline,'Frozen overall generation budget exhausted'
        rng=random.Random(seed*1000+attempt)
        headers=rng.sample(list(itertools.combinations(range(3,12),2)),9)
        fixed={SLOT[(1,2)]:66,SLOT[(2,12)]:5}
        fixed.update({SLOT[p]:c for p,c in zip(headers,[50,80,36,76,63,34,27,77,33],strict=True)})
        remaining=rng.sample([c for c in range(83) if c not in fixed.values()],83-len(fixed))
        labels=[fixed[s] if s in fixed else remaining.pop() for s in range(83)]
        labels[78:]=sorted(labels[78:])
        points=[(p,t) for p,n in enumerate(lengths) for t in range(n)];parent={p:p for p in points}
        def root(x):
            while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
            return x
        for a,s,b,t,n in W:
            for i in range(n):parent[root((a,s+i))]=root((b,t+i))
        codes={root(x):rng.randrange(71) for x in points}
        prefixes=[]
        for p,header in enumerate(headers):
            initial=[CODE[header],CODE[(1,2)],CODE[(1,12)]]
            word=initial+[op for op in reversed(initial) for _ in range(2)]
            for _ in range(8):word.extend([rng.randrange(66)]*3)
            assert len(word)==33
            head=list(range(13))
            for t,op in enumerate(word):codes[root((p,t))]=op;_,head=step(head,op,labels)
            assert head==list(range(13));prefixes.append(word)
        codes[root((0,33))]=66;codes[root((1,33))]=CODE[(1,2)]
        planted=False
        for trial in range(1000):
            a=rng.choice(moved);orbit={a,transform(a),transform(transform(a))}
            d=rng.choice([s for s in moved if s not in orbit])
            roles={51:a,26:transform(a),65:d,14:78,48:79}
            for old,slot in zip([21,70,47,44,42,19,13,49],rng.sample(fixedslots,8),strict=True):roles[old]=slot
            head=list(range(13));word=[]
            for c in template:
                slot=roles[c]
                if slot>=78:op=66+slot-78
                else:
                    i,j=sorted(head.index(v) for v in PAIRS[slot])
                    if i==0:break
                    op=CODE[(i,j)]
                eye,head=step(head,op,labels);assert eye==labels[slot];word.append(op)
            else:
                for i,op in enumerate(word):codes[root((0,34+i))]=op
                planted=True;break
        if not planted:continue
        rows=[];inputs=[];entries=[]
        for p,n in enumerate(lengths):
            head=list(range(13));row=[];ops=[]
            for t in range(n):
                if p in (0,1) and t==34:entries.append(head[:])
                op=codes[root((p,t))];eye,head=step(head,op,labels)
                row.append(eye);ops.append(op)
            rows.append(row);inputs.append(ops)
        if set(itertools.chain.from_iterable(rows))!=set(range(83)):continue
        if any(a==b for row in rows for a,b in zip(row,row[1:])):continue
        assert len(set(row[0] for row in rows))==9 and all(row[1:3]==[66,5] for row in rows)
        assert all(inputs[a][s:s+n]==inputs[b][t:t+n] for a,s,b,t,n in W)
        profile=stats(rows);m=profile['maps'][-1]
        assert len(m)==13 and sum(a==b for a,b in m.items())==10
        assert entries[0]==list(range(13)) and entries[1]==TAU
        assert all(m.get(labels[roles[c]])==labels[transform(roles[c])] if roles[c]<78
                   else m.get(labels[roles[c]])==labels[roles[c]] for c in set(template))
        chart=[labels.index(c) for c in range(83)]
        return dict(seed=seed,attempt=attempt,stutter_trials=trial+1,rows=rows,inputs=inputs,
                    labels=labels,chart=chart,roles=roles,prefixes=prefixes,stutter_entries=entries,
                    profile=profile,key_sha256=digest(chart),inputs_sha256=digest(inputs),rows_sha256=digest(rows))
    raise RuntimeError('Frozen generation-attempt budget exhausted')

def main():
    start=time.monotonic();corpus=ROOT/'data/corpus.json'
    full=json.loads(corpus.read_bytes())['full'];rows=[full[n] for n in NAMES]
    assert sum(map(len,rows))==1036
    template=rows[0][34:50]
    sources=[source(750000+i,list(map(len,rows)),template,start+120) for i in range(2)]
    save('sources.json',sources)
    out=dict(status='GENERATED',seconds=time.monotonic()-start,
             actual_profile=stats(rows),sources=[dict(seed=s['seed'],attempt=s['attempt'],stutter_trials=s['stutter_trials'],
              domains=s['profile']['domains'],fixed=s['profile']['fixed'],main_component=len(s['profile']['components'][0])) for s in sources],
             actual_fit=False,unknown_key_recovery=False,windows=W,
             coordinates='zero-based/header-inclusive/half-open',
             hashes={str(p.relative_to(ROOT)):sha(p) for p in [corpus,HERE/'PLAN.md',Path(__file__),HERE/'sources.json']})
    save('result.json',out);print(json.dumps({k:v for k,v in out.items() if k not in ('actual_profile','hashes')}))

if __name__=='__main__':main()
