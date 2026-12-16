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
    data=D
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
    if not plant and base==1 and limit>=29:
        add([H[2],H[3]])
        for k,r in [('W1',3),('E2',2)]:
            v=pp[k];e=events[v[25][0]]
            add([-H[r],e]);add([-e,H[r]])
            add([-e,v[25+r][r]])
            for i,z in enumerate(v[24]):add([e,-z,v[25+r][(i+r)%83]])
    return sol,H,pp,events,root
def pins():
    for x in (64,2):
        yield [('E2',25,0),('W2',6,x)]+([('W2',3,62),('W2',4,0)] if x==2 else [])
    for path in ([25],[21,25],[7,25],[7,21,25]):
        for j in (3,5):
            if path[0]==7 and j==5:continue
            a=[('W1',i,(i-next(x for x in path if x>=i))%83)for i in [7,21,25]]
            a.extend(('W1',u-1,83+u-v)for u,v in zip(path,path[1:]))
            a.extend([('E3',j-1,83+j-path[0]),('E3',j,0),('E3',8,8-j)])
            yield a
def run(a):
    s,H,P,E,R=encode()
    for k,t,h in a:s.add_clause([P[k][t][h]])
    for i in range(83):s.add_clause([H[i],H[i-1],H[i-2]])
    s.conf_budget(50000)
    q=s.solve_limited()
    res=[a,str(q),s.accum_stats()]
    s.delete()
    return res
def test():
    import lag_dense_verify as v
    def build(control):
        s,H,*_=encode(control=control)
        return s,H
    v.encode=build
    for i in range(6):
        rng=random.Random(22410+i)
        g=[2]*28+[3]*9
        rng.shuffle(g)
        h=list(itertools.accumulate(g[:-1],initial=0))
        v.controls(h,22410+i)
    print('6 controls',flush=True)

file=Path(__file__)
def runlast(i):
    s,H,P,E,R=encode()
    for j in range(83):s.add_clause([H[j],H[j-1],H[j-2]])
    if i>=0:
        for k,t,h in list(pins())[0]:s.add_clause([P[k][t][h]])
        k,t,h=[('W1',7,2),('W1',7,4),('E3',8,2),('E3',8,4),('E3',8,5)][i]
        s.add_clause([P[k][t][h]])
        s.add_clause([E[P[k][t-h][0]]])
    s.conf_budget(500000 if i>=0 else 1200000)
    q=s.solve_limited()
    item=[i,str(q),s.accum_stats()]
    print(item,flush=True)
    s.delete()
    return item
if __name__=='__main__':
    test()
    with ProcessPoolExecutor(max_workers=6) as ex:
        out=list(ex.map(runlast,range(4)))
    file.with_suffix('.json').write_text(json.dumps(out))
