"""Construct a fixed two-row key attaining the rank-tight E1/W1 stutter."""
import hashlib
import itertools
import json
import random
from pathlib import Path
from stutter_rank import rank, ROOT


def paths(a,b,n,k):
    # At rank=2k, all k read differences and k transpositions are independent
    # graph edges. Their graph has the same components as the observed pairs.
    # Thus even an unobserved transposition must lie inside one component.
    assert rank(a,b)==2*k
    groups=[{i} for i in range(n)]
    for x,y in zip(a,b):
        joined=groups[x]|groups[y]
        for z in joined:
            groups[z]=joined
    possible=[(x,y) for x in range(n) for y in sorted(groups[x]) if y>x]
    def visit(t,perm,trail):
        while t<len(a) and perm[a[t]]==b[t]:
            t+=1
        if t==len(a):
            if len(trail)==k:
                yield trail
            return
        if len(trail)==k:
            return
        for x,y in possible:
            next_perm=[y if v==x else x if v==y else v for v in perm]
            if rank([next_perm[z] for z in a[t+1:]],b[t+1:])<=2*(k-len(trail)-1):
                yield from visit(t+1,next_perm,trail+[(t,x,y)])
    yield from visit(0,list(range(n)),[])


def symbolic(length,d,trail,side,n):
    state=list(range(n))
    forks={t:(x,y,j) for j,(t,x,y) in enumerate(trail)}
    pins=[]
    rows=[]
    for t in range(length):
        rows.append(state.copy())
        if t in forks:
            x,y,j=forks[t]
            pins.append((state[0],state[d],x,y))
            if side>>j&1:
                state[0],state[d]=state[d],state[0]
        state=state[1:]+state[:1]
    return rows,pins


def placements(pins):
    for orientation in itertools.product((False,True),repeat=len(pins)):
        p={}
        for (u,v,x,y),flip in zip(pins,orientation):
            if flip:
                x,y=y,x
            if p.get(u,x)!=x or p.get(v,y)!=y:
                break
            p[u],p[v]=x,y
        else:
            if len(set(p.values()))==len(p):
                yield p


def decode(row,deck,d,special):
    state=deck.copy()
    out=[]
    for c in row:
        h=state.index(c)
        out.append(h)
        if h in special:
            state[0],state[d]=state[d],state[0]
        state=state[1:]+state[:1]
    return out


def encrypt(heads,deck,d,special):
    state=deck.copy()
    out=[]
    for h in heads:
        out.append(state[h])
        if h in special:
            state[0],state[d]=state[d],state[0]
        state=state[1:]+state[:1]
    return out


def search(a,b,trails):
    n=83
    rng=random.Random(1372)
    attempts=0
    for trail in trails:
        forks={t:j for j,(t,x,y) in enumerate(trail)}
        for d in range(1,n):
            for side in range(1<<len(trail)):
                right,pins=symbolic(len(a),d,trail,side,n)
                for placement in placements(pins):
                    left,_=symbolic(len(a),d,trail,side^((1<<len(trail))-1),n)
                    for _ in range(16):
                        attempts+=1
                        rest=sorted(set(range(n))-set(placement.values()))
                        rng.shuffle(rest)
                        deck=[placement[i] if i in placement else rest.pop() for i in range(n)]
                        inv={c:i for i,c in enumerate(deck)}
                        zero=set()
                        one=set()
                        for t,(v,w) in enumerate(zip(a,b)):
                            hl=left[t].index(inv[v])
                            hr=right[t].index(inv[w])
                            if t not in forks:
                                assert hl==hr
                                zero.add(hl)
                            else:
                                assert hl!=hr
                                if side>>forks[t]&1:
                                    zero.add(hl)
                                    one.add(hr)
                                else:
                                    zero.add(hr)
                                    one.add(hl)
                        if one.isdisjoint(zero):
                            ha=decode(a,deck,d,one)
                            hb=decode(b,deck,d,one)
                            assert [i for i,(h,g) in enumerate(zip(ha,hb)) if h!=g]==sorted(forks)
                            assert encrypt(ha,deck,d,one)==a and encrypt(hb,deck,d,one)==b
                            return dict(d=d,initial=deck,special=sorted(one),forks_raw=[i+1 for i in sorted(forks)],
                                        used_heads=len(set(ha+hb)),attempts=attempts)
    return dict(attempts=attempts)


def tiny_check():
    # Full, unpruned permutation branching verifies the tight-rank enumeration.
    n=5
    rng=random.Random(1372)
    checked=0
    for _ in range(500):
        a=rng.choices(range(n),k=5)
        b=rng.choices(range(n),k=5)
        if rank(a,b)!=4:
            continue
        direct=[]
        for s,t in itertools.combinations(range(len(a)),2):
            for p,q in itertools.product(itertools.combinations(range(n),2),repeat=2):
                perm=list(range(n))
                for i,(x,y) in enumerate(zip(a,b)):
                    if (perm[x]!=y)!=(i in (s,t)):
                        break
                    if i in (s,t):
                        u,v=p if i==s else q
                        perm=[v if z==u else u if z==v else z for z in perm]
                else:
                    direct.append([(s,*p),(t,*q)])
        assert sorted(paths(a,b,n,2))==sorted(direct)
        checked+=1
        if checked==20:
            break
    assert checked==20


if __name__=='__main__':
    tiny_check()
    path=ROOT/'data/corpus.json'
    rows=json.loads(path.read_text())['full']
    a,b=rows['E1'][1:50],rows['W1'][1:50]
    trails=list(paths(a,b,83,4))
    r=search(a,b,trails)
    previous=json.loads(Path(__file__).with_name('stutter_rank.json').read_text())
    old=[(i-1,*pair) for i,pair in previous['reports']['E1/W1 [1,50)']['trail']]
    assert old in trails
    exact_previous=search(a,b,[old])
    old_times=[trail for trail in trails if [x[0] for x in trail]==[x[0] for x in old]]
    same_times=search(a,b,old_times)
    if 'initial' in r:
        all_heads=set()
        for row in rows.values():
            hs=decode(row[1:],r['initial'],r['d'],r['special'])
            assert encrypt(hs,r['initial'],r['d'],r['special'])==row[1:]
            all_heads.update(hs)
        r['all_body_used_heads']=len(all_heads)
        e=decode(rows['E4'][1:43],r['initial'],r['d'],r['special'])
        w=decode(rows['E5'][1:43],r['initial'],r['d'],r['special'])
        r['reserve_E4_E5_differences']=sum(x!=y for x,y in zip(e,w))
        r['key_sha256']=hashlib.sha256(json.dumps([r['initial'],r['d'],r['special']]).encode()).hexdigest()
    output=dict(witness=r,relaxed_paths=len(trails),exact_previous=exact_previous,same_times=same_times,
                fork_sets=sorted({tuple(t+1 for t,_,_ in trail) for trail in trails}),
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [path,Path(__file__),Path(__file__).with_name('stutter_rank.py')]},
                coordinates='raw1:50 fitted; all panels preexposed; other panels not used for selecting key')
    Path(__file__).with_suffix('.json').write_text(json.dumps(output))
    print(len(trails),output['fork_sets'],{k:v for k,v in r.items() if k!='initial'})
    print('previous',exact_previous.get('d'),exact_previous['attempts'],'same times',same_times.get('d'),same_times['attempts'])
