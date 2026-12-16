from route_span import C,D,Path,json,hashlib
P=Path(__file__)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
here=P.parent
def audit():
    hashes={P.name:sha(P)}
    outcomes={};plants=0
    for name in ['route_span','route_safe','route_scan','route_extend']:
        f=here/(name+'.json');doc=json.loads(f.read_bytes());hashes[f.name]=sha(f)
        for n,v in doc['hashes'].items():
            path=here/n if (here/n).exists() else here/'faro_mirrors'/n
            if n==C.name:path=C
            assert sha(path)==v
        if name in ['route_span','route_safe']:continue
        for e in doc['results']:
            start,d,plant=e['job']
            if not plant:
                if name=='route_extend':assert outcomes[start,d]=='None'
                outcomes[start,d]=e['status']
                continue
            plants+=1
            key,R,bits=e['key'];assert e['digest']==hashlib.sha256(json.dumps(e['key']).encode()).hexdigest()
            assert sorted(key)==list(range(83)) and len(bits)==1036-9*start
            used={}
            import random
            rng=random.Random(2209+start*100+d)
            rng.sample(range(2,82),80)
            assert key==rng.sample(range(83),83)

            it=iter(bits)
            for row in D.values():
                pos=[key.index(c) for c in range(83)]
                for _ in row[start:]:
                    h=rng.choice(R);b=next(it)
                    assert b==rng.choice([z for z in range(2) if ((d-h if z and h in (0,d) else h)-1)%83 not in R])
                    used.setdefault(h,set()).add(b)
                    c=pos.index(h)
                    pos=[((d-i if b and i in (0,d) else i)-1)%83 for i in pos]
                    assert pos[c] not in R
            assert any(len(s)>1 for s in used.values())
    assert len(outcomes)==82 and plants==94
    report={}
    for start in range(2):
        times=[{t for row in D.values() for t,x in enumerate(row[start:]) if x==c} for c in range(83)]
        inert=[sum(not any((a-b-1)%m==0 for a in T for b in T) for T in times) for m in range(1,84)]
        assert all(v<=j for j,v in enumerate(inert))
        unknown=[d for d in range(1,42) if outcomes[start,d]=='None']
        assert set(outcomes.values())<= {'False','None'}
        print(start,unknown)
        report[start]=dict(unknown=unknown,eligible=inert)
    P.with_suffix('.json').write_text(json.dumps(dict(hashes=hashes,report=report,controls=plants,coordinates='raw start 0/1 to end'))+'\n')
if __name__=='__main__':audit()


