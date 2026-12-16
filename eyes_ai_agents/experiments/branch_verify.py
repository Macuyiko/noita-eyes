from branch_proof import *
from branch_check import bounds
from collections import Counter
Y=Path(__file__)
def schedules():
    # Up to three events after the common opening. Earlier events counted separately.
    tri=['W1','E1','E2']
    fixed=weak(D)
    def hit(e,k,a,b):return any((k,t)in e for t in range(a,b))
    pairs=[(k,l,next(t for t in range(25,min(len(D[k]),len(D[l]))-1)if D[k][t]==D[l][t+1]or D[l][t]==D[k][t+1])) for k,l in itertools.combinations(tri,2)]
    domain=[(k,i) for k in tri for i in range(25,len(D[k]))]
    for k in ('W1','E2'):
        for t in range(25,28):
            for i in itertools.chain(range(60,69),range(90,99)):
                for last in [None]+domain:
                    e=frozenset({(k,t),('W1',i)}|({last} if last else set()))
                    if not all(any((a,j)in e or (b,j)in e for j in range(25,d+1))for a,b,d in pairs):continue
                    if any((u in e)!=(v in e)for u,v in fixed):continue
                    if not (hit(e,'W1',55,69)or hit(e,'W1',85,99)):continue
                    if not (hit(e,'W1',25,42)or hit(e,'E1',25,98)or hit(e,'E2',47,103)):continue
                    yield e
if __name__=='__main__':
    ss=set(schedules())
    print(len(ss),Counter(map(len,ss)))
    flanks=[(('W1',i),('W1',i+30))for i in range(34,39)]+[(('W1',i),('W1',i+30))for i in range(60,64)]+[(('W1',i),('E2',i+5)) for i in range(30,34)]
    def ok(e,ties):
        if any((a in e)!=(b in e) for a,b in ties):return False
        for i in range(30,38):
            if (('W1',i),('W1',i+30)) in ties:continue
            if ('W1',i) in e or ('W1',i+30) in e:return True
        return (('W1',38),('W1',68)) not in ties
    a=[e for e in ss if ok(e,flanks)]
    print(len(a),a[:3])
    old=weak(D)
    add=[x for x in flanks if x not in old]

    # Only coordinates on these optional ties and their underlying A moves matter.
    rel={u for t in flanks for u in t}
    patterns={frozenset(e&rel) for e in ss}
    print(len(patterns))
    for n in range(len(add)+1):
        solutions=[v for v in itertools.combinations(add,n)if not any(ok(e,old+list(v))for e in patterns)]
        if solutions:break
    print(n,len(solutions),solutions[:1])
    key=json.loads(F.with_suffix('.json').read_text())
    e=check(key)
    due=bounds(D)
    assert due['W1-E2']==27 and due['E1-W1']==66 and due['E1-E2']==71
    assert (('W1',59),('W1',89)) in old and (('W1',42),('E2',47)) in old
    for k,i,j in [('W1',59,68),('W1',89,99),('W1',54,68),('W1',84,99),('E1',42,98),('E2',47,102)]:assert D[k][i]==D[k][j]
    assert D['W1'][42]==D['E1'][42] and D['W1'][30]==D['W1'][38]
    assert all(len(x)==3 for x in ss)
    assert not a and n==10
    assert frozenset((k,i)for k in ('E1','W1','E2')for i in e[k]if i>=25) in ss
    check_timing={}
    for t,u in itertools.product(range(60,67),range(25,28)):
        impossible=[v for v in query(t,u) if not v[2]]
        assert impossible
        check_timing[str((t,u))]=impossible
    # Positive phase controls. Generate tied inputs at the original 60 sites,
    # and identical ordinary rows after separate first changes.
    rng=random.Random(2223)
    for trial in range(24):
        root=rng.sample(range(83),83)
        group={(k,t):{(k,t)}for k,r in D.items()for t in range(1,len(r))}
        for x,y in old:
            g=group[x]|group[y]
            for z in g:group[z]=g
        label={min(g):rng.randrange(83)for g in group.values()}
        data={};ev={'W1':60,'E2':25}
        for k,r in D.items():
            state=root[:];data[k]=[0]
            for t in range(1,len(r)):
                data[k].append(state[(76 if k=="W1" else 78) if ev.get(k)==t else 2*(label[min(group[k,t])]%37)])
                if ev.get(k)==t:
                    while True:
                        state=rng.sample(range(83),83)
                        if state.index(data[k][-1]) not in set(range(0,74,2))|{76,78}:break
                else:state=state[1:]+state[:1]
        assert all(g for _,_,g in parts(data,{k:8 for k in ('W1','E1','E2')},ev,old))
    more=[]
    for k,i,l,j,m in windows.values():
        for z in range(m):
            pair=((k,i+z),(l,j+z))
            if pair not in old:more.append((pair,key['inputs'][k][i+z-1]==key['inputs'][l][j+z-1]))
    print(len(more),[p for p,flag in more if flag])
    files=[Y,F,F.with_suffix('.json'),Z,P,P.with_suffix('.cpp'),C,Y.with_name('branch_check.py'),Y.with_name('branch_min.py')]
    Y.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest()for f in files},coordinates='zero-based raw [1,end)',ties=old,extras=more,events=e,due=due,impossible=check_timing,retained=len(ss),added=add)))
