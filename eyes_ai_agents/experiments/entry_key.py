from entry_slots import *
Z=Path(__file__)
def match(slots,values,blocked):
    owner={}
    def augment(h,seen):
        for x in sorted(values):
            if x in seen or h in blocked[x]:continue
            seen.add(x)
            if x not in owner or augment(owner[x],seen):
                owner[x]=h;return True
        return False
    if all(augment(h,set()) for h in sorted(slots)):return {h:x for x,h in owner.items()}
def physical(case,fire):
    ban=[[set() for x in range(83)] for j in (0,1)]
    if fire:
        for k,row in D.items():
            for i,c in enumerate(row):
                if k=='E2' and i==25:continue
                ban[int(k=='E2' and i>25)][c].add(((i-25)*50)%83)
        for l in ban:
            for c in range(83):
                if c!=69:l[c].add(0)
    def finish(path,m):
        pair=[{h:c for z in path for h,c in z[j].items()} for j in (0,1)]
        if fire:pair[0][0]=pair[1][0]=69
        for j,r in enumerate(pair):
            for h,c in list(r.items()):
                if m>>h&1:continue
                if h in ban[1-j][c]:return
                pair[1-j][h]=c
        empty=set(range(83))-set(pair[0])-set(pair[1])
        spare=set(range(83))-set(pair[0].values())-set(pair[1].values())
        if len(spare)<len(empty):return
        b=match(empty,spare,[x|y for x,y in zip(*ban)])
        if b is None:return
        for j,r in enumerate(pair):
            r.update(b)
            fill=match(set(range(83))-set(r),set(range(83))-set(r.values()),ban[j])
            if fill is None:return
            r.update(fill)
        wheels=[[r[i] for i in range(83)] for r in pair]
        assert sum(a!=b for a,b in zip(*wheels))==14
        assert all(sorted(w)==list(range(83)) for w in wheels)
        assert all(len({(wheels[j%2].index(c)-off[j])%83 for j,c in enumerate(data[i])})==1 for i in cols)
        return wheels
    return run(case,tables(case,ban if fire else None),14,ban if fire else None,finish)
def replay(wheels):
    A,B=wheels
    trigger=(-25*50)%83
    ordinary=[(i+50)%83 for i in range(83)]
    special=[(A.index(B[(i+26*50)%83])-25*50)%83 for i in range(83)]
    assert sum(i!=j for i,j in zip(ordinary,special))==14
    hits=[];heads={}
    for k,row in D.items():
        state=A[:]
        for i,c in enumerate(row):
            h=heads[k,i]=state.index(c)
            if h==trigger:hits.append([k,i])
            state=[state[x] for x in (special if h==trigger else ordinary)]
            assert state==[(B if k=='E2' and i>=25 else A)[(x+50*(i+1))%83] for x in range(83)]
    assert hits==[['E2',25]]
    assert all(len({heads[u] for u in cells[i]})==1 for i in cols)
    return dict(trigger=trigger,ordinary=ordinary,special=special,hits=hits,width=len(set(heads.values())),ties=[(u,v) for u,v,d in fixed if heads[u]==heads[v]])
if __name__=='__main__':
    cs=list(cases(data))
    for case in cs:
        if not run(case,tables(case),14):continue
        z=physical(case,True)
        print(case[0],bool(z),flush=True)
        if z:print(replay(z)['width'])
