from four_binary_closure import *
import random
P=Path(__file__)
def replay(v,left):
    events=set(map(tuple,v['events']))
    heads={};flanks={}
    perm=v['perm'];hset=set(v['used'])
    assert sorted(perm)==list(range(83))
    for k,root in v['roots'].items():
        assert sorted(root)==list(range(83))
        z=[root.index(i) for i in range(83)]
        lo,hi=(32,96) if k=='W1' else (37,106)
        for t in range(lo-left,len(data[k])):
            h=z[data[k][t]]
            if t>=hi:
                flanks.setdefault(k,[]).append(h)
            else:heads[k,t]=h
            if t<hi:assert h in hset and ((k,t) in events)==(h==0)
            z=[perm.index(j) for j in z] if h==0 else [(j-1)%83 for j in z]
    assert all((perm.index(h) if not h else h-1) not in hset for h in hset)
    for t in range(-18,16):
        if t not in v['edits']:assert len({heads[k,a+t] for k,a in anchors})==1
    ties=[(a,b) for a,b in setup(data)[0].values() if a in heads and b in heads]
    assert all(heads[a]==heads[b] for a,b in ties)
    assert heads['E2',67]==heads['W1',32]==31
    def reach(hs,expand):
        allowed=set(hset)
        for t,h in enumerate(hs):
            if expand:allowed.add(h)
            if h not in allowed or len(allowed)>37 or any((perm.index(x) if not x else x-1) in allowed for x in allowed):return t
        return len(hs)
    extension={k:[reach(v,False),reach(v,True)] for k,v in flanks.items()}
    return dict(extension=extension,events=sorted(events),used=len(hset),ties=len(ties),next_heads=[flanks['W1'][0],flanks['E2'][0]],next_allowed=[flanks['W1'][0] in hset,flanks['E2'][0] in hset],key_hash=sha256(json.dumps(v,sort_keys=True).encode()).hexdigest())
def plants(cases):
    rng=random.Random(2110)
    for _ in range(32):
        e,b=rng.choice(cases)
        f,ids=layout(data,e,b)
        assert not closure(f,ids)
        hset=[0]+rng.sample(list(range(2,81,2)),24)
        p=rng.sample(range(83),83)
        while p.index(0) in hset:rng.shuffle(p)
        choice={x:rng.choice(hset[1:]) for x in set(ids.values())}
        rows={k:row[:] for k,row in data.items()}
        for k,lo,hi in [('W1',32,96),('E2',37,106)]:
            z=rng.sample(range(83),83)
            for t in range(lo,hi):
                h=0 if (k,t) in f else choice[ids[k,t]]
                rows[k][t]=z[h]
                z=[z[i] for i in p] if not h else z[1:]+z[:1]
        assert check(aligned(rows),e,b)
        old={k:data[k] for k in ('W1','E2')}
        data.update(rows)
        assert not closure(f,ids)
        data.update(old)
def main():
    valid=[];counts=Counter();cases=[]
    for e,b in enumerate_cases(data):
        n=sum(map(sum,b.values()))
        counts['pair',n]+=1
        item=layout(data,e,b)
        if not item:continue
        counts['anchors',n]+=1
        if n>3 or closure(*item):continue
        f,ids=item
        assert e[1]==8 and f=={('W1',50+e[0]),('W1',80+e[0]),('E2',98)}
        for k,i,j in [('W1',30,32),('E2',35,37),('W1',96,100)]:
            assert closure(f,ids|{(k,t):999+t for t in range(i,j)})
        valid.append(sorted(f));cases.append((e,b))
    assert len(valid)==4
    plants(cases)
    checks=[];files=[P,src]
    for name in ['four_binary_edits','four_binary_clock','four_binary_reason','four_binary_closure','four_binary_three','four_binary_extend','four_binary_retry','flip_cuts','rotation_lower','paperclip_three_distances']:
        files.append(P.with_name(name+'.py'))
    for name,left in [('four_binary_three',0),('four_binary_extend',2),('four_binary_retry',2)]:
        path=P.with_name(name+'.json')
        files.append(path)
        keys=json.loads(path.read_bytes())
        accepted=[replay(v,left) for v in keys if 'perm' in v]
        if not left:assert sorted(v['events'] for v in accepted)==sorted(valid)
        checks.extend(accepted)
    print(counts,checks)
    P.with_suffix('.json').write_text(json.dumps(dict(anchors=anchors,coordinates='raw zero-based header-inclusive, anchors + [-18,16), W1[32:96), E2[37:106), extension starts two earlier',checks=checks,counts={str(k):v for k,v in counts.items()},plants=32,seed=2110,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))
if __name__=='__main__':main()
