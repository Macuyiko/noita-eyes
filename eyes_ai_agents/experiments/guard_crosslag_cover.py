"""Necessary trigger counts from untouched cards across co-initial deck trajectories."""
import hashlib,itertools,json,random
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
from ortools.sat.python import cp_model
ROOT=Path(__file__).resolve().parents[1]
def costs(rows,n,periodic):
    m=len(rows);size=1<<m
    allowed=[[0]*m for _ in range(m)]
    for i,j in itertools.product(range(m),repeat=2):
        allowed[i][j]=sum(1<<s for s in range(size) if s&((1<<i)|(1<<j)))
    every=(1<<size)-1;within=[[every]*n for _ in range(2)]
    cross=[[every]*n for _ in range(n)]
    for i,a in enumerate(rows):
        for j,b in enumerate(rows):
            for t,x in enumerate(a):
                end=t+1
                times=range(end%n,len(b),n) if periodic else ([end] if end<len(b) else [])
                for u in times:
                    y=b[u]
                    if i%2==j%2:
                        if x==y:within[i%2][x]&=allowed[i][j]
                    else:
                        c,d=(x,y) if i%2==0 else (y,x)
                        cross[c][d]&=allowed[i][j]
    bins=[sum(1<<s for s in range(size) if s.bit_count()==k) for k in range(m+1)]
    def mincount(mask):return next(k for k,b in enumerate(bins) if mask&b)
    weight=[[mincount(within[0][c]&within[1][d]&cross[c][d]) for d in range(n)] for c in range(n)]
    return weight,[sum(mincount(x) for x in group) for group in within]
def minimize(w,k):
    n=len(w);base=sum(w[i][i] for i in range(n))
    if k==0:return base,[]
    model=cp_model.CpModel();edges={};gain={}
    for i,j in itertools.combinations(range(n),2):
        g=w[i][i]+w[j][j]-w[i][j]-w[j][i]
        if g>0:edges[i,j]=model.new_bool_var('pair');gain[i,j]=g
    for i in range(n):model.add_at_most_one(z for e,z in edges.items() if i in e)
    model.add(sum(edges.values())<=k)
    model.maximize(sum(gain[e]*z for e,z in edges.items()))
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=16 if n>7 else 1
    assert solver.solve(model)==cp_model.OPTIMAL
    pairs=[e for e,z in edges.items() if solver.value(z)]
    return base-sum(gain[e] for e in pairs),pairs
def inspect(rows,n,periodic):
    w,within=costs(rows,n,periodic)
    a=np.array(w);i,j=linear_sum_assignment(a)
    out={'separateWithinContributions':within,'involutions':{},'anyPermutation':int(a[i,j].sum())}
    for k in [0,1,2,5,n//2]:
        score,pairs=minimize(w,k);out['involutions'][k]={'cardPanelTouches':score,'swaps':pairs,'triggerLower':(score+1)//2}
    return out,w
def small():
    rng=random.Random(1485)
    for _ in range(24):
        n=5;rows=[[rng.randrange(n) for t in range(9)] for m in range(4)]
        for periodic in [False,True]:
            w,_=costs(rows,n,periodic)
            for c,d in itertools.product(range(n),repeat=2):
                occ=[[(t,x) for t,x in enumerate(r) if x==(d if m%2 else c)] for m,r in enumerate(rows)]
                edges=[(i,j) for i in range(4) for j in range(4) if any(((u-t-1)%n==0 if periodic else u==t+1) for t,_ in occ[i] for u,_ in occ[j])]
                brute=min(s.bit_count() for s in range(16) if all(s&((1<<i)|(1<<j)) for i,j in edges))
                assert brute==w[c][d]
            best=min(sum(w[i][p[i]] for i in range(n)) for p in itertools.permutations(range(n)) if all(p[p[i]]==i for i in range(n)) and sum(p[i]!=i for i in range(n))<=2)
            assert minimize(w,1)[0]==best
def plant(shape):
    rng=random.Random(1485);n=83
    root=list(range(n));rng.shuffle(root);perm=list(range(n))
    moved=rng.sample(range(n),10)
    for a,b in zip(moved[::2],moved[1::2]):perm[a],perm[b]=b,a
    heads=list(range(0,81,2))
    rows=[];total=0
    for m,L in enumerate(shape):
        d=[perm[c] if m%2 else c for c in root];row=[]
        for t in range(L):
            h=rng.choice(heads);row.append(d[h])
            if h in [0,10,20]:
                d[3],d[9]=d[9],d[3];total+=1
            d=d[1:]+d[:1]
        rows.append(row)
    for periodic in [False,True]:
        w,_=costs(rows,n,periodic);known=sum(w[c][perm[c]] for c in range(n))
        assert known<=2*total
    return {'events':total,'knownCardPanelBound':known,'keySHA256':hashlib.sha256(repr((root,perm,heads)).encode()).hexdigest()}
if __name__=='__main__':
    small();raw=(ROOT/'data/corpus.json').read_bytes();rows=[r[1:] for r in json.loads(raw)['full'].values()]
    sample=json.loads((ROOT/'experiments/stutter_fork_joint_key.json').read_bytes())['key']['setup']
    out={'codeSHA256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'corpusSHA256':hashlib.sha256(raw).hexdigest(),'frame':'each full body raw [1,n)','smallOracles':24,'plant':plant(list(map(len,rows)))}
    for name,p in [('arbitrary',False),('period83',True)]:
        res,w=inspect(rows,83,p)
        res['previousSetup']=sum(w[c][sample[c]] for c in range(83))
        res['unmovedSetupCosts']=[w[c][c] for c in range(83)]
        renamed=[[(7*x+3)%83 for x in r] for r in rows]
        w2,_=costs(renamed,83,p);assert all(w[i][j]==w2[(7*i+3)%83][(7*j+3)%83] for i,j in itertools.product(range(83),repeat=2))
        out[name]=res
        print(name,res['separateWithinContributions'],[(k,v['cardPanelTouches']) for k,v in res['involutions'].items()],res['anyPermutation'],res['previousSetup'])
    (ROOT/'experiments/guard_crosslag_cover.json').write_text(json.dumps(out))
