from branch_phase import *
from hold_class import tokens
import random,time
from ortools.sat.python import cp_model as cp
file=Path(__file__)
ties=weak(D)
assert len(ties)==60
def plant(seed,steps):
    rng=random.Random(seed)
    deck=rng.sample(range(83),83)
    heads=[0]+rng.sample(range(1,82),36)
    kind={h:int(i>=19) for i,h in enumerate(heads)}
    parent={}
    def root(x):
        if x not in parent:parent[x]=x
        if parent[x]!=x:parent[x]=root(parent[x])
        return parent[x]
    def join(a,b):parent[root(b)]=root(a)
    for a,b in ties:join(a,b)
    for k,r in D.items():
        for i in range(1,len(r)):
            for l in D:
                if r[1:i+1]==D[l][1:i+1]:join((k,i),(l,i))
    tape={};classes={};rows={}
    for k,r in D.items():
        d=deck[:];out=[None];phase=0
        for t in range(1,len(r)):
            h=classes.setdefault(root((k,t)),0 if t==1 else rng.choice(heads))
            tape[k,t]=h
            p=(h+phase)%82
            out.append(d[p]);d[p],d[82]=d[82],d[p]
            phase=(phase+steps[kind[h]])%82
        rows[k]=out
    assert len(set(tape.values()))==37
    return rows,(deck,kind,steps,tape)
def replay(rows,key):
    deck,kind,steps,tape=key
    assert sorted(deck)==list(range(83)) and len(kind)<=37
    assert all(tape[a]==tape[b]for a,b in ties)
    for k,r in rows.items():
        d=deck[:];phase=0
        for t in range(1,len(r)):
            h=tape[k,t];p=(h+phase)%82
            assert d[p]==r[t]
            d[p],d[82]=d[82],d[p]
            phase=(phase+steps[kind[h]])%82
def solve(seed,mode,seconds):
    steps=(2,3)if seed==22471 else (17,18)
    rows,key=plant(seed,steps);replay(rows,key)
    deck,kind,steps,tape=key
    m=cp.CpModel();b=m.new_bool_var
    slot=lambda:m.new_int_var(0,81,'')
    first=rows['E1'][1]
    # positions of the 82 named cards directly after processing cell 1
    X={c:slot()for c in range(83) if c!=first}
    m.add_all_different(list(X.values()))
    enabled=[b('')for _ in range(82)]
    bit=[b('')for _ in range(82)]
    m.add(sum(enabled)==37);m.add(enabled[0]==1)
    for a,z in zip(enabled,bit):m.add(z<=a)
    m.add(sum(bit)>=1);m.add(sum(bit)<=36)
    s0,s1=slot(),slot();m.add(s0!=s1)
    if mode!='blind':
        m.add(s0==steps[0]);m.add(s1==steps[1]);m.add(X[deck[82]]==0)
    if mode in ('deck','pinned'):
        for i,c in enumerate(deck[:82]):m.add(X[deck[82] if i==0 else c]==i)
    if mode=='table' or mode=='pinned':
        for i in range(82):
            m.add(enabled[i]==int(i in kind));m.add(bit[i]==kind.get(i,0))
    tree={};Y={};C0={}
    for k,r in rows.items():
        assert r[1]==first
        tok=tokens(r[2:],first)
        phase=0
        for t in range(1,len(r)):
            path=tuple(r[1:t+1])
            if path not in tree:
                h=slot();z=b('');w=slot()
                if t==1:m.add(h==0)
                else:m.add(h+phase==X[tok[t-2]]+82*b(''))
                m.add_element(h,enabled,1);m.add_element(h,bit,z)
                carry=b('')
                m.add(w+82*carry==phase+s0).only_enforce_if(~z)
                m.add(w+82*carry==phase+s1).only_enforce_if(z)
                tree[path]=(h,z,w)
            Y[k,t],C0[k,t],phase=tree[path]
            if mode=='pinned':m.add(Y[k,t]==tape[k,t])
            if mode=='schedule':m.add(C0[k,t]==kind[tape[k,t]])
    for a,c in ties:
        m.add(Y[a]==Y[c]);m.add(C0[a]==C0[c])
    solver=cp.CpSolver();p=solver.parameters
    p.num_search_workers=6;p.max_time_in_seconds=seconds;p.cp_model_presolve=False
    p.random_seed=seed
    q=solver.solve(m)
    out=dict(seed=seed,mode=mode,status=solver.status_name(q),wall=solver.wall_time,branches=solver.num_branches,conflicts=solver.num_conflicts,deck_sha=hashlib.sha256(bytes(deck)).hexdigest())
    if q in (cp.FEASIBLE,cp.OPTIMAL):
        v=solver.value;d=[None]*83
        for c,x in X.items():d[v(x)]=c
        d[82],d[0]=d[0],first
        result=(d,{i:v(z)for i,z in enumerate(bit)if v(enabled[i])},(v(s0),v(s1)),{a:v(x)for a,x in Y.items()})
        replay(rows,result)
        out.update(replay=True,correct_inputs=sum(tape[a]==x for a,x in result[3].items()),true_deck=d==deck)
    print(out,flush=True)
    file.with_name('hold2_%s_%s.json'%(seed,mode)).write_text(json.dumps(out))
    return out
if __name__=='__main__':
    import sys
    for mode in sys.argv[2:]:solve(int(sys.argv[1]),mode,35)
