"""Check prespecified stutter edits with a pair of rooted swaps at each edit."""
import itertools,json,hashlib
from pathlib import Path
import z3
here=Path(__file__).resolve().parent
src=here.parent/'data/corpus.json'
rows=json.loads(src.read_bytes())['full']

def fit(a,b,edits,timeout=1200):
    solver=z3.SolverFor('QF_BV')
    solver.set(timeout=timeout)
    def num(i):return z3.BitVecVal(i,7)
    history=[[],[]]
    vars=[]
    def origin(x,l):
        for root,partner in reversed(history[l]):
            x=z3.If(x==root,partner,z3.If(x==partner,root,x))
        return x
    for t,(x,y) in enumerate(zip(a,b)):
        ca,cb=origin(num(x),0),origin(num(y),1)
        if t not in edits:
            solver.add(ca==cb)
        else:
            p,q=z3.BitVec(f'p{t}',7),z3.BitVec(f'q{t}',7)
            # Both swaps are arcs of the same 83-cycle at this moment.
            # Express partners and starts in one frame before either swap.
            u,v=origin(p,0),origin(q,1)
            solver.add(z3.ULT(p,num(83)),z3.ULT(q,num(83)),p!=num(x),q!=num(y),
                       ca!=cb,u!=v,z3.Or(u!=cb,v!=ca))
            vars.extend([p,q])
            history[0].append((num(x),p))
            history[1].append((num(y),q))
    status=solver.check()
    if status!=z3.sat:return [str(status)]
    vals=[solver.model()[z].as_long() for z in vars]
    maps=[list(range(83)),list(range(83))]
    pos=0
    for t,(x,y) in enumerate(zip(a,b)):
        l,r=maps
        assert (l[x]!=r[y])==(t in edits)
        if t in edits:
            p,q=vals[pos:pos+2];pos+=2
            assert l[p]!=r[q] and not (l[p]==r[y] and r[q]==l[x])
            l[x],l[p]=l[p],l[x];r[y],r[q]=r[q],r[y]
    return [str(status),vals]
def scan(a,b,end):
    results=[]
    for count in range(1,6):
        tests=[]
        for extra in itertools.combinations(range(26,end),count-1):
            edits=(0,25)+extra
            status=fit(a[:end],b[:end],edits)
            tests.append([edits,status])
            if status[0]=='sat':break
        results.append(tests)
        print(end,count,{v:sum(r[1][0]==v for r in tests) for v in ('sat','unsat','unknown')},flush=True)
        if tests[-1][1][0]=='sat':break
    return results
if __name__=='__main__':
    a,b=rows['E1'],rows['W1']
    result=scan(a,b,37)
    (here/'naugam_stutter_edits.json').write_text(json.dumps(dict(results=result,coords='full raw0 E1/W1; equal plaintext heads [1:25); header and raw25 differ; independent necessary partner choices each edit',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__))})))
