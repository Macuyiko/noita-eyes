from branch_phase import *
from concurrent.futures import ProcessPoolExecutor
from pysat.solvers import Solver
from pysat.card import CardEnc
from pysat.formula import IDPool
import random
f=Path(__file__)
def simulate(S,trig,seed,base):
    rng=random.Random(seed)
    deck=rng.sample(range(83),83)
    H=[0]
    for v in rng.sample(range(2,82),80):
        if v-1 not in H and v+1 not in H:H.append(v)
    tree={};assign={};rows={}
    for k,r in D.items():
        d=deck[:];out=r[:base];p=None;path=()
        for c in r[base:]:
            if path not in tree:tree[path]=rng.sample(H,len(H)),{}
            heads,child=tree[path]
            if c not in child:
                if next(iter(trig)) in heads and rng.random()<0.45:child[c]=next(iter(trig));heads.remove(child[c])
                else:child[c]=heads.pop()
            h=child[c];out.append(d[h]);path+=(c,)
            if p is not None and h in trig and sum(path)%3!=0:d[h],d[p]=d[p],d[h]
            d=d[-S:]+d[:-S];p=h
            assign[k,len(out)-1]=h
        rows[k]=out
    return rows,deck,assign
def encode(base=1,plant=0,cap=100000,limit=40,backend='cadical195',fixed=(),control=None):
    S,T=1,0
    trig={T}
    sol=Solver(name=backend);add=sol.add_clause;pool=IDPool()
    def exact(n):
        q=[pool.id()for _ in range(n)]
        add(q)
        for clause in CardEnc.atmost(q,1,vpool=pool,encoding=1).clauses:add(clause)
        return q
    root=[exact(83)for _ in range(83)]
    for h in range(83):add([r[h]for r in root])
    data={k:[None]+r for k,r in D.items()}
    if plant:
        data,deck,assign=simulate(S,trig,2239+plant,base)
        for i,c in enumerate(deck):add([root[c][i]])
    if control:
        data,deck,assign=control
        for i,c in enumerate(deck):add([root[c][i]])
    H=[pool.id()for _ in range(83)]
    add([H[0]])
    for i in range(83):add([-H[i],-H[i-1]])
    for a in fixed:add([H[a]if a>=0 else -H[-a]])
    tree={};events={};pp={};victims={};groups=defaultdict(list)
    for k,r in data.items():
        seen={};seq={};pp[k]=seq
        for t in range(base,min(len(r),limit)):
            path=tuple(r[base:t+1])
            if path not in tree:tree[path]=exact(83)
            for i,z in enumerate(tree[path]):add([-z,H[i]])
            seq[t]=tree[path]
            if seq[t][T] not in events:
                ev=pool.id();events[seq[t][T]]=ev
                add([-ev,seq[t][T]])
                if t==base:add([-ev])
            if plant or control:add([seq[t][assign[k,t]]])
            c=r[t];i=seen.get(c,base-1);seen[c]=t
            def pathcheck(time,heads,cond):
                start=i+1 if i>=base else base+1
                redirect=defaultdict(list)
                for j in range(start,time):
                    h=(T+(time-j)*S)%83
                    if h in (1,82):continue
                    tag=seq[j][T],c
                    if tag not in victims:
                        v=pool.id();victims[tag]=v
                        add([-v,events[seq[j][T]]]);add([-v,-seq[j-1][T]])
                        groups[seq[j][T]].append(v)
                        pathcheck(j,seq[j-1],[-v])
                    redirect[h].append(victims[tag])
                for h,z in enumerate(heads):
                    q=(h-(time-i)*S)%83
                    clause=cond+[-z]+redirect[h]
                    if i<base:add(clause+[root[c][(q+S)%83]])
                    elif i==base:add(clause+([seq[i][q]]if q<83 else []))
                    else:
                        add(clause+[events[seq[i][T]]]+([seq[i][q]]if q<83 else []))
                        add(clause+[-events[seq[i][T]]]+([seq[i-1][q]]if q<83 else []))
            if t<limit:pathcheck(t,seq[t],[])
    for k,r in data.items():
        seq=pp[k];last={}
        for t in seq:
            c=r[t];i=last.get(c,0);last[c]=t
            if t==1:continue
            move=[victims[seq[j][0],c] for j in range(max(2,i+1),t-1) if (seq[j][0],c) in victims]
            # Every real intermediate displacement has a successor.
            js=[j for j in range(max(2,i+1),t-1) if (seq[j][0],c) in victims]
            for u,j in enumerate(js):
                v=move[u]
                add([-v,seq[t][t-j]]+move[u+1:])
                for w in range(u+1,len(js)):
                    l=js[w]
                    add([-v,-move[w],seq[l-1][l-j]]+move[u+1:w])
                # If this is the first displacement, its source is the old phase.
                if not i:
                    for x,y in enumerate(root[c]):
                        add([-v,-y,seq[j-1][(x+j-1)%83]]+move[:u])
                else:
                    e=events[seq[i][0]]
                    for x,y in enumerate(seq[i]):
                        add([-v,-y,e,seq[j-1][(x+j-i)%83]]+move[:u])
                        if i>1:add([-v,-seq[i-1][x],-e,seq[j-1][(x+j-i)%83]]+move[:u])
            if not i:
                for x,y in enumerate(root[c]):
                    add([-y,seq[t][(x+t-1)%83]]+move)
                add([-seq[t][0],root[c][(1-t)%83]])
            else:
                e=events[seq[i][0]]
                for x,y in enumerate(seq[i]):
                    add([-y,e,seq[t][(x+t-i)%83]]+move)
                    if i>1:add([-seq[i-1][x],-e,seq[t][(x+t-i)%83]]+move)
            # Last write into phase t-h after that phase crossed 0
            # replaces it by the emitting card. It cannot be c since i.
            for j in range(max(2,i+1),t):
                e=events[seq[j][0]]
                for p in range(2,83-(t-j)):
                    add([-e,-seq[j-1][p],-seq[t][p+t-j]])
        # First use of a trigger card in a panel fixes the root phase.
    for q in groups.values():
        for clause in CardEnc.atmost(q,1,vpool=pool,encoding=1).clauses:add(clause)
    for k,l in itertools.permutations(data,2):
        stop=min(len(pp[k]),len(pp[l]))+base
        r,u=data[k],data[l]
        split=next((i for i in range(base,stop)if r[i]!=u[i]),stop)
        for t in range(split,stop-1):
            c=r[t]
            if u[t+1]!=c:continue
            clause=[]
            for name in (k,l):
                for i in range(split,t-1):
                    v=pp[name][i][0]
                    if data[name][i]==c:clause.append(events[v])
                    elif (v,c)in victims:clause.append(victims[v,c])
            add(clause)
    if False:
        add([H[2],H[3]])
        for k,r in [('W1',3),('E2',2)]:
            v=pp[k];e=events[v[25][0]]
            add([-H[r],e]);add([-e,H[r]])
            add([-e,v[25+r][r]])
            for i,z in enumerate(v[24]):add([e,-z,v[25+r][(i+r)%83]])
    return sol,H,{k:{t-1:v for t,v in seq.items()} for k,seq in pp.items()},events,victims
def build(control=None,mandatory=True,limit=40):
    s,H,P,E,V=encode(limit=limit+1,control=control)
    for i in range(83):s.add_clause([H[i],H[i-1],H[i-2]])
    for seq in P.values():
        if mandatory:
            for t in range(1,limit):s.add_clause([-seq[t][0],E[seq[t][0]]])
        s.add_clause([seq[1][0]])
    return s,H,P,E,V
def check(seed):
    rng=random.Random(seed)
    H=[0]
    for v in rng.sample(range(2,82),80):
        if v-1 not in H and v+1 not in H:H.append(v)
    deck=rng.sample(range(83),83)
    a={};rows={}
    for k,i in zip(D,rng.sample(H,9)):
        d=deck[:];out=[None]
        for t in range(40):
            h=i if t==0 else 0 if t==1 or rng.random()<.25 else rng.choice(H)
            a[k,t+1]=h;out.append(d[h])
            if t and h==0:d[p],d[h]=d[h],d[p]
            d=d[-1:]+d[:-1];p=h
        rows[k]=out
    s,*_=build((rows,deck,a))
    s.conf_budget(10000);assert s.solve_limited()is True;s.delete()
    return hashlib.sha256(bytes(deck)).hexdigest()
def cases():
    return [(k,t,h)for k,t in [('W1',7),('E3',8)]for h in range(2,t) if t-h!=2]
def run(case):
    s,H,P,E,V=build()
    k,t,h=case
    s.add_clause([P[k][t][h]])
    s.add_clause([V[P[k][t-h][0],29]])
    s.conf_budget(100000)
    q=s.solve_limited()
    item=[case,str(q),s.accum_stats()]
    print(item,flush=True)
    s.delete()
    return item
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=6)as ex:
        checks=list(ex.map(check,range(22420,22426)))
        print('controls OK',flush=True)
        out=list(ex.map(run,cases()))
    f.with_suffix('.json').write_text(json.dumps([checks,out]))
