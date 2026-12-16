import hashlib,itertools,json,math,random
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def weights(rows,n):
    histories=[]
    for row in rows:
        counts=[0]*n;history=[counts[:]]
        for value in row:counts[value]+=1;history.append(counts[:])
        histories.append(history)
    return [[0 if a==b else 1+max(max(step[b]-step[a] for step in history) for history in histories) for b in range(n)] for a in range(n)]
def hungarian(matrix):
    n=len(matrix);u=[0]*(n+1);v=[0]*(n+1);p=[0]*(n+1);way=[0]*(n+1)
    for i in range(1,n+1):
        p[0]=i;j0=0;minv=[10**12]*(n+1);used=[False]*(n+1)
        while True:
            used[j0]=True;i0=p[j0];delta=10**12;j1=0
            for j in range(1,n+1):
                if not used[j]:
                    cur=matrix[i0-1][j-1]-u[i0]-v[j]
                    if cur<minv[j]:minv[j]=cur;way[j]=j0
                    if minv[j]<delta:delta=minv[j];j1=j
            for j in range(n+1):
                if used[j]:u[p[j]]+=delta;v[j]-=delta
                else:minv[j]-=delta
            j0=j1
            if p[j0]==0:break
        while True:
            j1=way[j0];p[j0]=p[j1];j0=j1
            if j0==0:break
    assignment=[None]*n
    for j in range(1,n+1):assignment[p[j]-1]=j-1
    cost=sum(matrix[i][assignment[i]] for i in range(n))
    assert cost==sum(u[1:])+sum(v[1:])
    assert all(u[i+1]+v[j+1]<=matrix[i][j] for i in range(n) for j in range(n))
    return dict(cost=cost,assignment=assignment,u=u[1:],v=v[1:])
def sweep(w):
    n=len(w);records=[]
    for lam in range(n+1):
        m=[[lam if a==b else w[a][b] for b in range(n)] for a in range(n)]
        records.append(dict(lam=lam,**hungarian(m)))
    bound=max(math.ceil((row['cost']-n)/row['lam']) for row in records if row['lam'])
    return dict(weights=w,certificates=records,support_lower_bound=bound,excluded_caps=[cap for cap in [26,37,41] if bound>cap])
def encode(inputs,initial):
    circle=initial[:];out=[]
    for p in inputs:
        i=circle.index(p);j=(i+1)%len(circle);out.append(circle[j]);circle[i],circle[j]=circle[j],circle[i]
    return out
def gap_check(rows,initial,S):
    n=len(initial);holes=[x for x in initial if x not in S];w=weights(rows,n);gaps=[]
    for i,a in enumerate(holes):
        b=holes[(i+1)%len(holes)];d=(initial.index(b)-initial.index(a))%n or n
        assert d>=w[a][b];gaps.append(d)
    assert sum(gaps)==n
    return gaps
def main():
    tiny=0
    for n in [3,4]:
        for tail in itertools.permutations(range(1,n)):
            initial=[0,*tail]
            for size in [1,2]:
                for S in itertools.combinations(range(n),size):
                    for word in itertools.product(S,repeat=4):
                        raw=encode(word,initial);gap_check([raw],initial,set(S));w=weights([raw],n)
                        for lam in range(n+1):
                            m=[[lam if a==b else w[a][b] for b in range(n)] for a in range(n)];res=hungarian(m)
                            brute=min(sum(m[i][perm[i]] for i in range(n)) for perm in itertools.permutations(range(n)))
                            assert res['cost']==brute and res['cost']<=n+lam*size
                        tiny+=1
    cp=R/'data/corpus.json';assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    c=json.loads(cp.read_text())['full'];assert sum(map(len,c.values()))==1036
    rng=random.Random(255001);plants=[]
    for h in [0,1]:
        initial=list(range(83));rng.shuffle(initial);S=sorted(rng.sample(range(83),26));raw={};inputs={}
        for name,row in c.items():
            word=[rng.choice(S) for _ in range(len(row)-h)];inputs[name]=word;raw[name]=([rng.randrange(83)] if h else [])+encode(word,initial)
        train=[a[h:2*len(a)//3] for a in raw.values()];gaps=gap_check(train,initial,set(S));fit=sweep(weights(train,83));assert fit['support_lower_bound']<=26
        plants.append(dict(h=h,initial=initial,S=S,inputs=inputs,raw=raw,gaps=gaps,fit=fit))
    controlpath=P.parent/'omission_actual/inputs.json';control=json.loads(controlpath.read_text())['control']['rows']
    actual=[];controls=[]
    for h in [0,1]:
        rows=[a[h:2*len(a)//3] for a in c.values()];assert sum(map(len,rows))==(688 if h==0 else 679)
        actual.append(dict(h=h,train_cells=sum(map(len,rows)),prefix_alphabet=len(set(itertools.chain.from_iterable(rows))),fit=sweep(weights(rows,83))))
        other=[a[h:2*len(a)//3] for a in control];controls.append(dict(h=h,fit=sweep(weights(other,83))))
    result=dict(corpus_sha256=sha(cp),control_sha256=sha(controlpath),code_sha256=sha(Path(__file__)),plan_sha256=sha(P/'PLAN.md'),tiny_cases=tiny,plants=plants,actual=actual,controls=controls)
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(tiny=tiny,plants=[p['fit']['support_lower_bound'] for p in plants],actual=[dict(h=x['h'],lower_bound=x['fit']['support_lower_bound'],excluded=x['fit']['excluded_caps']) for x in actual],control=[x['fit']['support_lower_bound'] for x in controls])))
if __name__=='__main__':main()
