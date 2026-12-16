from phrase_fold import *
from ortools.sat.python import cp_model
from collections import Counter
F=Path(__file__)
K=('W1','E1','E2')
def plans():
    for x,z,y in itertools.product((0,26),(0,26,27),(0,26,27)):
        if x==z or x==y or (y==z!=0):continue
        yield x,z,y
def fit(plan):
    m=cp_model.CpModel()
    def perm(name):
        a=[m.new_int_var(0,82,f'{name}{i}') for i in range(83)]
        m.add_all_different(a)
        return a
    root=perm('r');B=perm('b')
    H=[m.new_bool_var(f'h{i}')for i in range(83)]
    m.add(sum(H)==37);m.add(H[0]==1)
    for i in range(1,83):m.add(H[i]+H[(i+1)%83]<=1)
    m.add_element(B[0],H,0)
    # Construct entry before 24 from freely chosen state just before raw 25.
    m.add(root[1]==B[0])
    heads={}
    for k,j in zip(K,plan):
        for i in range(25,35):
            c=D[k][i];h=m.new_int_var(0,82,f'{k}{i}')
            heads[k,i]=h
            events=[x for x in (j,34 if k=='E2' else 29) if x]
            if i in events:m.add(h==0)
            else:m.add(h!=0);m.add_element(h,H,1)
            base=root[c];start=25
            for event in events:
                if i<=event:break
                a=m.new_int_var(0,82,'pre');b=m.new_int_var(0,82,'post')
                m.add_modulo_equality(a,base+event-start,83)
                m.add_element(a,B,b)
                start=event+1;base=b
            m.add_modulo_equality(h,base+i-start,83)
    if plan[1]==27:
        m.add(heads['E1',28]==heads['W1' if plan[0]==26 else 'E2',25])
    for t in range(29,35):m.add(heads['W1',t]==heads['E1',t])
    sol=cp_model.CpSolver();sol.parameters.num_search_workers=8;sol.parameters.max_time_in_seconds=20
    status=sol.solve(m)
    print(plan,sol.status_name(status),sol.num_branches,flush=True)
    if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):return
    b=[sol.value(v)for v in B];r=[sol.value(v)for v in root]
    return dict(deck=[r.index(i)for i in b],B=b,H=[i for i in range(83)if sol.value(H[i])])
def replay(plan,key):
    b=key['B'];h=key['H']
    assert len(set(h))==37 and 0 in h and b[0]not in h and all((x+1)%83 not in h for x in h if x)
    assert sorted(key['deck'])==sorted(b)==list(range(83))
    dec={}
    for k,j in zip(K,plan):
        d=key['deck'][:]
        for i in range(24,35):
            x=d.index(D[k][i]);dec[k,i]=x
            assert x in h and (x==0)==(i in (24,j,34 if k=='E2' else 29))
            if x:d=d[-1:]+d[:-1]
            else:d=[d[b.index(t)]for t in range(83)]
    if plan[1]==27:assert dec['E1',28]==dec['W1' if plan[0]==26 else 'E2',25]
    assert all(dec['W1',i]==dec['E1',i]for i in range(29,35))
if __name__=='__main__':
    out=[]
    for p in plans():
        o=fit(p)
        if o:replay(p,o);out.append([p,o,hashlib.sha256(json.dumps(o,sort_keys=True).encode()).hexdigest()])
    F.with_suffix('.json').write_text(json.dumps(dict(keys=out,coordinates='raw zero-based [24,35), W1 E1 E2',hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest()for v in (C,F,F.with_name('phrase_fold.py'))})))
