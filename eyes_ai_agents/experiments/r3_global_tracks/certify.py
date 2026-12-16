from track import *
def run():
    raw=load_corpus()
    rows=[r[1:29] for r in raw.values()]
    configs={(i,s):G for line in (ROOT/'experiments/r3_local_schedule/eyes.jobs').read_text().splitlines() for i,s,k,*G in [map(int,line.split())]}
    cases=[(1,23,15),(2,42,5),(3,13,7),(4,22,6)]
    for i,s,k in cases:
        G=configs[i,s]
        E=Encoder(rows,k,s,G)
        used=[c for c,n in Counter(sum(rows,[])).most_common(8)]
        for label in used:E.track(label)
        tag=f'cert{i}'
        with (HERE/(tag+'.cnf')).open('w') as f:
            f.write(f'p cnf {E.vars} {len(E.clauses)}\n')
            f.writelines(' '.join(map(str,c))+' 0\n' for c in E.clauses)
        # An exact injected witness must satisfy the entire CNF on short
        # controls with the corresponding parameters.
        rng=random.Random(106400+i)
        key=rng.sample(range(N),N)
        words=[[rng.randrange(k) for _ in r] for r in rows]
        ct=[]
        for w in words:
            deck=key[:];r=[]
            for h in w:
                r.append(deck[h]);deck=[deck[p] for p in G] if h==0 else deck[s:]+deck[:s]
            ct.append(r)
        P=Encoder(ct,k,s,G,(key,words))
        active=[c for c,n in Counter(sum(ct,[])).most_common(8)]
        for c in active:P.track(c)
        known=set(P.model)
        assert all(any(l in known for l in c) for c in P.clauses)
        with Solver(name='cadical195',bootstrap_with=P.clauses) as solver:
            assert solver.solve(assumptions=sorted(known))
        (HERE/f'control{i}.json').write_text(json.dumps(dict(key=key,words=words,cipher=ct,labels=active)))
        (HERE/f'{tag}.json').write_text(json.dumps(dict(family=i,stride=s,width=k,labels=used,variables=E.vars,clauses=len(E.clauses))))
if __name__=='__main__':run()
