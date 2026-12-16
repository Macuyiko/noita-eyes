"""Short class-word identities and constructive four-panel affine replays."""
import hashlib
import itertools
import json
import random
from pathlib import Path
from e3_affine_classes import representatives

HERE=Path(__file__).parent
BLOCKS={'E1':(25,33),'W1':(25,33),'E4':(21,),'E5':(21,)}


def traces(key,bits):
    a,b=1,0
    states=[]
    for g in bits:
        states.append((a,b))
        m,k=key[2*g:2*g+2]
        a,b=m*a%83,(m*b+k)%83
    return states,(a,b)


def cycles(key):
    good=[]
    for u,v,e in itertools.product(range(2),repeat=3):
        x,y=(0,u,v,e),(1,u,v,1-e)
        if traces(key,x)[1]==traces(key,y)[1]:
            good.append((x,y))
    return good


def fit(key,rows,options,rng,cap=3000,guard=False,starts=None,vary=False):
    starts=starts or dict.fromkeys(rows,1)
    obs={}
    by_label={}
    choices={}
    for left,right in [('E1','W1'),('E4','E5')]:
        n=len(rows[left])
        a=[0]*n
        if vary:
            a=[int(rng.random()<0.15) for _ in range(n)]
            a[:2]=[0,0]
            a[2]=int(left=='E4')
        b=a.copy()
        for raw in BLOCKS[left]:
            u,v=rng.choice(options)
            if rng.randrange(2):u,v=v,u
            ix=raw-starts[left]
            a[ix:ix+4]=u
            b[ix:ix+4]=v
        for p,bits in [(left,a),(right,b)]:
            choices[p]=bits
            for i,(c,(m,k),g) in enumerate(zip(rows[p],traces(key,bits)[0],bits)):
                obs[p,i+starts[p]]=c,m,k
                by_label.setdefault(c,set()).add((m,k,g))
    edges={c:[] for c in by_label}
    for l,r in [('E1','W1'),('E4','E5')]:
        for raw in BLOCKS[l]:
            for pos in (raw+1,raw+2):
                c,m,k=obs[l,pos]
                d,n,h=obs[r,pos]
                for x,y,a,b in [(c,d,m*pow(n,-1,83),(k-h)*pow(n,-1,83)),
                                (d,c,n*pow(m,-1,83),(h-k)*pow(m,-1,83))]:
                    edges[x].append((y,a%83,b%83))
    unseen=set(edges)
    parts=[]
    while unseen:
        start=min(unseen)
        domain=[]
        component={start}
        stack=[start]
        while stack:
            for d,_,_ in edges[stack.pop()]:
                if d not in component:component.add(d);stack.append(d)
        unseen-=component
        for z in range(83):
            vals={start:z}
            stack=[start]
            ok=True
            while stack and ok:
                c=stack.pop()
                for d,m,k in edges[c]:
                    v=(m*vals[c]+k)%83
                    if d in vals:
                        if vals[d]!=v:ok=False;break
                    else:vals[d]=v;stack.append(d)
            if not ok or len(set(vals.values()))<len(vals):continue
            heads=[0,0]
            for c,v in vals.items():
                for m,k,g in by_label[c]:heads[g]|=1<<((m*v+k)%83)
            if heads[0]&heads[1]:continue
            domain.append((sum(1<<v for v in vals.values()),*heads,vals))
        if not domain:return
        rng.shuffle(domain)
        parts.append((len(domain),-sum(len(by_label[c]) for c in component),domain))
    parts.sort(key=lambda t:t[:2])
    budget=cap
    def search(i,used,h0,h1):
        nonlocal budget
        if i==len(parts):return {}
        budget-=1
        if budget<0:return
        for slots,a,b,v in parts[i][2]:
            if slots&used or a&h1 or b&h0:continue
            rest=search(i+1,used|slots,h0|a,h1|b)
            if rest is not None:return rest|v
            if budget<0:return
    if guard:
        z=guarded_pack(parts,key,cap)
    else:
        z=search(0,0,0,0)
    if z is None:return
    deck=[None]*83
    for c,v in z.items():deck[v]=c
    fill=iter(sorted(set(range(83))-set(z)))
    deck=[next(fill) if c is None else c for c in deck]
    classes={}
    words={}
    for panel,ct in rows.items():
        state=deck.copy()
        pt=[]
        for i,c in enumerate(ct):
            h=state.index(c)
            g=choices[panel][i]
            assert classes.setdefault(h,g)==g
            pt.append(h)
            m,k=key[2*g:2*g+2]
            nxt=state.copy()
            for s,v in enumerate(state):nxt[(m*s+k)%83]=v
            state=nxt
        words[panel]=pt
    for l,r in [('E1','W1'),('E4','E5')]:
        expected={t for start in BLOCKS[l] for t in (start,start+3)}
        if l=='E4':expected.add(28)
        assert {i for i,(x,y) in enumerate(zip(words[l],words[r]),starts[l]) if x!=y}==expected
    if guard:
        assert all((key[2*g]*h+key[2*g+1])%83 not in classes for h,g in classes.items())
    return dict(rows=key,deck=deck,classes=classes,inputs=words)


def guarded_pack(parts,key,cap):
    from pysat.solvers import Solver
    from pysat.card import CardEnc
    from pysat.formula import IDPool
    pool=IDPool()
    heads=[[pool.id() for _ in range(83)] for _ in range(2)]
    clauses=[]
    slots=[[] for _ in range(83)]
    assignments={}
    for i in range(83):
        clauses.append([-heads[0][i],-heads[1][i]])
        for g in (0,1):
            s=(key[2*g]*i+key[2*g+1])%83
            for h in heads:clauses.append([-heads[g][i],-h[s]])
    for _,_,domain in parts:
        opts=[]
        for mask,a,b,vals in domain:
            var=pool.id()
            assignments[var]=vals
            opts.append(var)
            for s in vals.values():slots[s].append(var)
            for g,h in enumerate((a,b)):
                while h:
                    bit=h&-h
                    clauses.append([-var,heads[g][bit.bit_length()-1]])
                    h-=bit
        clauses.append(opts)
        if len(opts)>1:clauses.extend(CardEnc.atmost(opts,1,vpool=pool).clauses)
    for opts in slots:
        if len(opts)>1:clauses.extend(CardEnc.atmost(opts,1,vpool=pool).clauses)
    with Solver(name='cadical195',bootstrap_with=clauses) as solver:
        solver.conf_budget(cap)
        verdict=solver.solve_limited()
        if verdict:
            return {k:v for lit in solver.get_model() if lit in assignments for k,v in assignments[lit].items()}


def main():
    corpus=HERE.parent/'data/corpus.json'
    full=json.loads(corpus.read_bytes())['full']
    rows={p:full[p][1:(50 if p in ('E1','W1') else 32)] for p in BLOCKS}
    keys=[key for key in representatives() if (key[0]*key[3]+key[1]-key[2]*key[1]-key[3])%83]
    good=[(key,cycles(key)) for key in keys if cycles(key)]
    rng=random.Random(1721)
    rng.shuffle(good)
    # Ciphertext relabelling preserves the observation/equality structure.
    # Also recover a known planted common-deck two-edit example independently.
    rng2=random.Random(721)
    plant_key,opts=good[0]
    plant={}
    for l,r in [('E1','W1'),('E4','E5')]:
        bits=[[0]*len(rows[l]) for _ in range(2)]
        for start in BLOCKS[l]:
            for s,w in zip(bits,opts[0]):s[start-1:start+3]=w
        for j,(p,ss) in enumerate(zip((l,r),bits)):
            heads=[(20 if g else 0)+((7*i)%17) for i,g in enumerate(ss)]
            if j and p=='E5':heads[27]=(heads[27]+1)%17
            plant[p]=[(h-k)*pow(a,-1,83)%83 for h,(a,k) in zip(heads,traces(plant_key,ss)[0])]
    witness=None
    for _ in range(240):
        witness=fit(plant_key,plant,opts,rng2)
        if witness:break
    assert witness
    guarded_plant={}
    pools=[[],[]]
    reserved=set()
    for g in (0,1):
        for h in rng2.sample(range(83),83):
            s=(plant_key[2*g]*h+plant_key[2*g+1])%83
            used=set(pools[0]+pools[1])
            if h!=s and h not in reserved|used and s not in used:
                pools[g].append(h)
                reserved.add(s)
            if len(pools[g])==5:break
        assert len(pools[g])==5
    for l,r in [('E1','W1'),('E4','E5')]:
        for j,p in enumerate((l,r)):
            bits=[0]*len(rows[p])
            for start in BLOCKS[l]:bits[start-1:start+3]=opts[0][j]
            head=[pools[g][(i+int(j and p=='E5' and i==27))%5] for i,g in enumerate(bits)]
            guarded_plant[p]=[(h-k)*pow(a,-1,83)%83 for h,(a,k) in zip(head,traces(plant_key,bits)[0])]
    for _ in range(120):
        guard_control=fit(plant_key,guarded_plant,opts,rng2,guard=True)
        if guard_control:break
    assert guard_control
    for attempt in range(500):
        key,opts=good[attempt%len(good)]
        found=fit(key,rows,opts,rng)
        if found:break
    guard_runs={}
    for label,starts in [('opening',dict.fromkeys(rows,1)),
                         ('openingFork',dict.fromkeys(rows,1)),
                         ('local',{'E1':23,'W1':23,'E4':19,'E5':19})]:
        window={p:seq[starts[p]-1:] for p,seq in rows.items()}
        for j in range(256 if label=='openingFork' else 32):
            key,opts=good[j%len(good)]
            guarded=fit(key,window,opts,rng,cap=1500,guard=True,starts=starts,vary=label=='openingFork')
            if guarded:break
        guard_runs[label]=dict(attempts=j+1,witness=guarded,starts=starts)
        if guarded:
            lengths={}
            for p in rows:
                state=guarded['deck'].copy()
                for raw in range(starts[p],len(full[p])):
                    h=state.index(full[p][raw])
                    if h not in guarded['classes']:break
                    g=guarded['classes'][h]
                    m,k=key[2*g:2*g+2]
                    nxt=state.copy()
                    for s,v in enumerate(state):nxt[(m*s+k)%83]=v
                    state=nxt
                else:raw=len(full[p])
                lengths[p]=raw
            guard_runs[label]['firstUndecodableRaw']=lengths
    out=dict(checked=len(keys),closed=len(good),candidates=[k for k,_ in good],attempts=attempt+1,
             witness=found,plant=witness,guarded=guard_runs,guardPlant=guard_control,
             raw='E1,W1 [1,50); E4,E5 [1,32); assumed identical PT through literal flanks',
             hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (corpus,Path(__file__),HERE/'e3_affine_classes.py')})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    print(len(keys),len(good),attempt+1,found and (found['rows'],len(found['classes'])))
    print({k:(v['attempts'],v['witness'] and len(v['witness']['classes'])) for k,v in guard_runs.items()})


if __name__=='__main__':main()
