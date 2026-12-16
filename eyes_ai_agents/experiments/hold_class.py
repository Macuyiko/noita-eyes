"""Necessary token displacement checks for arbitrary input-selected rotations."""
import itertools,json,hashlib,random,math
from pathlib import Path
src=Path(__file__)
corpus=src.parents[1]/'data/corpus.json'
D=json.loads(corpus.read_bytes())['full']
windows={'H3':('E4',68,'W4',71,34),'H5':('W1',29,'E2',34,28),'H1':('E2',39,'E2',74,32),'W1S':('W1',33,'W1',63,33),'H6':('W1',60,'E2',70,27)}
def tokens(r,h):
    a=list(range(83));t=[]
    for c in r:
        assert c!=h
        t.append(a[c]);a[h]=a[c];h=c
    return t
def check(e):
    g={}
    for a,b,w in e:
        g.setdefault(a,[]).append((b,w));g.setdefault(b,[]).append((a,-w))
    def ok(x,y):
        o={}
        for a in g:
            if a in o:continue
            o[a]=0;todo=[a];u={0}
            for b in todo:
                for c,w in g[b]:
                    z=(o[b]+(x if abs(w)==1 else y)*(1 if w>0 else -1))%82
                    if c in o:
                        if o[c]!=z:return False
                    elif z in u:return False
                    else:o[c]=z;todo.append(c);u.add(z)
        return True
    # Multiply both offsets and the chart by a unit to normalize the first offset.
    return sum(ok(x,y) for x in [0,1,2,41]for y in range(82))
def canon(edges):
    m={}
    return tuple((m.setdefault(a,len(m)),m.setdefault(b,len(m)),w)for a,b,w in edges)
cache={}
def audit(t,win):
    m={name:list(zip(t[k][i:i+n],t[l][j:j+n])) for name,(k,i,l,j,n) in win.items()}
    solo={name:[(i,j)for i,j in itertools.combinations(range(len(e)),2)if (e[i][0]==e[j][0])!=(e[i][1]==e[j][1])]for name,e in m.items()}
    pairs={}
    for a,b in itertools.combinations(m,2):
        e=canon([(i,j,w)for w,k in enumerate([a,b],1) for i,j in m[k][1:]])
        if e not in cache:cache[e]=check(e)
        pairs[a+'+'+b]=cache[e]
    return solo,pairs
def plant(seed,n):
    rng=random.Random(seed)
    deck=rng.sample(range(83),83)
    shifts=rng.sample(range(82),n)
    table=[rng.choice(shifts) for _ in range(37)]
    win={};t={}
    for name in ['a','b']:
        word=rng.choices(range(37),k=32)
        win[name]=(name+'L',11,name+'R',16,32)
        for side,length in [('L',11),('R',16)]:
            d=deck[:];r=[];phase=0
            for p in rng.choices(range(37),k=length)+word:
                q=(p+phase)%82
                r.append(d[q]);d[q],d[82]=d[82],d[q]
                phase=(phase+table[p])%82
            t[name+side]=tokens(r,deck[82])
    solo,pairs=audit(t,win)
    assert not any(solo.values()) and pairs['a+b']
    return hashlib.sha256(bytes(deck+table)).hexdigest()
if __name__=='__main__':
    digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    result=dict(corpus=digest(corpus),script=digest(src),coordinates='raw zero-based header-inclusive half-open',windows=windows)
    for base in (0,1):
        results={}
        for h in sorted(set(range(83))-{r[base]for r in D.values()}):
            t={k:[None]*base+tokens(v[base:],h) for k,v in D.items()}
            key=json.dumps(audit(t,windows))
            results.setdefault(key,[]).append(h)
        result[base]=[dict(spares=hs,checks=json.loads(k))for k,hs in results.items()]
        print(base,len(results),len(cache))
        for k,hs in results.items():print(len(hs),k)
    result['plant_hashes']=[plant(22460+i,n)for i,n in enumerate([1,2,3,5,37]*2)]
    src.with_suffix('.json').write_text(json.dumps(result,indent=2))
