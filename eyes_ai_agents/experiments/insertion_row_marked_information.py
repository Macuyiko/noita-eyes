"""Pin the observed West insertion output to any prescribed read slot."""
import itertools,json,math,random
from decimal import Decimal,localcontext
from pathlib import Path
from hashlib import sha256
from insertion_row_information import cycles,pack,count


def witness(perm,h,pre,paths):
    rings=cycles(perm)
    ring=next(r for r in rings if h in r);rings.remove(ring)
    pos=ring.index(h);ordered=ring[pos:]+ring[:pos]
    p=pre.copy();others=[path for path in paths if 21 not in path]
    if len(ordered)==1:
        # The pre-flank never constrained the image of 73 or the label 21.
        a,b=p.index(21),p.index(35)
        p[a],p[b]=p[b],p[a]
        placed={21:h}
        others=others+[[35]]
    else:
        placed={35:ordered[-1],21:h}
        if len(ordered)>2:rings.append(ordered[1:-1])
    f=pack(rings,others)
    if f is None:return None
    f.update(placed)
    assert sorted(f)==sorted(f.values())==list(range(83)) and f[21]==h
    inv={v:k for k,v in f.items()}
    return p,[inv[perm[f[p[i]]]] for i in range(83)],[f[i] for i in range(83)]


def tiny():
    totals=[]
    for n,d,t in [(5,1,1),(6,2,0),(7,1,1),(8,1,2)]:
        brute=0
        for perm in itertools.permutations(range(n)):
            ringlist=cycles(perm)
            ring=next(r for r in ringlist if 0 in r)
            ringlist.remove(ring);ringlist.append(ring[min(len(ring),2):])
            slots=sum(map(len,ringlist))
            if slots<2*d+3*t:continue
            lengths=[2]*d+[3]*t+[1]*(slots-2*d-3*t)
            paths=[];start=0
            for k in lengths:paths.append(list(range(start,start+k)));start+=k
            brute+=pack(ringlist,paths) is not None
        assert brute==count(n,d,t,marked=True)
        totals.append((n,d,t,brute))
    return totals


if __name__=='__main__':
    src=Path('data/corpus.json');prior=Path('experiments/insertion_row_information.json')
    data=json.loads(prior.read_bytes());p=json.loads(src.read_bytes())['full']
    pre=[data['pre'][str(i)] for i in range(83)];paths=data['paths']
    assert [row for row in paths if 21 in row]==[[35,21]]
    assert p['W4'][67]==21
    checks=tiny()
    total=math.factorial(83);passing=count(83,21,3,marked=True)
    with localcontext() as ctx:
        ctx.prec=12
        frac=str(Decimal(total-passing)/Decimal(total))
    rng=random.Random(20391);tested=0
    for _ in range(24):
        row=rng.sample(range(83),83)
        for h in range(83):
            a,b,f=witness(row,h,pre,paths)
            assert all(a[x]==y for x,y in zip(p['E5'][33:66],p['W4'][34:67]))
            assert all(b[x]==y for x,y in zip(p['E5'][66:99],p['W4'][68:101]))
            tested+=1
    print(frac,tested,checks)
    out=dict(upper_bound_rejected_fraction=frac,total=str(total),passing=str(passing),failing=str(total-passing),
             checked_marked_witnesses=tested,tiny=checks,seed=20391,scope='Raw0. Same N1615 flank assumptions, arbitrary entry label-to-slot bijection with W4[67]=21 in one specified slot h. Uniform permutation counts for fixed h. Different pre completions allowed depending on whether row fixes h. All target exposed.',
             hashes={str(f):sha256(f.read_bytes()).hexdigest() for f in (src,prior,Path(__file__),Path(__file__).with_name('insertion_row_information.py'))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=1))
