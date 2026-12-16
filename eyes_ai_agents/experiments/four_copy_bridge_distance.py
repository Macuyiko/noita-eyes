"""Sharp minimum permutation movement between two partially observed maps."""
from collections import Counter
import hashlib,itertools,json,random
from pathlib import Path
from four_copy_retrieval import CORPUS

def distance(f,g):
    inv={y:x for x,y in f.items()}
    perm={x:inv[y] for x,y in g.items()}
    seen=set()
    cycles=[]
    for x in perm:
        if x not in seen:
            orbit=[]
            while x not in seen:
                seen.add(x)
                orbit.append(x)
                x=perm[x]
            cycles.append(orbit)
    return sum(len(o) for o in cycles if len(o)>1),len(perm)-len(cycles),cycles

def complete(n,f,g):
    maps=[f.copy(),g.copy()]
    vertices={(side,x) for x in range(n) for side in range(2)}
    adj={v:[] for v in vertices}
    for color,m in enumerate(maps):
        for x,y in m.items():
            a,b=(0,x),(1,y)
            adj[a].append((b,color))
            adj[b].append((a,color))
    same=[[],[]]
    inventory=Counter()
    def add(a,b,j):
        if a[0]:a,b=b,a
        assert a[0]==0 and b[0]==1 and a[1] not in maps[j] and b[1] not in maps[j].values()
        maps[j][a[1]]=b[1]
    while vertices:
        start=min(vertices)
        todo=[start]
        comp={start}
        while todo:
            for v,_ in adj[todo.pop()]:
                if v not in comp:
                    todo.append(v)
                    comp.add(v)
        vertices-=comp
        ends=sorted(v for v in comp if len(adj[v])<2)
        if not ends:
            inventory['closed_'+str(len(comp))]+=1
            continue
        if len(ends)==1:ends*=2
        a,b=ends
        if a[0]!=b[0]:
            j=1-adj[a][0][1]
            add(a,b,j)
            inventory['opposite_'+str(len(comp)-1)]+=1
        else:
            if len(comp)>1 and adj[a][0][1]==0:a,b=b,a
            same[a[0]].append((len(comp),a,b))
            inventory['same_'+str(a[0])+'_'+str(len(comp)-1)]+=1
    assert len(same[0])==len(same[1])
    for (_,a,b),(_,c,d) in zip(sorted(same[0]),sorted(same[1])):
        add(a,c,0)
        add(b,d,1)
    support,swaps,cycles=distance(*maps)
    return dict(support=support,swaps=swaps,nontrivial_cycles=[o for o in cycles if len(o)>1],
                component_counts=dict(inventory),completed=[list(m[x] for x in range(n)) for m in maps])

def main():
    rp=random.Random(2051)
    for it in range(32):
        n=5
        a,b=[rp.sample(range(n),n) for _ in range(2)]
        f,g=[{i:p[i] for i in rp.sample(range(n),rp.randrange(n+1))} for p in (a,b)]
        r=complete(n,f,g)
        possible=[[dict(enumerate(p)) for p in itertools.permutations(range(n)) if all(p[x]==y for x,y in m.items())] for m in (f,g)]
        ds=[distance(x,y)[:2] for x,y in itertools.product(*possible)]
        assert (r['support'],r['swaps'])==(min(v[0] for v in ds),min(v[1] for v in ds))
    data=json.loads(CORPUS.read_bytes())['full']
    models={}
    for mode in ('full','repeat_only'):
        maps=[]
        for a,b in [(32,37),(62,72)]:
            x=data['W1'][a:a+25]
            y=data['E2'][b:b+25]
            m=dict(zip(x,y))
            assert len(m)==len(set(y))==len(set(m.values()))
            maps.append({k:v for k,v in m.items() if mode=='full' or x.count(k)>1})
        r=complete(83,*maps)
        r['maps']=maps
        models[mode]=r
        print(mode,[len(m) for m in maps],r['support'],r['swaps'],r['nontrivial_cycles'])
    # Sensitivity to omitting both observations at one canonical interior label.
    x=data['W1'][32:57]
    full=models['full']['maps']
    robust=[]
    for c in sorted(set(x)):
        pos=x.index(c)
        late=data['W1'][62+pos]
        r=complete(83,{k:v for k,v in full[0].items() if k!=c},{k:v for k,v in full[1].items() if k!=late})
        robust.append([pos,r['support'],r['swaps']])
    print('one omitted',Counter((s,t) for _,s,t in robust))
    sparse={}
    singles=[i for i,c in enumerate(x) if x.count(c)==1]
    for size in (1,2,3):
        bins=Counter()
        examples={}
        for choice in itertools.combinations(singles,size):
            mats=[m.copy() for m in models['repeat_only']['maps']]
            for i in choice:
                for m,a,b in zip(mats,(32,62),(37,72)):
                    m[data['W1'][a+i]]=data['E2'][b+i]
            r=complete(83,*mats)
            key=(r['support'],r['swaps'])
            bins[key]+=1
            examples.setdefault(key,choice)
        sparse[size]={str(k):[v,examples[k]] for k,v in bins.items()}
        print('add',size,'peak',max(bins),'count and interior offsets',bins[max(bins)],examples[max(bins)])
    files=[CORPUS,Path(__file__),Path(__file__).with_name('four_copy_retrieval.py')]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(models=models,omit_one=robust,sparse=sparse,
        scope='Raw0. W1[32:57) to E2[37:62), W1[62:87) to E2[72:97). Arbitrary bijective completion on 83; target exposed. Comparison of two relative maps only.',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':main()

