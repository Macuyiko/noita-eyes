from body_single_break_audit import *
P=Path(__file__)
def join(words):
    edges=defaultdict(list);visits=[]
    for j,(w,y,cut) in enumerate(words):
        last={}
        for i,c in enumerate(w):
            a=j,i>=cut,y[i]
            visits.append((c,a,i))
            if a in last:
                k=last[a]
                edges[w[k]].append((c,k-i));edges[c].append((w[k],i-k))
            last[a]=i
    seen=set()
    for c,_,_ in visits:
        if c in seen:continue
        d={c:0};q=[c]
        for x in q:
            for v,dt in edges[x]:
                h=(d[x]+dt)%83
                if v not in d:q.append(v);d[v]=h
                if d[v]!=h:return 'loop'
        if len(set(d.values()))!=len(d):return 'inputs'
        used={}
        for x,(j,a,y),i in visits:
            if x not in d:continue
            u=j,a,(d[x]+i)%83
            if used.setdefault(u,y)!=y:return 'deck'
        seen.update(q)
    return 'open'
def main():
    src={(k,t):dict(fs) for k,t,fs in sources(98)}
    path=base/'body_single_break_source.json'
    g=defaultdict(list)
    for x in json.loads(path.read_text())['records']:
        k=x['panel']
        if k not in ('E2','E3'):continue
        y=data[k][1:]
        for idx,i,cut in x['possible']:
            s=src[x['language'],x['spaces']][idx]
            if x['reverse']:s=s[::-1]
            w=s[i:i+len(y)]
            if components(w,y,cut):
                g[k].append((w,y,cut,(x['language'],x['spaces'],x['reverse'],idx,i)))
    rng=random.Random(2123)
    for _ in range(50):
        heads=rng.sample(range(83),rng.randrange(20,84));plant=[]
        for k in g:
            n=len(data[k])-1
            w=rng.choices(range(len(heads)),k=n)
            cut=rng.randrange(1,n+1)
            decks=[rng.sample(range(83),83) for j in range(2)]
            y=[decks[i>=cut][(heads[c]+i)%83] for i,c in enumerate(w)]
            plant.append((w,y,cut))
        assert join(plant)=='open'
    count=Counter();prefix=0
    for a,b in product(g['E3'],g['E2']):
        prefix+=a[0][:2]==b[0][:2]
        if len(set(a[0]+b[0]))>83:count['size']+=1
        else:count[join([a[:3],b[:3]])]+=1
    print({k:len(v) for k,v in g.items()},count,prefix)
    assert prefix==0
    paths=files+[P,path,base/'body_single_break_source.py',base/'body_single_break_audit.py']
    P.with_suffix('.json').write_text(json.dumps(dict(records=count,prefix=prefix,seed=2123,controls=50,candidates={k:[[a[3],a[2]] for a in v] for k,v in g.items()},coordinates='raw zero-based header inclusive, body [1:end). Cut is number of body reads before fresh deck. Source offset in oriented normalized field.',hashes={str(p.relative_to(base.parent)):sha256(p.read_bytes()).hexdigest() for p in paths}),indent=1))
if __name__=='__main__':main()
