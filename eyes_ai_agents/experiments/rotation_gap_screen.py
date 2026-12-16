from rotation_cost_audit import *
from itertools import combinations
import sys
mode=sys.argv[1] if len(sys.argv)>1 else "pair"
p=Path(__file__)
data=json.loads(CORPUS.read_bytes())['full']
w,o=setup(data)
gaps={}
for name in WINDOWS:
    anchors=sorted(t for k,t in w if k==name)
    for l,r in zip(anchors,anchors[1:]):
        if r>l+1:gaps[name,l+1,r]=[(name,t) for t in range(l+1,r)]
opt={x:o[x] for v in gaps.values() for x in v}
assert len(opt)==63
rng=random.Random(2101)
for _ in range(8):
    deck=rng.sample(range(83),83)
    rates=rng.choices(range(83),k=37)
    ids={(k,t):i for i,(k,t) in enumerate((k,t) for k,row in data.items() for t in range(len(row)))}
    for a,b in (w|opt).values():
        x,y=ids[a],ids[b]
        ids={k:x if v==y else v for k,v in ids.items()}
    codes={i:rng.randrange(37) for i in sorted(set(ids.values()))}
    plant={}
    for k,row in data.items():
        z=rng.randrange(83);plant[k]=[]
        for t in range(len(row)):
            h=codes[ids[k,t]]
            plant[k].append(deck[(z+h)%83])
            z=(z+rates[h])%83
    assert not collision(system(plant,w|opt),w|opt)
if mode in ('stretch','column'):
    shift=dict(H1=0,H3=0,H5=-5,W1S=-1,H6=-4)
    joint={}
    for name,t in opt:
        joint.setdefault(('E4/W4' if name=='H3' else 'quartet',t+shift[name]),[]).append((name,t))
    gaps={}
    for a,t in sorted(joint):
        if mode=='column' or (a,t-1) not in joint:start=t
        gaps.setdefault((a,start),[]).extend(joint[a,t])
elif mode!='pair':raise ValueError(mode)
eq=system(data,w|opt)
keys=list(gaps)
def test(kept):
    return collision(eq,[*w,*[x for i in sorted(kept) for x in gaps[keys[i]]]])
def sweep():
    deadline=time.monotonic()+90
    cores=[]
    allg=set(range(len(keys)))
    for n in range(len(keys)+1):
        solutions=[]
        for cut in combinations(allg,n):
            if any(not c.intersection(cut) for c in cores):continue
            if time.monotonic()>deadline:return n,False,solutions,cores
            keep=allg-set(cut)
            result=test(keep)
            if result is None:
                solutions.append(cut)
                continue
            core={i for i in keep if result[1].intersection(gaps[keys[i]])}
            for i in sorted(core):
                if test(core-{i}):core.remove(i)
            assert core
            cores.append(core)
        if solutions:return n,True,solutions,cores
n,done,solutions,cores=sweep()
print(keys,n,done,len(solutions),len(cores),solutions[:5],flush=True)
cs=[[x for i in sorted(c) for x in gaps[keys[i]]] for c in cores]
verify(data,w,opt,cs)
for k in range(n+1):
    with Solver(name='cadical195',bootstrap_with=[[i+1 for i in c] for c in cores]) as s:
        s.append_formula(CardEnc.atmost(list(range(1,len(keys)+1)),k).clauses)
        if s.solve():
            assert k==n
            break
out=dict(windows=WINDOWS,coordinates='raw zero-based header-inclusive, gaps half-open relative to windows',seed=2101,controls=8,keys=keys,lower=n,complete_linear_screen=done,cuts=solutions,cores=[sorted(c) for c in cores],hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (p,CORPUS,p.with_name('paperclip_three_distances.py'),p.with_name('rotation_lower.py'),p.with_name('rotation_cost_audit.py'))})
out.update(mode=mode,members=list(gaps.values()))
p.with_name(p.stem+('' if mode=='pair' else '_'+mode)+'.json').write_text(json.dumps(out,indent=1))
