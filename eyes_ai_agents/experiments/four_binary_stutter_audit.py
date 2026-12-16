from four_binary_stutter import *
import random
P=Path(__file__)
def independent(rows,taped,shared,ev,end):
    # Keep explicit domains on rank variables; a shuffle edge acts on a card's old and new rank.
    dom={};maps=[];known=set(taped.values())
    def place(node,s):
        dom[node]=dom.get(node,full)&s
    def var(seq):
        for x in seq:dom[x]=full.copy()
    full=set(range(83));var([('p',i) for i in full])
    for h in known:dom['p',h].discard(0)
    possible={i for i in full if i in known or (i-1 not in known and (i+1)%83 not in known)}
    tables={0}
    for k in ('W1','E2','E1'):
        s=0;lo=25
        for t in range(25,end if k=='E1' else len(rows[k])):
            if k!='E1':hs={taped[k,t]}
            elif t in ev:hs={0}
            elif t in shared:hs={taped['W1',t]}
            else:hs=possible-{0}
            place((s,rows[k][t]),{(h+t-lo)%83 for h in hs})
            if hs=={0}:
                maps.append((s,(k,t),t-lo))
                s=k,t;lo=t+1;tables.add(s)
    for s in tables:
        for c in full:dom.setdefault((s,c),full.copy())
    while True:
        n=sum(map(len,dom.values()))
        for s in list(tables)+['p']:
            fixed={};inverse=[[] for i in full]
            for i in full:
                a=dom[s,i]
                if not a:return False
                if len(a)==1:
                    x=next(iter(a))
                    if x in fixed:return False
                    fixed[x]=i
                for x in a:inverse[x].append(i)
            for x,ls in enumerate(inverse):
                if not ls:return False
                if len(ls)==1:dom[s,ls[0]]&={x}
            for i in full:
                if len(dom[s,i])>1:dom[s,i].difference_update(fixed)
        for u,v,dt in maps:
            supports=[set() for i in full]
            for c in full:
                old={(i-dt)%83 for i in dom[u,c]}
                ok=set();post=set()
                for b in dom[v,c]:
                    candidates=old&dom['p',b]
                    if candidates:
                        ok.update(candidates);post.add(b);supports[b].update(candidates)
                if not ok:return False
                dom[u,c]={(i+dt)%83 for i in ok}
                dom[v,c]=post
            for b in full:dom['p',b]&=supports[b]
        if sum(map(len,dom.values()))==n:return True
def controls():
    rng=random.Random(2113)
    for _ in range(8):
        root=rng.sample(range(83),83)
        rule=rng.sample(range(83),83)
        while rule.index(0) in H:rng.shuffle(rule)
        rows={}
        ev={26,27,30}
        for k in ['E1','W1','E2']:
            z=root;rows[k]=[0]*25
            for t in range(25,34 if k=='E1' else len(data[k])):
                if k!='E1':h=heads[k,t]
                elif 29<=t<=32:h=heads['W1',t]
                else:h=0 if t in ev else rng.choice(sorted(H-{0}))
                rows[k].append(z[h]);z=[z[a] for a in rule] if not h else z[1:]+z[:1]
        assert partial(rows,heads,set(range(29,33)),ev,34)
        assert independent(rows,heads,set(range(29,33)),ev,34)
def main():
    controls()
    r,p=propagate(data,heads)
    assert (r[69],r[40],r[63],p[4],p[74])==(0,33,47,0,2)
    assert 43 in H and 73 in H
    paths=[]
    for end in (29,31,33,34):
        keep=[]
        for mask in product((0,1),repeat=2+(end==34)):
            ev={26}|({30} if end>=31 else set())|{t for t,m in zip([27,28,33],mask) if m}
            shared=set(range(29,min(end,33)))
            hit=partial(data,heads,shared,ev,end)
            assert independent(data,heads,shared,ev,end)==hit
            if hit:keep.append(sorted(ev))
        print(end,keep,flush=True)
        paths.append([end,keep])
    variants={}
    assert [heads['W1',i] for i in range(29,33)]==[70,0,54,31]
    for label,shared in [('classes_only',set()),('same_last_three',{30,31,32}),('same_first',{29})]:
        keep=[]
        for bits in product((0,1),repeat=3):
            ev={26,30}|{t for t,b in zip([27,28,33],bits) if b}
            hit=partial(data,heads,shared,ev,34)
            assert independent(data,heads,shared,ev,34)==hit
            if hit:keep.append(sorted(ev))
        variants[label]=keep
    assert variants['classes_only']==variants['same_last_three']==[[26,30],[26,30,33]]
    assert not variants['same_first']
    paths.append(['same classes 29..32, end 34',variants])
    maskrows=data|{'E1':data['E1'][:]}
    possible=[]
    for c in range(83):
        maskrows['E1'][33]=c
        if any(partial(maskrows,heads,set(range(29,33)),ev,34) for ev in ({26,27,30},{26,27,30,33})):possible.append(c)
    assert set(range(83))-set(possible)=={0,21,40}
    files=[P,src,keyfile]+[P.with_name('four_binary_'+s+'.py') for s in ('feed','domains','e1','stutter')]+[P.with_name('four_binary_e1.json')]
    P.with_suffix('.json').write_text(json.dumps(dict(paths=paths,allowed_relaxation=possible,raw25rank=r,partial_shuffle=p,controls=8,seed=2113,key_hash=sha256(json.dumps(v,sort_keys=True).encode()).hexdigest(),coordinates='raw zero-based header-inclusive common at 25. end exclusive',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))
if __name__=='__main__':main()
