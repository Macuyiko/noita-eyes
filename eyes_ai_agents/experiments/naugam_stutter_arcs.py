"""Check prespecified stutter edits with a pair of rooted swaps at each edit."""
import itertools,json,hashlib
from pathlib import Path
import z3
here=Path(__file__).resolve().parent
src=here.parent/'data/corpus.json'
rows=json.loads(src.read_bytes())['full']

def fit(a,b,edits,timeout=1200,block_geometry=False):
    solver=z3.SolverFor('QF_BV')
    solver.set(timeout=timeout)
    def num(i):return z3.BitVecVal(i,7)
    history=[[],[]]
    vars=[]
    arcs=[]
    def origin(x,l):
        for root,partner in reversed(history[l]):
            x=z3.If(x==root,partner,z3.If(x==partner,root,x))
        return x
    observations=[]
    for t,(x,y) in enumerate(zip(a,b)):
        ca,cb=origin(num(x),0),origin(num(y),1)
        if t not in edits:
            observations.append((t,ca,None))
            solver.add(ca==cb)
            arcs=[]
        else:
            p,q=z3.BitVec(f'p{t}',7),z3.BitVec(f'q{t}',7)
            # Both swaps are arcs of the same 83-cycle at this moment.
            # Express partners and starts in one frame before either swap.
            u,v=origin(p,0),origin(q,1)
            solver.add(z3.ULT(p,num(83)),z3.ULT(q,num(83)),p!=num(x),q!=num(y),
                       ca!=cb,u!=v,z3.Or(u!=cb,v!=ca))
            if block_geometry:
                arcs.extend([(ca,u),(cb,v)])
                # Common conceptual deck does not swap at edited steps; every
                # required successor advances exactly one on its same 83-cycle.
                rank=z3.Function(f'rank{t}',z3.BitVecSort(7),z3.BitVecSort(7))
                nodes=[n for arc in arcs for n in arc]
                for first,second in itertools.combinations(nodes,2):
                    solver.add((first==second)==(rank(first)==rank(second)))
                for first,second in arcs:
                    i,j=rank(first),rank(second)
                    solver.add(z3.ULT(i,num(83)),j==z3.If(i==num(82),num(0),i+num(1)))
            observations.extend([(t,ca,u),(t,cb,v)])
            vars.extend([p,q])
            history[0].append((num(x),p))
            history[1].append((num(y),q))
    for (j,c,d),(k,e,f) in itertools.combinations([o for o in observations if o[2] is not None],2):
        reads=[v for t,v,w in observations if j<t<k and w is None]
        # On deleting read cards, the surviving cyclic order is invariant.
        # Both adjacencies survive deletion if none of their endpoints was read.
        repair=z3.Or([v==w for v in reads for w in (c,d,e,f)])
        solver.add(z3.Or(repair,(c==e)==(d==f)))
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

if __name__=='__main__':
    reference=here/'naugam_stutter_reunion.json'
    candidates=[e for e,r in json.loads(reference.read_bytes())['results'] if r[0]=='sat']
    out=[]
    for edits in candidates:
        r=fit(rows['E1'][:50],rows['W1'][:50],edits,timeout=20000,block_geometry=False)
        print(edits,r[0],flush=True)
        out.append((edits,r))
    (here/'naugam_stutter_arcs.json').write_text(json.dumps(dict(results=out,coords='full raw0 E1/W1[0:50) common [1:25); necessary two-arc consistency across unaltered cyclic subsequences',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,reference,Path(__file__))})))


