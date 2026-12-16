from branch_phase import *
import random
f=Path(__file__)
I=list(range(83))
key=json.loads(f.with_suffix('.json').with_name('lag_small.json').read_bytes())
def audit(key,controls=False):
    H=key['H'];O=key['ordinary'];x,y=key['override']
    rows={int(k):p for k,p in key['rows'].items()}
    assert len(set(H))==len(H)==37 and sorted(key['deck'])==I
    assert set(rows)==set(H)|{-1}
    for h,p in rows.items():
        assert sorted(p)==I and p[y if h==-1 else h]not in H
        if h in O:assert p==[(i-1)%83 for i in I]
    def decode(r):
        loc=[key['deck'].index(c)for c in I];pt=[];last=None
        for c in r:
            h=loc[c];assert h in H
            p=rows[-1 if (last,h)==(x,y)else h]
            loc=[p[i]for i in loc];last=h;pt.append(h)
        return pt
    def encode(pt):
        deck=key['deck'];tr=[];ct=[];prev=None;acts=[]
        for h in pt:
            tr.append(deck);ct.append(deck[h])
            a=-1 if prev==x and h==y else h
            acts.append(a);q=[None]*83
            for i,j in enumerate(rows[a]):q[j]=deck[i]
            deck=q;prev=h
        return ct,tr+[deck],acts
    tapes={};states={};actions={}
    for k,r in D.items():
        tape=decode(r[1:])
        c,tr,acts=encode(tape)
        assert c==r[1:]
        tapes[k]=[None]+tape
        states.update({(k,i):s for i,s in enumerate(tr,1)})
        actions.update({(k,i):a for i,a in enumerate(acts,1)})
    assert {v for v,a in actions.items()if a==-1}=={('W1',33),('E2',38)}
    for k,i,l,j,n in windows.values():assert tapes[k][i:i+n]==tapes[l][j:j+n]
    if controls:
        rng=random.Random(2232)
        for t in range(32):
            for r in D.values():
                tape=[rng.choice(H)for _ in r[1:]]
                tape[:2]=[x,y]
                ct=encode(tape)[0]
                assert decode(ct)==tape and all(a!=b for a,b in zip(ct,ct[1:]))
        print(len(set(actions.values())-{-1}),len(set(map(tuple,rows.values()))),sum(a not in O for a in actions.values()),x,y,tapes['W1'][61:64])
    return tapes,states,actions
if __name__=='__main__':audit(key,True)
def ambiguity():
    import lag_small as m
    cuts=set(map(tuple,key['cuts']))
    ch,_,piece,obs,incoming=m.makeplan(cuts)
    pt,states,acts=audit(key)
    O=set(key['ordinary']);H=set(key['H'])
    # chart-start slot of each read and each incoming guard
    used=defaultdict(lambda:defaultdict(list));locked=defaultdict(set)
    for (k,i),a in acts.items():
        j,t=piece[m.root[k,i]]
        used[j][(pt[k][i]+t)%83].append((k,i))
        if a not in O or i+1<len(pt[k]) and pt[k][i+1]==key['override'][1]:
            locked[j].add((pt[k][i]+t)%83)
        if a not in O:
            b=(k,i+1);j,t=piece[m.root[b]]
            locked[j].add((states[b].index(D[k][i])+t)%83)
    switches=[]
    for j in sorted(used):
        if j==piece[m.root['E1',1]][0]:continue
        free=set(I)-set(used[j])-locked[j]
        for x,V in used[j].items():
            if x in locked[j]:continue
            choices=free.copy()
            for v in V:
                t=piece[m.root[v]][1]
                choices&={(h+t)%83 for h in O}
            if choices:
                y=min(choices);free.remove(y)
                switches.append((j,x,y))
    def alternate(sw):
        change=[I[:]for _ in ch]
        for j,x,y in sw:change[j][x]=y;change[j][y]=x
        def deck(v):
            j,t=piece[m.root[v]]
            return [states[v][(change[j][(i+t)%83]-t)%83]for i in I]
        rows={h:[(i-1)%83 for i in I]for h in O}
        for v,a in acts.items():
            if a in O:continue
            u=deck(v);w=deck(m.step(v))
            p=[w.index(c)for c in u]
            assert rows.setdefault(a,p)==p
        alt=dict(key,rows=rows)
        t,s,a=audit(alt)
        assert all((h in O and a[v] in O)or h==a[v]for v,h in acts.items())
        diff={(k,i)for k,i in acts if t[k][i]!=pt[k][i]}
        assert diff=={v for j,x,y in sw for v in used[j][x]}
        return len(diff)
    total=alternate(switches)
    assert sum(alternate([u])for u in switches)==total
    rng=random.Random(2232)
    for _ in range(32):alternate([u for u in switches if rng.randrange(2)])
    print(len(switches),total)
    res=dict(coordinates='raw zero-based header-inclusive [1,end)',switches=switches,changed=total,
        moves=len(set(map(tuple,key['rows'].values()))),nonordinary=sum(a not in O for a in acts.values()),
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in [C,f]+[f.with_name(x)for x in ['lag_small.py','lag_small.cpp','lag_small.json','lag_pair.py','branch_phase.py','branch_min.py','rotation_common_compare.json']]})
    f.with_suffix('.json').write_text(json.dumps(res,indent=2))
if __name__=='__main__':ambiguity()
