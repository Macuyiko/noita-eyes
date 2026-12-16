from data import HERE,ROOT,spec,clock,load_corpus
from collections import defaultdict
from itertools import product
from functools import lru_cache
import json,hashlib,sys
sys.path.insert(0,str(HERE.parent/'stationary_spare_width'))
from ties import components
def canonical(E):
    rename={}
    return tuple((rename.setdefault(x,len(rename)),rename.setdefault(y,len(rename)),d) for x,y,d in E)
def repairs(edges,budget):
    src={};dst={}
    for k,(a,b,d) in enumerate(edges):
        u=src.get(a,k);v=dst.get(b,k)
        j=u if edges[u][1]!=b else (v if edges[v][0]!=a else k)
        if k!=j:
            if budget:
                for pos in (k,j):yield from repairs(edges[:pos]+edges[pos+1:],budget-1)
            return
        src[a]=dst[b]=k
    yield edges
@lru_cache(None)
def joint_ok(E):
    W=E[:27];A=E[27:]
    return any(all(z[2] for z in components(W+g,81)) for g in repairs(A,5))
@lru_cache(None)
def fits(E,budget):
    return next(repairs(E,budget),None) is not None
def literal(row,a,b,off):
    pool=sorted(set(range(83))-{a,b})
    # Initially identify each active position by the name of its card.
    slots={v:v for v in pool};holds=[a,b];tokens=[]
    for t,c in enumerate(row):
        if c not in slots:return None
        h=slots.pop(c);j=clock[(t+off)%6]
        slots[holds[j]]=h;holds[j]=c;tokens.append(h)
    return tokens
def make(row,off):
    # Symbolic initial holders are two extra labels. Substituting the labels
    # that actually started in the spares resolves at most two aliases.
    hold=[83,84];origin=list(range(85));out=[];ban=[set(),set()];first=[None,None]
    for t,c in enumerate(row):
        if c in hold:return None
        j=clock[(t+off)%6]
        for k in (0,1):
            if first[k] is None:ban[k].add(c)
        u=origin[c];out.append(u);origin[hold[j]]=u;hold[j]=c
        if first[j] is None:first[j]=u
    return out,ban,first
def replacement(a,b,first):
    f={a:first[0],b:first[1]}
    def root(v):
        while v in f:v=f[v]
        return v
    return {a:root(a),b:root(b)}
def check():
    report={}
    for begin in (0,1):
        rows=[r[begin:] for r in load_corpus().values()]
        options=[[ (p,g) for p in range(6) if (g:=make(r,p)) is not None] for r in rows]
        unique=[set() for _ in spec];joint=set();feasible=0
        for a,b in product(range(83),repeat=2):
            if a==b:continue
            allowed=[[(p,g) for p,g in opts if a not in g[1][0] and b not in g[1][1]] for opts in options]
            if not all(allowed):continue
            feasible+=1
            word={}
            for i in (1,2,6,7):
                for p,g in allowed[i]:
                    f=replacement(a,b,g[2]);w=[f.get(x,x) for x in g[0]];word[i,p]=w
                    if (a*83+b)%211==0:assert w==literal(rows[i],a,b,p)
            opts=[[] for _ in spec]
            for m,(i,s,j,t,n) in enumerate(spec):
                for u,_ in allowed[i]:
                    for v,_ in allowed[j]:
                        if i==j and u!=v:continue
                        E=tuple((y,x,t-s) for x,y in zip(word[i,u][s+1-begin:s+n-begin],word[j,v][t+1-begin:t+n-begin]))
                        if m==0:
                            # One contradiction suffices for H3.
                            assert len(dict((x,y) for x,y,_ in E))!=len(set(E)) or len(set(y for x,y,_ in E))!=len(set(E))
                        elif m==2:
                            sig=canonical(E);unique[m].add(sig);assert not fits(sig,4)
                            opts[m].append((v,E))
                        else:
                            sig=canonical(E)
                            if fits(sig,0):opts[m].append((v,E))
            for v,W in opts[1]:
                for u,A in opts[2]:
                    if u==v:
                        sig=canonical(W+A);joint.add(sig);assert not joint_ok(sig)
        report[begin]=dict(feasible=feasible,H1_graphs=len(unique[2]),joint_graphs=len(joint))
        print(begin,report[begin],flush=True)
    return report
if __name__=='__main__':
    (HERE/'negative.json').write_text(json.dumps(check()))
