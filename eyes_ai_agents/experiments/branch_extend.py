from branch_verify import *
from phrase_gap import Screen
R=Path(__file__)
old=weak(D)
def trim():
    out=[]
    for name,(k,i,l,j,n) in windows.items():
        edges=[((k,i+t),(l,j+t))for t in range(n)]
        ix=[t for t,p in enumerate(edges)if p in old]
        out.extend(edges[min(ix):max(ix)+1])
    return out
def probe(ss,ties):
    ks=('W1','E1','E2')
    p={(k,i):(k,i)for k in ks for i in range(25,len(D[k]))}
    def root(x):
        while p[x]!=x:x=p[x]
        return x
    for a,b in ties:
        if a in p:p[root(a)]=root(b)
    names={}
    ids={u:names.setdefault(root(u),len(names)) for u in p}
    W={k:[ids[k,i]for i in range(25,len(D[k]))]for k in ks}
    s=Screen(W,{k:D[k][25:]for k in ks})
    full=set(ids.values())
    r=[e for e in ss if all((a in e)==(b in e)for a,b in ties)and s(full-{ids[u]for u in e})]
    s.close();return r
if __name__=='__main__':
    ss=set(schedules());ties=trim();print(len(ties))
    kept=probe(ss,ties)
    print(len(kept),Counter(tuple(sorted(k for k,i in s))for s in kept))
    print(Counter(i for s in kept for k,i in s if k=='W1'))
    print(kept[:3])
