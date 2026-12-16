"""Exercise the actual strengthened search with known safe decks under each target mask."""
import route_sync as rs
from route_retry import remaining
from pathlib import Path
import random,json,hashlib
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__);original=rs.build;D=rs.D
def test(job):
    idx,(d,m)=job
    rng=random.Random(2211000+idx)
    H={x-1 for x in m if x>0}|set(range(15,76,3))
    assert all((abs(x)-1 in H)==(x>0) for x in m)
    root=rng.sample(range(83),83)
    for c,h in [(66,46),(5,47)]:
        j=root.index(c);root[j],root[h]=root[h],root[j]
    policy={};bits=[];data={}
    for i,(k,r) in enumerate(D.items()):
        g=i%2;st=root[:];out=[];data[k]=out;prefix=()
        for t,x in enumerate(r):
            if t==0:h=15+3*i;b=g
            else:
                h=45 if t<=2 else (sorted(H)[x%len(H)] if t<=25 else rng.choice(sorted(H)))
                prefix+=(h,)
                choices=[v for v in (0,1) if ((d-h if v and h in (0,d) else h)-1)%83 not in H]
                b=policy.setdefault(prefix,rng.choice(choices))
            out.append(st[h]);bits.append(b)
            if b:st[0],st[d]=st[d],st[0]
            st=st[1:]+st[:1]
            assert st.index(out[-1]) not in H
        assert out[1:3]==[66,5]
    def pinned(rows,dist):
        f,card,seq=original(rows,dist)
        for h,c in enumerate(root):f.extend(([card(h,c)],[h+1 if h in H else -1-h]))
        for x,b in zip(seq,bits):f.append([x if b else -x])
        return f,card,seq
    rs.D=data;rs.build=pinned
    result=rs.run((d,m))
    assert result['status']=='True' and not result['violations']
    return result
if __name__=='__main__':
    jobs=rs.jobs()+[(d,m+[a,b]) for d,m in remaining() for a,b in [(-80,-81),(-80,81),(80,-81)]]
    with ProcessPoolExecutor(5) as pool:out=list(pool.map(test,enumerate(jobs)))
    files=[P,rs.P,rs.C,P.with_name('route_retry.py')]
    P.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest()for f in files},coordinates='all nine raw 0 to end',seed=2211000,results=out))+'\n')
