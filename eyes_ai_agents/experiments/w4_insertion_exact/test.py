from encoder import *
from pysat.card import CardEnc
from pathlib import Path

def pairs(W,E):
    a=dict(zip(E[:33],W[:33]))
    b=dict(zip(E[33:],W[34:]))
    assert len(set(a.values()))==len(a)
    assert len(set(b.values()))==len(b)
    return a,b

def plain_replay(key,c,k,s,G):
    word=[];decks=[];p=key[:]
    for label in c:
        h=p.index(label)
        if h>=k:return None
        decks.append(p);word.append(h)
        p=[p[i] for i in G] if h==0 else p[s:]+p[:s]
    return word,decks

def recover(E,solver,C,k,s,G,a,b,other):
    chart=E.decode(solver.get_model())
    assert chart and sorted(chart)==list(range(N))
    word,decks=plain_replay(chart,C,k,s,G)
    at=decks[33];after=decks[34]
    twin=[-1]*N
    merged={}
    for x,w in a.items():merged[x]=at.index(w)
    for x,w in b.items():
        origin=after.index(w)
        assert merged.setdefault(x,origin)==origin
    assert len(set(merged.values()))==len(merged)
    for x,p in merged.items():twin[p]=x
    # Move the E5 chart back from insertion time to its initial flank.
    origin=list(range(N))
    for h in word[:33]:origin=[origin[p] for p in (G if h==0 else [(p+s)%N for p in range(N)])]
    left=[-1]*N
    for pos,x in enumerate(twin):left[origin[pos]]=x
    unseen=iter(sorted(set(range(N))-set(left)))
    left=[x if x>=0 else next(unseen) for x in left]
    got,_=plain_replay(left,other,k,s,G)
    assert got==word[:33]+word[34:]
    return dict(w4=chart,e5=left,heads=word)

def main(kind,mode,tag='eyes'):
    c=load_corpus();W=c['W4'][34:101];Other=c['E5'][33:99]
    ids=ROOT/'experiments/r3_local_schedule/eyes.jobs'
    i,s,w,*G=next(list(map(int,l.split())) for l in ids.read_text().splitlines() if tuple(map(int,l.split()[:2]))==(kind,37))
    k=37;assert w>=k
    true=None
    if tag=='plant':
        rng=random.Random(106800+10*i+mode)
        word=[rng.randrange(k) for _ in W];word[33]=0 if mode else 12
        key=rng.sample(range(N),N);twin=rng.sample(range(N),N)
        def encode(p,words):
            out=[]
            for h in words:
                out.append(p[h]);p=[p[x] for x in G] if h==0 else p[s:]+p[:s]
            return out
        W=encode(key,word);Other=encode(twin,word[:33]+word[34:])
        true=(key,[word])
    a,b=pairs(W,Other)
    jump=G if mode else [(x+s)%N for x in range(N)]
    inverse=[jump.index(x) for x in range(N)]
    E=Encoder([W],k,s,G,true)
    E.snapshot=33
    required=sorted(set(a.values())|set(b.values())|{W[33]})
    for label in required:E.track(label)
    def before(label,p):return E.states[label].get(p)
    for label,slots in E.states.items():
        if len(slots)>1:
            cnf=CardEnc.atmost(list(slots.values()),bound=1,top_id=E.vars)
            E.vars=cnf.nv
            E.clauses.extend(map(tuple,cnf.clauses))
    E.add(34 if mode else -34)
    for e in sorted(a.keys()&b.keys()):
        x,y=a[e],b[e]
        for p,var in E.states[x].items():
            other=before(y,jump[p])
            E.add(-var,other) if other else E.add(-var)
    for x in a:
        for y in b:
            if x==y:continue
            for p,var in E.states[a[x]].items():
                other=before(b[y],jump[p])
                if other:E.add(-var,-other)
    # Conditional forward constraints already determine unique physical
    # positions. Explicit reverse links speed branch propagation.
    if true:
        signed=set(E.model);limit=max(map(abs,signed));assert all(any(l in signed for l in c) for c in E.clauses if max(map(abs,c),default=0)<=limit)
    with Solver(name='cadical195',bootstrap_with=E.clauses) as solve:
        E.clauses.clear()
        solve.conf_budget(8000)
        first=solve.solve_limited()
        recorded=[]
        if first is not False:
            for label in sorted(set(range(N))-set(required)):E.track(label)
            solve.append_formula(E.clauses)
            solve.conf_budget(18000)
            result=solve.solve_limited()
            if result is True:recorded=recover(E,solve,W,k,s,G,a,b,Other)
        else:result=False
        counted=solve.accum_stats()
    details=dict(family=i,s=s,k=k,trigger=bool(mode),tag=tag,tracked=len(required),relaxed=first,exact=result,
          witness=recorded,counters=counted,vars=E.vars,w4=W,e5=Other,
          source_keys_sha256=([hashlib.sha256(bytes(x)).hexdigest() for x in [key,twin]]) if true else None)
    (HERE/f'{tag}{i}_{mode}.json').write_text(json.dumps(details,indent=2))
    print(i,mode,tag,first,result,counted,flush=True)

if __name__=='__main__':main(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3] if len(sys.argv)>3 else 'eyes')


