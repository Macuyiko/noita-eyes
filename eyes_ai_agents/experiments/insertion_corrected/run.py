import hashlib
import importlib.util
import itertools
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
KERNEL=ROOT/'experiments/bank_relations/relations.py'
spec=importlib.util.spec_from_file_location('corrected_bank_kernel',KERNEL)
R=importlib.util.module_from_spec(spec);spec.loader.exec_module(R)
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
WINDOWS=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34),(0,33,1,33,17)]


def aligns(offset):
    return [(a,s+1-offset,b,t+1-offset,n-1) for a,s,b,t,n in WINDOWS]


def certificate(problem):
    if problem['structural']:
        return dict(status='STRUCTURAL',witness=problem['structural'][0])
    basis={}
    for i,eq in enumerate(problem['equations']):
        row=sum((x%2)<<j for j,x in enumerate(eq['coefficients']))
        rhs=eq['rhs']%2;terms={i}
        while row:
            p=(row&-row).bit_length()-1
            if p not in basis:
                basis[p]=(row,rhs,terms)
                break
            r,b,t=basis[p];row^=r;rhs^=b;terms=terms^t
        if not row and rhs:
            return dict(status='PARITY_CONTRADICTION',rows=sorted(terms))
    return dict(status='NO_PARITY_CONTRADICTION',rank=len(basis),
                free=len(problem['components'])-len(basis))


def physical(deck,k,rows):
    allslots=[]
    for row in rows:
        d=deck[:];slots=[]
        for c in row:
            r=d.index(c)
            assert r!=k
            slots.append(r);d.pop(r);d.insert(k,c)
        allslots.append(slots)
    return allslots


def check_truth(problem,deck,k):
    assert not problem['structural']
    left=set(deck[:k]);values=[]
    for component in problem['components']:
        colors={int(x in left) for x in component}
        assert len(colors)==1
        values.append(colors.pop())
    for eq in problem['equations']:
        assert sum(a*b for a,b in zip(eq['coefficients'],values))==eq['rhs']
    assert certificate(problem)['status']=='NO_PARITY_CONTRADICTION'


def plant(seed,lengths,alignment,fixed_center=None):
    rng=random.Random(seed)
    deck=rng.sample(range(83),83);k=rng.randrange(1,82)
    if fixed_center is not None:
        j=deck.index(fixed_center);deck[k],deck[j]=deck[j],deck[k]
    positions=[(p,i) for p,n in enumerate(lengths) for i in range(n)]
    parent={x:x for x in positions}
    def root(x):
        while parent[x]!=x:
            x=parent[x]
        return x
    for a,s,b,t,n in alignment:
        for i in range(n):
            parent[root((a,s+i))]=root((b,t+i))
    available=[r for r in range(83) if r!=k]
    codes={root(x):rng.choice(available) for x in positions}
    rows=[]
    for p,n in enumerate(lengths):
        d=deck[:];row=[]
        for i in range(n):
            r=codes[root((p,i))];c=d.pop(r);row.append(c);d.insert(k,c)
        rows.append(row)
    problem=R.compile_relations(rows,83,deck[k],alignment)
    check_truth(problem,deck,k)
    slots=physical(deck,k,rows)
    assert all(slots[a][s:s+n]==slots[b][t:t+n] for a,s,b,t,n in alignment)
    return dict(seed=seed,center=deck[k],equations=len(problem['equations']),
                components=len(problem['components']),status='PASS')


def tiny():
    count=0
    for deck0 in itertools.permutations(range(4)):
        deck=list(deck0)
        for k in range(4):
            for row in itertools.product(range(4),repeat=4):
                if row[0]==deck[k] or any(a==b for a,b in zip(row,row[1:])):
                    continue
                slots=physical(deck,k,[row])[0]
                # Every equal physical slot pair is a legitimate input tie.
                alignment=[(0,i,0,j,1) for i,j in itertools.combinations(range(4),2)
                           if slots[i]==slots[j]]
                problem=R.compile_relations([row],4,deck[k],alignment)
                check_truth(problem,deck,k)
                count+=1
    return count


def main():
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert sum(map(len,full.values()))==1036 and list(full)==NAMES
    tiny_count=tiny()
    controls=[];results=[]
    for framing,offset in [('ordinary',0),('external',1),('initial_center',2)]:
        rows=[full[p][offset:] for p in NAMES];alignment=aligns(offset)
        for i in range(8):
            controls.append(dict(framing=framing,**plant(627000+100*offset+i,
                list(map(len,rows)),alignment,66 if offset==2 else None)))
        for H in ([66] if offset==2 else range(83)):
            p=R.compile_relations(rows,83,H,alignment)
            results.append(dict(framing=framing,payload_raw_offset=offset,H=H,
                                problem=p,certificate=certificate(p)))
    files=[ROOT/'data/corpus.json',HERE/'PLAN.md',KERNEL,Path(__file__)]
    out=dict(hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
             coordinates='zero-based header-inclusive half-open; named payload offset',
             full_corpus_symbols=1036,windows=WINDOWS,tiny_physical_cases=tiny_count,
             controls=controls,results=results)
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    for framing in ('ordinary','external','initial_center'):
        cases=[x['certificate']['status'] for x in results if x['framing']==framing]
        print(framing,{status:cases.count(status) for status in sorted(set(cases))})


if __name__=='__main__':
    main()
