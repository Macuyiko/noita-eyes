from clip_path import *
import clip_irregular as old
A=Path(__file__)
rng=random.Random(2139)
def sha(x):return hashlib.sha256(x).hexdigest()
def plant(data,p,k):
    triple=(0,1,p)
    while True:
        a=rng.randrange(p+1,42)
        shifts=[a,83-a]+rng.sample(range(p+1,83-p),k-2)
        table={s+j-1:s for s in shifts for j in triple}
        if len(table)==k*3:break
    ring=rng.sample(range(83),83)
    pos=bytes(ring.index(x) for x in range(83))
    rows={};used=set()
    for name,row in data.items():
        r=row[:1];deck=ring[:]
        for i in range(1,len(row)):
            h=[a,83-a,a][i-1] if i<=3 else rng.choice(list(table))
            vis=deck.copy();vis.remove(r[-1]);r.append(vis[h])
            step=table[h];deck=deck[step:]+deck[:step]
            assert deck.index(r[-1]) in triple
            used.add(step)
        rows[name]=r
    assert used==set(shifts)
    edges,order,lag=graph(rows)
    triples=b''.join(bytes(t) for t in sorted({tuple(r[i:i+3]) for r in rows.values() for i in range(1,len(r)-2)}))
    res=[]
    for f,extra in [(old.L,()),(L,(triples,len(triples)//3))]:
        for pin in (pos,None):
            code=ct.c_int()
            assert f.evalset(edges,order,bytes(shifts),1,100000,ct.byref(code),k,p,lag,pin,*extra)==1
            assert code.value==-3 or (not pin and code.value==-1),code.value
            res.append(code.value)
    return dict(p=p,k=k,S=shifts,checks=res,key=sha(bytes(ring+shifts+[p])),rows=sha(bytes(sum(rows.values(),[]))))
def verify():
    data=json.loads(C.read_bytes())['full']
    classes=defaultdict(int)
    for tri in itertools.combinations(range(83),3):
        v=min((z-x)*pow((y-x)%83,-1,83)%83 for x,y,z in itertools.permutations(tri))
        classes[v]+=1
    assert sorted(classes)==[2]+shapes() and len(classes)==14
    r1,r2=[json.loads(path.with_suffix('.json').read_bytes()) for path in (old.J,J)]
    raw=old.J.with_suffix('.bin').read_bytes()
    pending={raw[j:j+5] for j in range(0,len(raw),5)}
    assert len(raw)==5*len(pending) and not J.with_suffix('.bin').read_bytes()
    assert all(tuple(x[1:])==tuple(sorted(set(x[1:]))) and x[4]<83 and x[0] in shapes() for x in pending)
    n=Counter(x[0] for x in pending)
    for j in shapes():
        a,b=r1[str(j)][0],r2[str(j)][0]
        assert a['cases']==math.comb(83,4) and a['fit']==b['fit']==b['cap']==0
        assert a['cap']==b['cases']==n[j]
    keys=[plant(data,p,k) for p in shapes() for k in (4,5) for i in range(2)]
    print(classes,len(pending),len(keys),Counter(tuple(x['checks']) for x in keys),max(x[0]['maxnodes'] for x in r2.values()))
    files=[C,P,Q,A]+[path.with_suffix(x) for x in ('.py','.c','.bin','.json') for path in (old.J,J)]
    A.with_suffix('.json').write_text(json.dumps(dict(coords='Zero based header inclusive all nine raw[1,end), all exposed, no plaintext ties',seed=2139,classes=classes,cases=13*math.comb(83,4),pending=len(pending),keys=keys,hashes={v.name:sha(v.read_bytes()) for v in files}),indent=1))
if __name__=='__main__':verify()
