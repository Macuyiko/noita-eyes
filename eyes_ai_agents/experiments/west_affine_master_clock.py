"""Classify affine relative starting wheels from a putative single insertion."""
import itertools,json,random
from collections import defaultdict,Counter
from hashlib import sha256
from pathlib import Path
from ortools.sat.python import cp_model

def forms(n,pairs,a,b):
    graph=defaultdict(list);inv=pow(a,-1,n)
    for p,q,z in pairs:
        graph[p].append((q,a,b+z));graph[q].append((p,inv,-inv*(b+z)))
    seen=set();groups=[];fixed=set()
    for start in sorted(graph):
        if start in seen:continue
        pos={start:(1,0)};values=set(range(n));todo=[start]
        while todo:
            u=todo.pop();m,k=pos[u]
            for v,s,c in graph[u]:
                mm,kk=s*m%n,(s*k+c)%n
                if v not in pos:pos[v]=(mm,kk);todo.append(v)
                elif pos[v]!=(mm,kk):
                    g,h=pos[v];values={x for x in values if ((g-mm)*x+h-kk)%n==0}
                    if not values:return None
        seen.update(pos)
        choices=[]
        for x in sorted(values):
            f={k:(m*x+c)%n for k,(m,c) in pos.items()}
            if len(set(f.values()))==len(f):choices.append(f)
        if not choices:return None
        if len(choices)==1:
            block=set(choices[0].values())
            if block&fixed:return None
            fixed|=block
        groups.append(choices)
    return groups

def complete(n,groups):
    model=cp_model.CpModel();opts=defaultdict(list);terms=[]
    for group in groups:
        vs=[model.new_bool_var('translation') for _ in group];model.add_exactly_one(vs)
        for v,f in zip(vs,group):
            for x in f.values():opts[x].append(v)
        terms.append(vs)
    for vs in opts.values():model.add_at_most_one(vs)
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=8
    status=solver.solve(model)
    if status==cp_model.INFEASIBLE:return None
    assert status in (cp_model.OPTIMAL,cp_model.FEASIBLE)
    f={}
    for vs,group in zip(terms,groups):
        f.update(next(m for v,m in zip(vs,group) if solver.value(v)))
    unused=iter(sorted(set(range(n))-set(f.values())))
    return [f[k] if k in f else next(unused) for k in range(n)]

def gate():
    rng=random.Random(20291);n=5
    for _ in range(60):
        pairs=[(rng.randrange(n),rng.randrange(n),rng.randrange(2)) for _ in range(rng.randrange(1,9))]
        a,b=rng.randrange(1,n),rng.randrange(n)
        want=any(all(f[q]==(a*f[p]+b+z)%n for p,q,z in pairs) for f in itertools.permutations(range(n)))
        gs=forms(n,pairs,a,b)
        assert want==(gs is not None and complete(n,gs) is not None)
    # Construct physical panels with separate starting point/stride and identical
    # input, ordinary +1 except one variable West insertion. Invert into deck.
    for a,s in [(1,1),(4,7),(76,1),(30,17)]:
        n=83;master=rng.sample(range(n),n);b=rng.randrange(n)
        x={v:j for j,v in enumerate(master)};west=[None]*n
        for c,h in x.items():west[(a*h+b)%n]=c
        hs=rng.choices(range(0,82,2),k=66)
        pairs=[]
        for t,h in enumerate(hs,33):
            z=int(t>=66)
            westval=west[(h-t-1-s*z)%n]
            eastval=master[(h-t)%n]
            pairs.append((westval,eastval,z))
        # Y=X/s+k; shift k absorbs intercept except at a=1.
        inv=pow(s,-1,n);bias=(b+1)*inv%n
        k=0 if a==1 else bias*pow(a-1,-1,n)%n
        normalized={c:(v*inv+k)%n for c,v in x.items()}
        bias=(bias+(1-a)*k)%n
        gs=forms(n,pairs,a,bias)
        assert gs and all(any(all(normalized[c]==v for c,v in f.items()) for f in choices) for choices in gs)
    return 60,4

def main():
    here=Path(__file__).parent;src=here.parent/'data/corpus.json'
    panels=json.loads(src.read_bytes())['full'];n=83
    pairs=[(panels['W4'][i+1+(i>=66)],panels['E5'][i],int(i>=66)) for i in range(33,99)]
    oracle=gate()
    zero_delta=any(len({q for x,q,_ in pairs if x==p})>1 for p,_,_ in pairs);assert zero_delta
    surviving=[]
    for a in range(1,n):
        for b in (range(n) if a==1 else [0]):
            gs=forms(n,pairs,a,b)
            if gs is not None:surviving.append((a,b,gs))
    results=[]
    for a,b,gs in surviving:
        fixed={c:v for choices in gs if len(choices)==1 for c,v in choices[0].items()}
        proofs={}
        for stride in range(1,n):
            reads={}
            for t,(_,q,_) in enumerate(pairs,33):
                if q in fixed:reads.setdefault((stride*fixed[q]+t)%n,t)
            cert=next(([reads[h],reads[(h+1)%n]] for h in sorted(reads) if (h+1)%n in reads),None)
            proofs[stride]=cert
        full=complete(n,gs)
        if full:assert all(full[q]==(a*full[p]+b+z)%n for p,q,z in pairs)
        results.append(dict(a=a,b=b,fixed=fixed,full=full,guard_certificates=proofs))
    out=dict(results=results,zero_jump_excluded=zero_delta,oracle=oracle,coords='E5 raw[33:99), W4 raw[34:67) and [68:101). Same 66 heads; ordinary 83-cycle, private affine start positions from one arbitrary master; West extra rotation s arbitrary. Y(e)=aY(w)+b+post after rescaling by s and shifting origin. Guard certificates are raw E5 indices whose required head slots differ by +1. Actual previously exposed; no language or other panels used.',hashes={str(p.relative_to(here.parent)):sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=1))
    print([(r['a'],len(r['fixed']),r['full'] is not None,sum(p is not None for p in r['guard_certificates'].values())) for r in results])
if __name__=='__main__':main()
