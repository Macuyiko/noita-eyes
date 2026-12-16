from phrase_ablate import *
Z=Path(__file__);S=Z.with_name('phrase_four.json')
w=make('core');M=json.loads(S.read_text())['survive']
def screen(m,rows):
    # A cycle coordinates of readable slots and elapsed-time corrected cards.
    adj=collections.defaultdict(list)
    for k,line in w.items():
        past=()
        for i,(h,c) in enumerate(zip(line,rows[k])):
            x=(past,c)
            adj[x].append((h,i));adj[h].append((x,-i))
            if h in m:past+=(i,)
    pos={};n=0
    for v in adj:
        if v in pos:continue
        pos[v]=(n,0);stack=[v]
        while stack:
            x=stack.pop()
            for y,d in adj[x]:
                a=(n,(pos[x][1]+d)%83)
                if y in pos:
                    if pos[y]!=a:return 'cycle'
                else:pos[y]=a;stack.append(y)
        n+=1
    cards={};heads={}
    for x,(g,t) in pos.items():
        if isinstance(x,tuple):
            past,c=x
            if cards.setdefault((past,g,t),c)!=c:return 'cards'
        else:
            if heads.setdefault((g,t),x in m)!=(x in m):return 'action'
    if any(not b and (g,(t+1)%83)in heads for (g,t),b in heads.items()):return 'guard'
    return 'open'
if __name__=='__main__':
    rows={k:D[k][1:]for k in w}
    rng=random.Random(2220)
    for m in rng.sample(M,64):
        pos=rng.sample(range(83),83)
        key={h:2*rng.randrange(18)+int(h in m) for h in set(itertools.chain(*w.values()))}
        # Use only even ordinary and distinct, non-adjacent special slots.
        for h in key:
            if h in m:key[h]=40+2*m.index(h)
        spare=list(set(range(83))-set(key.values()));rng.shuffle(spare)
        dest={key[h]:spare.pop()for h in m}
        free=list(set(range(83))-set(dest.values()));rng.shuffle(free)
        B=[dest[i]if i in dest else free.pop()for i in range(83)]
        r={}
        for k,line in w.items():
            state=pos[:];r[k]=[]
            for h in line:
                r[k].append(state.index(key[h]))
                state=[B[i] if h in m else (i+1)%83 for i in state]
        assert screen(m,r)=='open'
    result=[screen(m,rows)for m in M]
    occ={h:(k,i) for k,v in w.items()for i,h in enumerate(v,1)}
    assert all(sum(occ[h][0]=='W1' and 60<=occ[h][1]<64 for h in m)==1 for m in M)
    print(collections.Counter(result),sum(w['E1'][49]in m for m in M))
    Z.with_suffix('.json').write_text(json.dumps(dict(sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in (C,Q,P,S,Z)},raw='zero based [1,end) W1 E2 E1',result=result)))
