import collections,hashlib,itertools,json,random
from fractions import Fraction
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
WINDOWS=[('E2',39,'E2',74,32),('E4',57,'E5',58,33),('E4',68,'W4',71,34)]

def projection(v,d):
    digits=[v//25,v//5%5,v%5];kept=[x for i,x in enumerate(digits) if i!=d]
    return 5*kept[0]+kept[1]

def matching(M):
    n=len(M);a=[[-v for v in row] for row in M]
    u=[0]*(n+1);v=[0]*(n+1);p=[0]*(n+1);way=[0]*(n+1)
    for i in range(1,n+1):
        p[0]=i;j0=0;dist=[10**9]*(n+1);used=[False]*(n+1)
        while True:
            used[j0]=True;i0=p[j0];delta=10**9;j1=0
            for j in range(1,n+1):
                if not used[j]:
                    cur=a[i0-1][j-1]-u[i0]-v[j]
                    if cur<dist[j]:dist[j]=cur;way[j]=j0
                    if dist[j]<delta:delta=dist[j];j1=j
            for j in range(n+1):
                if used[j]:u[p[j]]+=delta;v[j]-=delta
                else:dist[j]-=delta
            j0=j1
            if p[j0]==0:break
        while True:
            j1=way[j0];p[j0]=p[j1];j0=j1
            if j0==0:break
    assignment=[0]*n
    for j in range(1,n+1):assignment[p[j]-1]=j-1
    coverage=sum(M[i][assignment[i]] for i in range(n))
    return dict(coverage=coverage,assignment=assignment,u=u[1:],v=v[1:])

def compare(a,b,d):
    M=[[0]*25 for _ in range(25)]
    for x,y in zip(a,b):M[projection(x,d)][projection(y,d)]+=1
    cert=matching(M);cert.update(length=len(a),matrix=M)
    return cert

def fixtures():
    rng=random.Random(304101);tiny=[]
    for n in range(1,6):
        for _ in range(20):
            M=[[rng.randrange(8) for _ in range(n)] for _ in range(n)];got=matching(M)
            oracle=max(sum(M[i][q[i]] for i in range(n)) for q in itertools.permutations(range(n)))
            assert got['coverage']==oracle;tiny.append(dict(matrix=M,certificate=got))
    plants=[]
    for d in range(3):
        groups=collections.defaultdict(list)
        for value in range(83):groups[projection(value,d)].append(value)
        sizes=collections.defaultdict(list)
        for group,values in groups.items():sizes[len(values)].append(group)
        g={}
        for bucket in sizes.values():
            targets=list(bucket);rng.shuffle(targets);g.update(zip(bucket,targets))
        q=[0]*83
        for group,values in groups.items():
            targets=list(groups[g[group]]);rng.shuffle(targets)
            for value,target in zip(values,targets):q[value]=target
        assert sorted(q)==list(range(83))
        a=list(range(83))+list(range(16));b=[q[x] for x in a];positive=compare(a,b,d)
        assert positive['coverage']==99 and all(positive['assignment'][key]==val for key,val in g.items())
        bad=list(b);bad[0]=next(v for v in range(83) if projection(v,d)!=projection(b[0],d));negative=compare(a,bad,d);assert negative['coverage']<99
        plants.append(dict(drop=d,a=a,b=b,damaged=bad,raw_key=q,raw_key_sha256=sha(dump(q)),input_sha256=sha(dump([a,b])),expected_projected_key=g,positive=positive,negative=negative))
    return dict(tiny=tiny,plants=plants)

def fraction(pair):return Fraction(pair[0],pair[1])
def summary(certificates):
    minima=[min(Fraction(c['coverage'],c['length']) for c in row) for row in certificates]
    return dict(minima=[[x.numerator,x.denominator] for x in minima],best=[max(minima).numerator,max(minima).denominator])

def main():
    tests=fixtures();raw=(ROOT/'data/corpus.json').read_bytes();rows=json.loads(raw)['full'];assert sha(raw)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sum(map(len,rows.values()))==1036
    for na,a,nb,b,n in WINDOWS:
        left=rows[na][a:a+n];right=rows[nb][b:b+n];f={};g={}
        for x,y in zip(left,right):assert f.setdefault(x,y)==y and g.setdefault(y,x)==x
    rng=random.Random(304001);cases=[]
    for i in range(513):
        q=list(range(83))
        if i:rng.shuffle(q)
        data={name:[q[v] for v in row] for name,row in rows.items()}
        certificates=[[compare(data[na][a:a+n],data[nb][b:b+n],d) for na,a,nb,b,n in WINDOWS] for d in range(3)]
        cases.append(dict(index=i,permutation=q,key_sha256=sha(dump(q)),input_sha256=sha(dump(data)),certificates=certificates,summary=summary(certificates)))
    actual=cases[0]['summary'];counts={}
    for name,score in [('drop_first',fraction(actual['minima'][0])),('best_drop',fraction(actual['best']))]:
        values=[fraction(c['summary']['minima'][0] if name=='drop_first' else c['summary']['best']) for c in cases[1:]]
        counts[name]=dict(lower=sum(v<score for v in values),equal=sum(v==score for v in values),higher=sum(v>score for v in values))
    out=dict(corpus_sha256=sha(raw),code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),windows=WINDOWS,fixtures=tests,cases=cases,control_comparison=counts)
    (P/'result.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
    print(json.dumps(dict(actual_coverages=[[c['coverage'] for c in row] for row in cases[0]['certificates']],lengths=[32,33,34],summary=actual,control_comparison=counts,matching_fits=4617)))
if __name__=='__main__':main()
