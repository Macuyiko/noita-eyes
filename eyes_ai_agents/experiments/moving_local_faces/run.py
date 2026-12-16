import collections,hashlib,itertools,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def build(n,maps):
    pairs=list(itertools.permutations(range(n),2));lookup={p:i for i,p in enumerate(pairs)};parent=list(range(len(pairs)))
    def find(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    for m in maps:
        for x,y in itertools.permutations(m,2):
            a,b=find(lookup[x,y]),find(lookup[m[x],m[y]])
            if a!=b:parent[b]=a
    grouped=collections.defaultdict(list)
    for i,p in enumerate(pairs):grouped[find(i)].append(p)
    classes=sorted([sorted(c)for c in grouped.values()]);index={p:i for i,c in enumerate(classes)for p in c}
    valid=[];rows=[[]for _ in range(n)]
    for i,c in enumerate(classes):
        ok=len({x for x,y in c})==len(c)==len({y for x,y in c})and not any((y,x)in c for x,y in c)
        valid.append(ok)
        if ok:
            for x,y in c:rows[x].append(i)
    return dict(n=n,classes=classes,index=index,valid=valid,rows=rows)
def fits(model,R,I,c):return model['valid'][c]and all(R[x]in [-1,y]and I[y]in [-1,x]for x,y in model['classes'][c])
def assign(model,R,I,c):
    R=R.copy();I=I.copy();todo=[c];done=set()
    while todo:
        c=todo.pop()
        if c in done:continue
        done.add(c)
        if not fits(model,R,I,c):return None
        for x,y in model['classes'][c]:
            if R[x]==y:continue
            if R[y]==x:return None
            R[x]=y;I[y]=x
            if R[y]!=-1:
                z=R[y]
                if z==x:return None
                todo.append(model['index'][z,x])
            if I[x]!=-1:
                z=I[x]
                if z==y:return None
                todo.append(model['index'][y,z])
    return R,I
def solve(n,maps,seconds=60,nodecap=200000):
    begin=time.monotonic();model=build(n,maps);nodes=0
    def visit(R,I):
        nonlocal nodes
        nodes+=1
        if nodes>nodecap or time.monotonic()-begin>=seconds:return None,'UNKNOWN',None
        best=None;choices=None
        for x in range(n):
            if R[x]!=-1:continue
            options=[c for c in model['rows'][x]if fits(model,R,I,c)]
            if choices is None or len(options)<len(choices):best=x;choices=options
            if not options:break
        if best is None:return R,'SAT',None
        children=[]
        for c in choices:
            state=assign(model,R,I,c)
            if state is None:children.append([c,None]);continue
            witness,status,proof=visit(*state)
            if status!='EXHAUSTED':return witness,status,None
            children.append([c,proof])
        return None,'EXHAUSTED',dict(row=best,children=children)
    R,status,proof=visit([-1]*n,[-1]*n)
    rec=dict(status=status,nodes=nodes,seconds=time.monotonic()-begin,classes=len(model['classes']),valid_classes=sum(model['valid']),
        root_domains=[len(r)for r in model['rows']],proof=proof)
    if R is not None:rec.update(R=R,key_sha256=digest(R))
    return rec
def valid(R,maps):
    n=len(R)
    return sorted(R)==list(range(n))and all(R[x]!=x and R[R[R[x]]]==x for x in range(n))and all((R[x]==y)==(R[m[x]]==m[y])for m in maps for x,y in itertools.permutations(m,2))
def fixture(seed,sizes):
    rng=random.Random(seed);chart=rng.sample(range(84),84);inverse={s:x for x,s in enumerate(chart)}
    R=[inverse[3*(s//3)+(s%3+1)%3]for s in chart];maps=[];actions=[]
    for j,size in enumerate(sizes):
        blocks=rng.sample(range(28),28)if j<3 else list(range(28));shifts=[rng.randrange(3)for _ in range(28)]if j<3 else[0]*28
        if j==3:
            moving=rng.sample([b for b in range(28)if b!=chart[0]//3],3)
            for b in moving:shifts[b]=1
        image=[3*blocks[s//3]+(s%3+shifts[s//3])%3 for s in range(84)]
        if j<3:domain=rng.sample(range(84),size)
        else:
            fixed=[x for x,s in enumerate(chart)if image[s]==s];domain=rng.sample(fixed,10)
            for b,k in zip(moving,[2,1,1]):domain.extend(inverse[3*b+i]for i in range(k))
            assert len(domain)==size
        maps.append({x:inverse[image[chart[x]]]for x in domain});actions.append(dict(blocks=blocks,shifts=shifts))
    assert valid(R,maps)
    return dict(seed=seed,chart=chart,actions=actions,R=R,maps=maps,key_sha256=digest(dict(chart=chart,actions=actions,R=R)))
def main():
    begin=time.monotonic();rng=random.Random(815999);tiny=[]
    for n in [3,6]:
        covers=[list(p)for p in itertools.permutations(range(n))if all(p[i]!=i and p[p[p[i]]]==i for i in range(n))];assert len(covers)=={3:2,6:40}[n]
        for j in range(30):
            maps=[]
            for _ in range(2):
                domain=rng.sample(range(n),rng.randrange(1,n+1));image=rng.sample(range(n),len(domain));maps.append(dict(zip(domain,image)))
            truth=[p for p in covers if valid(p,maps)];fit=solve(n,maps,5)
            assert fit['status']==('SAT'if truth else'EXHAUSTED')and (not truth or valid(fit['R'],maps))
            tiny.append(dict(n=n,maps=maps,truth=len(truth),fit=fit))
    (HERE/'tiny.json').write_text(json.dumps(tiny,indent=2)+'\n');corpus=ROOT/'data/corpus.json';assert sum(map(len,json.loads(corpus.read_bytes())['full'].values()))==1036
    priorpath=ROOT/'experiments/moving_pair_dial_quotient/inputs.json';prior=json.loads(priorpath.read_bytes());cases={name:[{int(k):v for k,v in m.items()}for m in ms]for name,ms in prior['cases'].items()}
    sources=[fixture(815000+i,list(map(len,cases['raw0_h5trim0'])))for i in range(2)];sourcefits=[];gate=True
    for src in sources:
        f=solve(84,src['maps']);sourcefits.append(f);print('SOURCE',src['seed'],f['status'],f['nodes'],round(f['seconds'],3),flush=True)
        if f['status']!='SAT':gate=False;break
        assert valid(f['R'],src['maps'])
    inputs=dict(cases=cases,sources=sources);(HERE/'inputs.json').write_text(json.dumps(inputs,indent=2)+'\n');actual={}
    if gate:
        for name,maps in cases.items():
            actual[name]=solve(84,maps);f=actual[name]
            if f['status']=='SAT':assert valid(f['R'],maps)
            print(name,f['status'],f['nodes'],round(f['seconds'],3),'classes',f['classes'],f['valid_classes'],flush=True)
    paths=[corpus,priorpath,HERE/'PLAN.md',HERE/'run.py',HERE/'tiny.json',HERE/'inputs.json']
    result=dict(gate=gate,sources=sourcefits,actual=actual,seconds=time.monotonic()-begin,hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p)for p in paths})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n');print('DONE',round(result['seconds'],3),flush=True)
if __name__=='__main__':main()
