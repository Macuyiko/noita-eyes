from branch_min import *
import collections,random
Z=Path(__file__)
def sha(obj):return hashlib.sha256(json.dumps(obj,sort_keys=True).encode()).hexdigest()
def decode(r,d):
    A,H,*loc=r
    assert len(loc)==9 and all(sorted(p)==list(range(83))for p in loc+[A])
    def at(k,t):
        x=loc[names.index(k)]
        for _ in range(t):x=[A[j]for j in x]
        return x
    moves={i:A for i,v in enumerate(H)if v==1}
    for child,(k,t,l) in zip(names[1:],events[1:]):
        before,after=at(k,t),at(child,t+1)
        h=before[d[l][t]]
        assert H[h]==2 and h not in moves
        moves[h]=[after[before.index(i)]for i in range(83)]
    assert len(moves)==37 and all(sorted(p)==list(range(83)) and p[h]not in moves for h,p in moves.items())
    start=at('W4',1)
    tape={};ex={}
    for k,v in d.items():
        state=start[:];tape[k]=[];ex[k]=[]
        for t,c in enumerate(v[1:],1):
            h=state[c];tape[k].append(h)
            if moves[h]!=A:ex[k].append(t)
            state=[moves[h][x]for x in state]
    key=dict(deck=[start.index(i)for i in range(83)],actions={str(i):p for i,p in moves.items()},ordinary=A)
    assert sum(map(len,ex.values()))==10
    return dict(key=key,digest=sha(key),inputs=tape,exceptions=ex)
def replay(x,d):
    key=x['key'];moves={int(k):p for k,p in key['actions'].items()}
    assert x['digest']==sha(key) and sorted(key['deck'])==list(range(83))
    for h,p in moves.items():
        assert sorted(p)==list(range(83)) and all(p[h]!=g for g in moves)
    for k,v in d.items():
        deck=key['deck'][:];out=[]
        for h in x['inputs'][k]:
            out.append(deck[h]);nxt=[None]*83
            for i,c in enumerate(deck):nxt[moves[h][i]]=c
            deck=nxt
        assert out==v[1:]
def bounds(d):
    due={}
    for k,l in itertools.combinations(d,2):
        a,b=d[k],d[l]
        t=next(i for i in range(1,min(len(a),len(b))-1)if a[i]==b[i+1]or b[i]==a[i+1])
        due[k+'-'+l]=t
    assert d['E1'][7]==d['E3'][8]or d['E1'][8]==d['E3'][7]
    assert len({tuple(d[k][1:8])for k in ('E1','W1','E2')})==1
    assert len({tuple(d[k][1:8])for k in ('E3','E4','W4','E5')})==1
    return due
if __name__=='__main__':
    r=json.loads(P.with_suffix('.txt').read_text())
    actual=decode(r,D);replay(actual,D)
    print(actual['exceptions'],len(set(itertools.chain(*actual['inputs'].values()))),len(set(map(tuple,actual['key']['actions'].values()))))
    print(bounds(D))
    F=P.with_name('phrase_bound.json')
    ties=json.loads(F.read_text())['ties']
    def matches(x):
        return [x['inputs'][k][i-1]==x['inputs'][l][j-1] for (k,i),(l,j) in ties]
    print('ties',matches(actual))
    rng=random.Random(2221)
    controls=[]
    for trial in range(10):
        d={}
        for k,r in D.items():
            n={'E1':25,'E2':25,'W1':25,'E3':10,'W2':6,'W3':6,'E4':21,'W4':21,'E5':21}[k]+1
            q=r[n:]
            for _ in range(10000):
                rng.shuffle(q);v=r[:n]+q
                if all(a!=b for a,b in zip(v[1:],v[2:])):break
            else:raise RuntimeError()
            d[k]=v
        rr=search(d)
        result=None
        if rr:
            result=decode(rr,d);replay(result,d)
        controls.append(dict(corpus=d,sha=sha(d),fit=result))
        print(trial,bool(rr),flush=True)
    plants=[]
    for trial in range(4):
        # Swap two of the ordinary labels in a private chart after its only fork.
        k=names[trial+2];t=events[trial+2][1];d={a:b[:]for a,b in D.items()}
        tape=actual['inputs'][k][:];key=actual['key'];h=[int(j)for j,p in key['actions'].items()if p==key['ordinary']]
        for i in range(t,len(tape)):tape[i]=rng.choice(h)
        deck=key['deck'][:]
        for i,j in enumerate(tape,1):
            d[k][i]=deck[j];new=[None]*83
            for u,v in enumerate(key['actions'][str(j)]):new[v]=deck[u]
            deck=new
        rr=search(d)
        result=None
        if rr:result=decode(rr,d);replay(result,d)
        plants.append(dict(corpus=d,sha=sha(d),fit=result))
        print('plant',trial,bool(rr),flush=True)
    files=[C,P,P.with_suffix('.cpp'),P.with_suffix('.txt'),Z,F]
    Z.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest()for f in files},coordinates='raw zero-based [1,end), inputs array index t-1 for raw t',fit=actual,due=bounds(D),ties=matches(actual),controls=controls,plants=plants)))
