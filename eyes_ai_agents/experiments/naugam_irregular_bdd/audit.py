from model import *
from runs import runs
from functools import lru_cache
from collections import Counter
def audit_bdd(ms):
    class Check:
        def __init__(self):self.n=83;self.clauses=[]
        def var(self,_):self.n+=1;return self.n
        def add(self,*lits):self.clauses.append(lits)
    f=Check();nodes,top=bdd(f,list(range(1,84)),ms,ms[0])
    order=[i*41%83 for i in range(83)]
    def accept(mask):
        j=top
        while j>1:
            p,a,b=nodes[j-2];j=b if p in mask else a
        return j
    assert all(accept(m) for m in ms)
    @lru_cache(None)
    def count(i,level):
        if i<2:return (1<<(83-level)) if i else 0
        p,a,b=nodes[i-2];v=order.index(p);assert level<=v
        return (1<<(v-level))*(count(a,v+1)+count(b,v+1))
    assert count(top,0)==len(set(ms))
    # Check every nonterminal's actual CNF rows against its logical truth table.
    cursor=0
    for idx,(p,lo,hi) in enumerate(nodes,2):
        y=82+idx;x=1+p;variables={y,x}
        if lo>1:variables.add(82+lo)
        if hi>1:variables.add(82+hi)
        rows=[]
        while cursor<len(f.clauses)-1 and any(abs(v)==y for v in f.clauses[cursor]) and all(abs(v) in variables for v in f.clauses[cursor]):
            rows.append(f.clauses[cursor]);cursor+=1
        for bits in itertools.product([False,True],repeat=len(variables)):
            a=dict(zip(sorted(variables),bits))
            child=hi if a[x] else lo
            expect=(child==1 if child<2 else a[82+child])==a[y]
            assert expect==all(any(a[abs(v)]==(v>0) for v in row) for row in rows)
    assert cursor==len(f.clauses)-1 and f.clauses[-1]==(82+top,)
    return len(nodes)
def main():
    by_mode=masks();sizes={k:audit_bdd(v) for k,v in by_mode.items()}
    W=[{(s+k)%83 for k in range(41)} for s in range(83)]
    distributions=Counter();cert=[]
    for sig,h in shapes():
        H={p for p in range(83) if h>>p&1};R=runs(H)
        assert len(R)==3 and all(sum(not r.isdisjoint(w) for r in R)<=2 for w in W)
        covers=[next(i for i,w in enumerate(W) if H-r<=w) for r in R]
        cert.append(dict(shape=sig,runs=[sorted(r) for r in R],cover_if_run_omitted=covers))
        distributions[sum(len(r)==1 for r in R)]+=1
    # Check the inverse raw2 table against two literal swaps for every raw0/q/root5.
    checks=0
    for q,r,h in itertools.product(range(83),repeat=3):
        if q==(h+8)%83 or (q-8)%83==(h+33)%83 or h==r or r==(q-8)%83:continue
        p=r
        for z in [h,q]:
            j=(z+33)%83;p=((j if p==z else z if p==j else p)+8)%83
        origin=h if r==(h+33)%83 else r
        v=(origin+8)%83;j=(q+33)%83
        expected=((q if v==j else j if v==q else v)+8)%83
        assert expected==p;checks+=1
    audit=dict(bdd_nodes=sizes,model_counts={k:len(v) for k,v in by_mode.items()},singleton_run_counts=distributions,geometry=cert,literal_openings=checks)
    (HERE/'geometry.json').write_text(json.dumps(audit,separators=(',',':')))
if __name__=='__main__':main()
