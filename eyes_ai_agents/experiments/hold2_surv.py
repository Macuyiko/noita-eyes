from hold2_align import *
from collections import defaultdict
src=Path(__file__)
E=[(k,t,(a,i+t),(b,j+t)) for k,(a,i,b,j,n)in windows.items() for t in range(n)]
cc=[{a,b} for k,t,a,b in E]
while any(x&y for x,y in itertools.combinations(cc,2)):
 x,y=next((x,y)for x,y in itertools.combinations(cc,2)if x&y);cc.remove(x);y.update(x)
cc=sorted(map(sorted,cc))
def labels(n,p=(0,)):
    if len(p)==n:yield p
    else:
        for i in range(max(p)+2):yield from labels(n,p+(i,))
def options(c):
    edges=[(k,t,c.index(a),c.index(b)) for k,t,a,b in E if a in c]
    out={}
    for L in labels(len(c)):
        B=tuple(int(L[i]!=L[j])for k,t,i,j in edges)
        if any(t in W[k]and y for (k,t,i,j),y in zip(edges,B)):continue
        if B not in out or max(L)<max(out[B]):out[B]=L
    return [(k,t) for k,t,i,j in edges],out
O=list(map(options,cc))
def run2():
    m=cp.CpModel()
    b={(k,t):m.new_bool_var('')for k,t,a,g in E}
    for edges,out in O:m.add_allowed_assignments([b[x]for x in edges],list(out))
    m.minimize(sum(b.values()))
    s=cp.CpSolver();s.parameters.num_search_workers=6
    pre=json.loads(src.with_name('hold2_align.json').read_text())['results'][2]
    assert pre['weak'] and not pre['start']
    cuts=set()
    def add(z):
        cuts.add(z);m.add_bool_or([b[k,t]for k,l,r in z for t in range(l,r)])
    for z in pre['cuts']:add(tuple(tuple(x)for x in z))
    for it in range(300):
        assert s.solve(m)==cp.OPTIMAL
        ed={k:[t for t in range(len(G[k])) if s.value(b[k,t])]for k in G}
        seg=list(split(ed,0));new=set()
        for v in [(x,) for x in seg]+list(itertools.combinations(seg,2)):
            if not ok(v):
                for order in [v,v[::-1]]:new.add(tuple(sorted(shrink(order))))
        if not new:
            print(it,s.objective_value,ed,len(cuts))
            return dict(minimum=int(s.objective_value),ed=ed,cuts=sorted(cuts))
        for z in new:
            assert z not in cuts
            add(z)
    raise ValueError()
if __name__=='__main__':
    r=run2()
    print(len(cc),len(E),sum(map(len,cc)),sum(len(v)for u,v in O))
    src.with_suffix('.json').write_text(json.dumps(r))
