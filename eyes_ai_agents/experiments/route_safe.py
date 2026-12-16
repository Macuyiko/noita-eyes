from route_span import C,D,Path,json,random,hashlib,ProcessPoolExecutor,Cadical195
import sys
P=Path(__file__)
sys.path.insert(0,str(P.parent/'faro_mirrors'))
import wheel_token_cnf as wt
def run(job):
    start,d,plant=job
    rows=[row[start:] for row in D.values()]
    if plant:
        rng=random.Random(2209+start*100+d)
        H={0}
        for h in rng.sample(range(2,82),80):
            if h!=d and h-1 not in H and h+1 not in H:H.add(h)
        root=rng.sample(range(83),83);bits=[]
        for row in rows:
            state=root[:]
            for t in range(len(row)):
                h=rng.choice(sorted(H));row[t]=state[h]
                b=rng.choice([z for z in range(2) if ((d-h if z and h in (0,d) else h)-1)%83 not in H])
                bits.append(b)
                if b:state[0],state[d]=state[d],state[0]
                state=state[1:]+state[:1]
    src,card=wt.build(rows,d)
    f=[];events=[]
    for cl in src:
        if len(cl)==3 and cl[0]<-166 and 84<=abs(cl[1])<=166:
            if cl[1]<0:
                h=-cl[1]-84
                if h==0:events.append(cl[2])
                if h in (0,d):
                    for z in (0,1):
                        f.append([cl[0],-cl[2] if z else cl[2],-1-((d-h if z else h)-1)%83])
        else:f.append(cl)
    assert len(events)==sum(map(len,rows))
    # A card with two consecutive sightings across panels cannot be wholly inside one path.
    for c in range(83):
        T={t for row in rows for t,x in enumerate(row) if x==c}
        for h in range(83):
            if any(t+1 in T and t<(h-d if h>=d else h) for t in T):f.append([-card(h,c)])
    with Cadical195(bootstrap_with=f) as s:
        if plant:
            for i,c in enumerate(root):s.add_clause([card(i,c)]);s.add_clause([i+1 if i in H else -1-i])
            for i,b in zip(events,bits):s.add_clause([i if b else -i])
        s.conf_budget(120000);a=s.solve_limited()
        if plant:assert a
        entry=dict(job=job,status=str(a),stats=s.accum_stats())
        if a:
            m=set(s.get_model())
            key=[next(c for c in range(83) if card(i,c) in m) for i in range(83)]
            assert sorted(key)==list(range(83))
            R={h for h in range(83) if h+1 in m}
            flags=[int(i in m) for i in events];bs=iter(flags);seen=set()
            for row in rows:
                deck=key[:]
                for x in row:
                    h=deck.index(x);assert h in R;seen.add(h)
                    if next(bs):deck[0],deck[d]=deck[d],deck[0]
                    deck=deck[1:]+deck[:1]
                    assert deck.index(x) not in R
            entry.update(key=[key,sorted(R),flags],used=len(seen))
            entry['digest']=hashlib.sha256(json.dumps(entry['key']).encode()).hexdigest()
    print(job,a,entry['stats']['conflicts'],flush=True)
    return entry
if __name__=='__main__':
    with ProcessPoolExecutor(8) as pool:
        out=list(pool.map(run,[(i,d,p) for p in (True,False) for d in [1,2,7,41] for i in [0,1]]))
    files=[C,P,P.with_name('route_span.py'),Path(wt.__file__),Path(wt.__file__).with_name('irregular_tree_circuit.py')]
    P.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files},coordinates='all nine raw start 0/1 to end',results=out))+'\n')
