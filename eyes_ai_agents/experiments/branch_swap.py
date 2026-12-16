from branch_support import *
def run(ss,method,mode=1):
    ex.Screen=Support
    Support.exe='tmp/branch_'+method+'.exe'
    Support.mode=mode
    Support.counts=[]
    probe(ss,trim())
    assert len(Support.counts)==len(ss)
    return Support.counts
def plant(rng,e):
    group={ (k,i):{(k,i)} for k,v in D.items()for i in range(25,len(v))}
    for a,b in trim():
        g=group[a]|group[b]
        for x in g:group[x]=g
    root=rng.sample(range(83),83)
    ordinary=list(range(0,72,2))
    h={min(g):rng.choice(ordinary)for g in group.values()}
    a,b=rng.sample(ordinary+[72],2)
    d={}
    for k,v in D.items():
        deck=root[:];d[k]=[0]*25
        for i in range(25,len(v)):
            z=72 if (k,i)in e else h[min(group[k,i])]
            d[k].append(deck[z])
            if z==72:deck[a],deck[b]=deck[b],deck[a]
            deck=deck[-1:]+deck[:-1]
    return d,sha([root,a,b,h and sorted(h.items())])
if __name__=='__main__':
    kept=sorted(test(),key=lambda e:sorted(e))
    assert len(kept)==1572
    costs=run(kept,'support')
    tiny=[e for e,a in zip(kept,costs)if a<=2]
    swaps=run(tiny,'swap_fast')
    print('repeat',Counter(swaps),flush=True)
    single=run(kept,'support',2)
    print(Counter(single),flush=True)
    controls=[]
    rng=random.Random(2225)
    for e in rng.sample(tiny,12):
        ex.D,digest=plant(rng,e)
        ex.Screen=Binary
        assert probe([e],trim())
        r=run([e],'support',2)[0]
        s=run([e],'swap_fast',2)[0]
        print('plant',r,s,flush=True)
        assert 0<=r<=2 and s!=0
        controls.append([sorted(e),digest,r,s])
    ex.D=D
    f=Path(__file__)
    files=[C]+[f.with_name('branch_'+n) for n in ('binary.cpp binary.py support.cpp support.py swap.cpp swap.py extend.py phase.py verify.py proof.py min.py').split()]+[f.with_name('phrase_gap.cpp'),f.with_name('phrase_gap.py')]
    f.with_suffix('.json').write_text(json.dumps(dict(coordinates='raw zero-based header-inclusive [1,end), trio projection [25,end)',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in files},kept=[sorted(e)for e in kept],bounds=costs,single=single,swaps=swaps,controls=controls)))
