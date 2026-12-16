from multi import *
from pysat.card import CardEnc
from collections import defaultdict

def main(kind,cap,isplant=False,replay_known=False):
    corpus=load_corpus()
    rows=[corpus[n][1:] for n in ('W4','E5')]
    i,s,width,*G=next(list(map(int,l.split())) for l in (ROOT/'experiments/r3_local_schedule/eyes.jobs').read_text().splitlines() if tuple(map(int,l.split()[:2]))==(kind,37))
    k=37
    true=None
    if isplant:
        rng=random.Random(106801)
        prefix=[rng.randrange(k) for _ in range(20)]
        base=[rng.randrange(k) for _ in range(66)]
        words=[prefix+[rng.randrange(k) for _ in range(13)]+base[:33]+[0]+base[33:],
               prefix+[rng.randrange(k) for _ in range(12)]+base]
        for row,w in zip(rows,words):
            w.extend(rng.randrange(k) for _ in range(len(row)-len(w)))
        key=rng.sample(range(N),N)
        ct=[]
        for w in words:
            deck=key[:];out=[]
            for h in w:
                out.append(deck[h]);deck=[deck[p] for p in G] if h==0 else deck[s:]+deck[:s]
            ct.append(out)
        rows=ct;true=(key,words)
    model=Encoder(rows,k,s,G,true)
    paths=[]
    for r in rows:
        p=[0]
        for c in r:p.append(model.kids[p[-1]][c])
        paths.append(p)
    anchors=[(34+t,33+t) for t in range(33)]+[(68+t,66+t) for t in range(33)]
    required=defaultdict(set)
    links=[]
    for x,y in anchors:
        a=rows[0][x-1];b=rows[1][y-1]
        u=paths[0][x-1];v=paths[1][y-1]
        required[a].add(u);required[b].add(v)
        links.append((a,u,b,v))
        alpha,beta=paths[0][x],paths[1][y]
        model.add(-alpha,beta);model.add(alpha,-beta)
    model.snapshot=required
    for label in sorted(required):model.track(label)
    for s0 in model.states.values():
        for slots in s0.values():
            if len(slots)>1:
                cnf=CardEnc.atmost(list(slots.values()),bound=1,top_id=model.vars)
                model.vars=cnf.nv
                model.clauses.extend(map(tuple,cnf.clauses))
    for a,u,b,v in links:
        l=model.states[a][u];r=model.states[b][v]
        for p,lit in l.items():
            model.add(-lit,r[p]) if p in r else model.add(-lit)
        for p,lit in r.items():
            model.add(-lit,l[p]) if p in l else model.add(-lit)
    result=[]
    if true:
        known=set(model.model)
        limit=max(map(abs,known))
        assert all(any(l in known for l in c) for c in model.clauses if max(map(abs,c),default=0)<=limit)
    with Solver(name='cadical195',bootstrap_with=model.clauses) as solver:
        model.clauses.clear()
        solver.conf_budget(cap//4)
        quick=solver.solve(assumptions=model.model) if replay_known else solver.solve_limited()
        result.append(dict(tracks=len(required),status=quick,vars=model.vars,counters=solver.accum_stats()))
        if quick is not False:
            for c in range(N):
                if c not in required:model.track(c)
            solver.append_formula(model.clauses)
            solver.conf_budget(cap)
            full=solver.solve(assumptions=model.model) if replay_known else solver.solve_limited()
            result.append(dict(tracks=83,status=full,vars=model.vars,counters=solver.accum_stats()))
            if full is True:
                key=model.decode(solver.get_model())
                words=verify(key,rows,k,s,G)
                assert words is not None and all(words[0][x-1]==words[1][y-1] for x,y in anchors)
                result[-1]['key']=key
                result[-1]['inserted_head']=words[0][66]
    (HERE/f'common{"_oracle" if replay_known else "_plant" if isplant else ""}{kind}.json').write_text(json.dumps(dict(family=kind,width=k,stride=s,step_cap=cap,results=result,planted=isplant,control_cipher=rows if isplant else None,control_words=true[1] if isplant else None),indent=2))
    print(kind,result,flush=True)
if __name__=='__main__':main(int(sys.argv[1]),int(sys.argv[2]),len(sys.argv)>3,len(sys.argv)>4)



