import hashlib
import itertools
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARAM = (83, 33, 8, 41)
WORDS = [(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33)]

def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def relation(param):
    p,d,s,k = param
    out=[]
    for a,b,c in itertools.product(range(k), repeat=3):
        x=(a+d+s)%p
        if x == b: continue  # adjacent identical output, not ABA
        x=((b if x==(b+d)%p else x)+s)%p
        # At the third output the first card must be selected again.
        if c==x: out.append((a,b,c))
    return out

def encrypt(heads,key,param=PARAM):
    p,d,s,k=param
    rows=[]
    for row in heads:
        deck=key[:]; ct=[]
        for h in row:
            assert 0<=h<k
            ct.append(deck[h]); j=(h+d)%p
            deck[h],deck[j]=deck[j],deck[h]
            if s: deck=deck[-s:]+deck[:-s]
        rows.append(ct)
    return rows

def topology(rows,offset,policy):
    paths=[]; prefix={}; parent=[]
    for row in rows:
        path=[]
        for j in range(len(row)):
            word=tuple(row[:j+1])
            if word not in prefix:
                prefix[word]=len(parent); parent.append(len(parent))
            path.append(prefix[word])
        paths.append(path)
    def root(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]; x=parent[x]
        return x
    if policy:
        for a,u,b,v,n in WORDS:
            for t in range(n):
                x,y=root(paths[a][u-offset+t]),root(paths[b][v-offset+t])
                parent[max(x,y)]=min(x,y)
    return [[root(v) for v in path] for path in paths]

def analyze(rows,offset,policy,known=None):
    paths=topology(rows,offset,policy)
    dom={v:set(range(41)) for path in paths for v in path}
    observations=[]
    for n,row in enumerate(rows):
        for j in range(len(row)-2):
            if row[j]==row[j+2] and row[j]!=row[j+1]:
                observations.append(dict(panel=n,raw_start=j+offset,
                    outputs=row[j:j+3],variables=paths[n][j:j+3]))
    tuples=relation(PARAM); rounds=0; changed=True
    while changed:
        changed=False; rounds+=1
        for obs in observations:
            vs=obs['variables']; support={v:set() for v in vs}
            for values in tuples:
                assigned=dict(zip(vs,values))
                if any(assigned[v]!=x or x not in dom[v] for v,x in zip(vs,values)): continue
                for v,x in assigned.items(): support[v].add(x)
            for v,new in support.items():
                if new!=dom[v]: dom[v]=new; changed=True
    if known is not None:
        for path,heads in zip(paths,known):
            for v,h in zip(path,heads): assert h in dom[v]
    return dict(input_hash=digest(rows),offset=offset,policy=policy,
        cells=sum(map(len,rows)),classes=len(dom),aba=observations,rounds=rounds,
        initial_mass=41*len(dom),final_mass=sum(map(len,dom.values())),
        empty=sum(not v for v in dom.values()),
        restricted={str(v):sorted(a) for v,a in dom.items() if len(a)!=41})

def fresh(raw):
    rows=[r[1:] for r in raw]; paths=topology(rows,1,True)
    neighbors={v:set() for path in paths for v in path}
    branches={}
    for row,path in zip(rows,paths):
        for j,v in enumerate(path): branches.setdefault(tuple(row[:j]),set()).add(v)
    for group in branches.values():
        for v in group: neighbors[v].update(group-{v})
    rng=random.Random(832000); key=rng.sample(range(83),83); chosen={}
    for v in sorted(neighbors):
        forbidden={chosen[w] for w in neighbors[v] if w in chosen}
        start=rng.randrange(41)
        chosen[v]=next((start+t)%41 for t in range(41) if (start+t)%41 not in forbidden)
    heads=[[chosen[v] for v in path] for path in paths]
    generated=encrypt(heads,key)
    assert topology(generated,1,True)==paths
    return dict(seed=832000,key=key,inputs=heads,rows=generated,key_hash=digest(key))

def preflight():
    counts=[]
    for param in [(5,1,1,2),(7,2,1,3),PARAM]:
        p,d,s,k=param; expected=set(relation(param)); actual=set()
        for heads in itertools.product(range(k),repeat=3):
            ct=encrypt([heads],list(range(p)),param)[0]
            if ct[0]==ct[2] and ct[0]!=ct[1]: actual.add(heads)
        assert expected==actual
        counts.append(dict(param=param,words=k**3,aba=len(actual)))
    return counts

def main():
    corpus=ROOT/'data/corpus.json'
    assert hashlib.sha256(corpus.read_bytes()).hexdigest()=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    data=json.loads(corpus.read_bytes()); raw=[data['full'][n] for n in data['names']]
    assert sum(map(len,raw))==1036
    src=json.loads((ROOT/'experiments/naugam_eager_cnf/source.json').read_bytes())
    assert encrypt(src['inputs'],src['key'])==src['rows']
    freshsrc=fresh(raw)
    (HERE/'fresh.json').write_text(json.dumps(freshsrc,indent=2)+'\n')
    controls=[]
    for source in [src,freshsrc]:
        for policy in [False,True]:
            controls.append(analyze(source['rows'],1,policy,source['inputs']))
    target=[analyze([r[offset:] for r in raw],offset,policy)
            for offset in [0,1] for policy in [False,True]]
    result=dict(parameter=PARAM,words_raw=WORDS,preflight=preflight(),
        relation=relation(PARAM),controls=controls,target=target,
        hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                for p in [corpus,HERE/'PLAN.md',HERE/'run.py',HERE/'fresh.json',ROOT/'experiments/naugam_eager_cnf/source.json']})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    for label,rs in [('controls',controls),('target',target)]:
        for r in rs: print(label,r['offset'],r['policy'],'ABA',len(r['aba']),'classes',r['classes'],'mass',r['initial_mass'],r['final_mass'],'empty',r['empty'])
    print('PREFLIGHT',result['preflight'])

if __name__=='__main__': main()
