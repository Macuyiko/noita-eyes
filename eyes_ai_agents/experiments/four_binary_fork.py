from four_binary_closure import *
import random
P=Path(__file__)
def paths(n):
    for bits in product([0,1],repeat=n):
        yield bits
def track(perm,bits):
    d=list(range(83))
    for b in bits:d=[d[i] for i in perm] if b else d[1:]+d[:1]
    return d
def survey(key,rows,lo):
    p=key['perm']
    ends={'W1':96,'E2':106}
    maps=[]
    for k,i in lo.items():
        fixed={c:key['roots'][k].index(c) for c in set(rows[k][i:ends[k]])}
        maps.append([{c:d[j] for c,j in fixed.items()} for d in (track(p,b) for b in paths(i-25))])
    common=sorted(maps[0][0].keys() & maps[1][0].keys())
    best=min(sum(u[c]!=v[c] for c in common) for u in maps[0] for v in maps[1])
    return dict(common=len(common),min_disagreements=best,pairs=len(maps[0])*len(maps[1]))
def probes():
    rng=random.Random(2111)
    lo={'W1':30,'E2':35}
    for _ in range(5):
        d=rng.sample(range(83),83);p=rng.sample(range(83),83)
        key=dict(perm=p,roots={});rows={}
        for k,t in lo.items():
            pos=track(p,rng.choice(list(paths(t-25))))
            z=key['roots'][k]=[d[i] for i in pos]
            rows[k]=[0]*t
            for i in range(t,106):
                h=rng.choice([0,2,4,6,8])
                rows[k].append(z[h]);z=[z[a] for a in p] if h==0 else z[1:]+z[:1]
        assert survey(key,rows,lo)['min_disagreements']==0
def cases():
    for e,b in enumerate_cases(data):
        if sum(map(sum,b.values()))==3 and (item:=layout(data,e,b)) and not closure(*item):
            for j in [0,1]:yield e,b,j
def approaches(e,b,j):
    f,ids=layout(data,e,b)
    f=f|{('W1',30+j),('E2',35+j)}
    ids=ids|{(k,start+i):999+i for k,start in [('W1',30),('E2',35)] for i in [0,1]}
    ids.update({(k,i):1100+100*n+i for n,(k,end) in enumerate([('W1',30),('E2',35)]) for i in range(25,end)})
    for a in paths(5):
        for z in paths(10):

            if any(a) and any(z) and a.index(1)==z.index(1):continue
            ev=f|{(k,25+i) for k,q in [('W1',a),('E2',z)] for i,v in enumerate(q) if v}
            if closure(ev,ids):continue
            yield ev,ids
if __name__=='__main__':
    probes()
    docs=[]
    for ext,lo in [('three',{'W1':32,'E2':37}),('retry',{'W1':30,'E2':35})]:
        source=P.with_name('four_binary_'+ext+'.json')
        for v in json.loads(source.read_bytes()):
            if 'perm' in v:docs.append(survey(v,data,lo)|dict(key=sha256(json.dumps(v,sort_keys=True).encode()).hexdigest()))
    print([(d['pairs'],d['common'],d['min_disagreements']) for d in docs])

    P.with_suffix('.json').write_text(json.dumps(dict(docs=docs,controls=5,seed=2111,coordinates='raw zero-based header-inclusive common state at raw25',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [P,src,P.with_name('four_binary_three.json'),P.with_name('four_binary_retry.json')]}),indent=1))
