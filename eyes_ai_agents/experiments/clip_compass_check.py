from clip_compass_direct import *
W=Path(__file__)
rng=random.Random(2140)
def sha(x):return hashlib.sha256(x).hexdigest()
def plant(p):
    # First 3 turns +16,-16,+16 force an observed lag-two return.
    ring=rng.sample(range(83),83)
    headers={r[0] for r in data.values()}
    ring.sort(key=lambda x:x not in headers)
    tab={0:0,p:1,81:82,15+p:16,66:67}
    for s in (16,67):
        for j in (0,1,p):
            if p<=s+j-1<82:tab.setdefault(s+j-1,s)
    rows={};used=set()
    for k,row in data.items():
        deck=ring[:];r=row[:1]
        for t in range(1,len(row)):
            h=[15+p,66,15+p][t-1] if t<4 else rng.choice(list(tab))
            vis=deck.copy();vis.remove(r[-1]);r.append(vis[h])
            delta=tab[h];used.add(delta);deck=deck[delta:]+deck[:delta]
            assert deck.index(r[-1]) in (0,1,p)
        rows[k]=r
    assert used=={0,1,16,67,82}
    e,o,l=graph(rows)
    triples=b''.join(bytes(t) for t in sorted({tuple(r[i:i+3]) for r in rows.values() for i in range(1,len(r)-2)}))
    codes=[]
    for pin in (bytes(ring.index(x) for x in range(83)),None):
        v=ct.c_int()
        assert L.evalset(e,o,bytes(sorted(used)),1,100000,ct.byref(v),5,p,l,pin,triples,len(triples)//3)==1
        assert v.value==-3 or (pin is None and v.value==-1)
        codes.append(v.value)
    return dict(p=p,key=sha(bytes(ring+sum(map(list,sorted(tab.items())),[]))),rows=sha(bytes(sum(rows.values(),[]))),codes=codes)
def load(p):return json.loads(p.with_suffix('.json').read_bytes())
def receipts(src,inputs,classes,steps):
    first=load(src);buf=src.with_suffix('.bin').read_bytes()
    todo={buf[i:i+6] for i in range(0,len(buf),6)}
    assert len(buf)==6*len(todo) and all(t[1:] in inputs for t in todo)
    assert set(map(int,first))==set(classes)
    hist=Counter(t[0] for t in todo)
    for p in classes:
        n=len(inputs)
        for obj in first[str(p)]:
            assert n==obj['cases'] and not obj['fit']
            n=obj['cap']
        assert hist[p]==n
    for level in steps:
        assert len(level)==len(todo) and {bytes(t) for t,v in level}==todo and all(v>=-1 for t,v in level)
        todo={bytes(t) for t,v in level if v==-1}
    assert not todo
if __name__=='__main__':
    allsets=set(symmetric());ap=set(turns());full=[2]+shapes()
    assert len(allsets)==83*41*40//2 and len(ap)==3403 and ap<=allsets
    for s in allsets:
        center=sum(s)*pow(5,-1,83)%83
        assert {(2*center-x)%83 for x in s}==set(s)
    r=load(F)
    last=batch([bytes(t) for t,v in r if v<0],30000000,data)
    receipts(A,ap,full,[r,last])
    receipts(T,allsets-ap,shapes(),load(U))
    # Fill in the equally spaced triples here as a standalone check.
    stats,remaining=stage(data,b''.join(sorted(allsets-ap)),5,2,[20000,1000000])
    assert not remaining
    direct=load(V)
    assert [p for p,v in direct]==full and all(len(v)==41 and min(v)>=0 for p,v in direct)
    planted=[plant(p) for p in full for _ in range(2)]
    print(Counter(tuple(v['codes']) for v in planted))
    files=[C,P,Q,W,J,J.with_suffix('.c')]
    for src in [A,F,T,U,V]:
        files.extend(v for ext in ('.json','.py','.bin') if (v:=src.with_suffix(ext)).exists())
    W.with_suffix('.json').write_text(json.dumps(dict(seed=2140,scope='Raw[1,end), zero based header inclusive, all exposed, no plaintext ties',shapes=full,sets=len(allsets),cases=len(full)*len(allsets),ap_final=last,regular=stats,plants=planted,hashes={v.name:sha(v.read_bytes()) for v in files}),indent=1))
