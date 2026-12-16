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
    # The ranks are in units of D in an unrotated deck. At shared-head
    # steps the abstract read swaps with its clockwise neighbor. At edits
    # both swaps are absorbed by the private charts; abstract ranks stand still.
    last=max(edits)
    observations=[(t,c,d) for t,c,d in observations if 25<=t<=last]
    labels=list({v.get_id():v for _,c,d in observations for v in ([c] if d is None else [c,d])}.values())
    base=z3.Function('circle_start',z3.BitVecSort(7),z3.BitVecSort(7))
    ranks={x.get_id():base(x) for x in labels}
    for x in labels:solver.add(z3.ULT(base(x),num(83)))
    for x,y in itertools.combinations(labels,2):solver.add((x==y)==(base(x)==base(y)))
    def following(v):return z3.If(v==num(82),num(0),v+num(1))
    for t,c,d in observations:
        i=ranks[c.get_id()]
        j=following(i)
        if d is not None:
            solver.add(ranks[d.get_id()]==j)
        else:
            ranks={key:z3.If(val==i,j,z3.If(val==j,i,val)) for key,val in ranks.items()}
    # Sufficient constructive restriction at raw25. Header labels and their
    # partners are unobserved in the common prefix. Try keeping their arcs
    # intact, then physically backtrack the shared prefix and check them.
    allterms=labels+[num(a[0]),num(b[0]),vars[0],vars[1]]
    for x in allterms:solver.add(z3.ULT(base(x),num(83)))
    for x,y in itertools.combinations(allterms,2):solver.add((x==y)==(base(x)==base(y)))
    touched=set(a[1:25])
    def clockwise(x,y):
        x,y=z3.ZeroExt(1,x),z3.ZeroExt(1,y)
        return z3.If(z3.UGE(y,x),y-x,83+y-x)
    for h,p in [(num(a[0]),vars[0]),(num(b[0]),vars[1])]:
        delta=clockwise(base(h),base(p))
        solver.add(z3.ULE(delta,len(touched)+1))
        for term in allterms:
            between=z3.And(term!=h,term!=p,z3.ULT(clockwise(base(h),base(term)),delta))
            solver.add(z3.Implies(between,z3.Or([term==num(c) for c in touched])))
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
    root=[None]*83
    for x in allterms:
        label=solver.model().eval(x).as_long()
        i=solver.model().eval(base(x)).as_long()
        assert root[i] in (None,label)
        root[i]=label
    free=iter(sorted(set(range(83))-set(root)))
    root=[next(free) if x is None else x for x in root]
    import random
    rgen=random.Random(144699)
    pinned={solver.model().eval(base(x)).as_long() for x in allterms}
    holes=sorted(set(range(83))-pinned)
    for trial in range(1000):
        candidate=root.copy()
        spare=[root[i] for i in holes]
        if trial:rgen.shuffle(spare)
        for i,c in zip(holes,spare):candidate[i]=c
        for j in range(24,0,-1):
            # Equal outputs in this prefix are outside both rooted swaps.
            assert a[j]==b[j] and a[j] not in [a[0],b[0],vals[0],vals[1]]
            i=candidate.index(a[j])
            prev=(i-1)%83
            candidate[i],candidate[prev]=candidate[prev],candidate[i]
        if all(candidate[(candidate.index(c)+1)%83]==v for c,v in [(a[0],vals[0]),(b[0],vals[1])]):break
    else:return ['no sampled reconstruction']
    root=candidate
    heads=[]
    for stream in (a,b):
        deck=root.copy()
        word=[]
        for c in stream:
            i=deck.index(c)
            word.append(i)
            j=(i+1)%83
            deck[i],deck[j]=deck[j],deck[i]
        heads.append(word)
    assert [i for i,(p,q) in enumerate(zip(*heads)) if p!=q]==list(edits)
    return [str(status),vals,root,heads]

if __name__=='__main__':
    reference=here/'naugam_stutter_reunion.json'
    candidates=[e for e,r in json.loads(reference.read_bytes())['results'] if r[0]=='sat']
    out=[]
    for edits in candidates:
        r=fit(rows['E1'][:50],rows['W1'][:50],edits,timeout=12000,block_geometry=False)
        print(edits,r[0],flush=True)
        out.append((edits,r))
    (here/'naugam_stutter_projected.json').write_text(json.dumps(dict(results=out,coords='full raw0 E1/W1[0:50) common [1:25); physical full83 input window D1 S0, single common initial deck',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,reference,Path(__file__))})))




