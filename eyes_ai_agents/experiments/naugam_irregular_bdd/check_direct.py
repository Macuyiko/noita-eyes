"""Reconstruct the fixed-shape CNF independently from the literal deck operation."""
from model import HERE,ROOT,sha
import hashlib,itertools,json
def verify():
    rows=json.loads((ROOT/'data/corpus.json').read_text())
    meta=json.loads((HERE/'direct_inputs.json').read_text())['direct_actual']
    digest=hashlib.sha256(f"p cnf {meta['variables']} {meta['clauses']}".ljust(79).encode()+b'\n')
    n=count=0
    def alloc(k):
        nonlocal n
        n+=k;return tuple(range(n+1-k,n+1))
    def put(*lits):
        nonlocal count
        count+=1;digest.update((' '.join(map(str,lits))+' 0\n').encode())
    def eq(vec,c):return tuple(v if c&(1<<i) else -v for i,v in enumerate(vec))
    def miss(vec,c):return tuple(-x for x in eq(vec,c))
    def unique(xs):
        put(*xs);w=0
        for x in xs[:-1]:
            v,=alloc(1);put(-x,v)
            if w:put(-w,v);put(-x,-w)
            w=v
        if w:put(-xs[-1],-w)
    pos=tuple(range(38))+(40,80)
    root=[alloc(7) for p in range(83)]
    for vec in root:
        for c in range(83,128):put(*miss(vec,c))
    for a,b in itertools.combinations(root,2):
        dif=alloc(7)
        for d,x,y in zip(dif,a,b):put(-d,x,y);put(-d,-x,-y)
        put(*dif)
    def indicator(p,c):
        v,=alloc(1)
        for x in eq(root[p],c):put(-v,x)
        put(v,*miss(root[p],c));return v
    second={q:indicator((q-8)%83,66) for q in pos};unique(list(second.values()))
    assert list(second.values())==list(range(24403,24443))
    loc=[indicator(p,5) for p in range(83)]
    # Build literal forward permutation maps: 66 is untouched at raw0, raw1 head q.
    lift={}
    for q in pos:
        deck=list(range(83));deck=deck[-8:]+deck[:-8]
        j=(q+33)%83;deck[q],deck[j]=deck[j],deck[q];deck=deck[-8:]+deck[:-8]
        lift[q]=[deck.index(r) for r in range(83)]
    for r,x in enumerate(loc):
        for q,v in second.items():
            if lift[q][r] not in pos:put(-x,-v)
    uses=[[],[],[]]
    for name in rows['names']:
        row=rows['full'][name];state=root
        for t,c in enumerate(row):
            select=second if t==1 else dict(zip(pos,alloc(len(pos))))
            if t!=1:unique(list(select.values()))
            if t==0:first=select
            if t==2:
                for r,x in enumerate(loc):
                    entry=(r-33)%83
                    for q,v in second.items():
                        ordinary=lift[q][r]
                        if ordinary not in pos:continue
                        off=[first[entry]] if entry in pos else []
                        put(-x,-v,*off,select[ordinary])
                        if off:
                            special=lift[q][entry];target=[select[special]] if special in pos else []
                            put(-x,-v,-off[0],*target)
            for p,v in select.items():
                cat=0 if p<38 else 1 if p==40 else 2
                uses[cat].append(v)
                for x in eq(state[p],c):put(-v,x)
                put(v,*miss(state[p],c))
            for p in range(83):
                if p not in pos:put(*miss(state[p],c))
            if t==len(row)-1:break
            moved=[]
            for p,old in enumerate(state):
                h=(p-33)%83
                writers=[select[i] for i in (p,h) if i in select]
                new=alloc(7) if writers else old
                moved.append(new)
                if not writers:continue
                for i,(x,y) in enumerate(zip(old,new)):
                    put(*writers,-x,y);put(*writers,x,-y)
                    if p in pos:
                        src=state[(p+33)%83][i];put(-select[p],-src,y);put(-select[p],src,-y)
                    if h in pos:put(-select[h],eq(new,c)[i])
                if h in pos:put(select[h],*miss(new,c))
            state=moved[-8:]+moved[:-8]
    for vs in uses:put(*dict.fromkeys(vs))
    assert (n,count,digest.hexdigest())==(meta['variables'],meta['clauses'],meta['cnf_sha256'])
    assert digest.hexdigest()==sha(HERE/'direct_actual.cnf')
    print(n,count,digest.hexdigest())
if __name__=='__main__':verify()
