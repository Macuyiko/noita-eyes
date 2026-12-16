from four_binary_propagate import *
import random
P=Path(__file__)
def replay(v,lo):
    p=v['perm'];H=set(v['used'])
    assert sorted(p)==list(range(83))
    for h in H:assert (p.index(0) if not h else h-1) not in H
    heads={}
    for k,z in v['roots'].items():
        assert sorted(z)==list(range(83))
        r=[z.index(c) for c in range(83)]
        for t in range(lo[k],len(data[k])):
            h=r[data[k][t]]
            heads[k,t]=h
            r=[(a-1)%83 for a in r] if h else [p.index(a) for a in r]
    assert set(heads.values())==H
    assert {x for x in heads if heads[x]==0}==set(map(tuple,v['events']))
    for t in range(-18,16):
        if t not in v['edits']:assert len({heads[k,a+t] for k,a in anchors})==1
    assert sum(heads[a]==heads[b] for a,b in setup(data)[0].values() if a in heads and b in heads)==47
    return heads
def main():
    files=[P,src]+[P.with_name('four_binary_'+s+'.py') for s in ('tail','tail_fit','tail_join','tail_free','tail_root','propagate','q','fork','clock','edits')]
    docs={}
    for s in ['tail_fit','tail_join','tail_free','tail_root']:
        path=P.with_name('four_binary_'+s+'.json')
        files.append(path);docs[s]=json.loads(path.read_bytes())
    summary={k:dict(Counter(v['status'] for v in rows)) for k,rows in docs.items()}
    keys=[];private=[]
    for s,lo in [('tail_fit',{'W1':30,'E2':35}),('tail_join',{'W1':25,'E2':25})]:
        for v in docs[s]:
            if 'perm' not in v:continue
            heads=replay(v,lo)
            keys.append(dict(hash=sha256(json.dumps(v,sort_keys=True).encode()).hexdigest(),events=v['events'],size=len(v['used']),n=len(heads)))
            if s=='tail_fit':private.append(heads);continue
            assert v['roots']['W1']==v['roots']['E2']
            assert any(all(heads[k]==h for k,h in old.items()) for old in private)
            rank,perm=propagate(data,heads)
            root=v['roots']['W1'];q=v['perm'].index(0)
            assert all(root[r]==c for c,r in rank.items()) and all(v['perm'][a]==b for a,b in perm.items())
            assert q==4 and root.index(1)==2 and root.index(49)==44
            assert data['W1'][23:25]==data['E2'][23:25]==[49,1]
            assert 3 in v['used'] and 45 in v['used'] and 46 not in v['used']
            assert 1 in data['W1'][25:] and 49 in data['E2'][25:]
    # Rotation-independent one-step conflict and an independent physical check.
    assert data['W1'][59]==data['W1'][68] and data['W1'][89]==data['W1'][99]
    assert (('W1',59),('W1',89)) in setup(data)[0].values()
    rng=random.Random(2112)
    for _ in range(100):
        z=rng.sample(range(83),83)
        rule=rng.sample(range(83),83)
        start=rng.randrange(83)
        h=start
        for t in range(9):h=rule.index(h)
        g=rule.index(h)
        assert [z[i] for i in rule][g]==z[h]
    print(summary,keys[-1])
    P.with_suffix('.json').write_text(json.dumps(dict(summary=summary,keys=keys,seed=2112,guard_checks=100,coordinates='raw zero-based header-inclusive. Local W1[30:103),E2[35:118); common [25:end)',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))
if __name__=='__main__':main()
