"""Header chooses only initial deck. Body controller sees input history, not header."""
import json,itertools,random,hashlib
from route_free import build,D,C,wt,ProcessPoolExecutor,Cadical195
from pathlib import Path
P=Path(__file__)
def plant(d):
    rng=random.Random(22110+d)
    H={0}
    for h in rng.sample(range(2,82),80):
        if h!=d and h-1 not in H and h+1 not in H:H.add(h)
    deck=rng.sample(range(83),83)
    rows=[];bits=[];policy={}
    for k,row in enumerate(D.values()):
        st=deck[:];out=[st[sorted(H-{0})[k]]];b=k%2
        bits.append(b)
        if b:st[0],st[d]=st[d],st[0]
        st=st[1:]+st[:1];prefix=()
        for i,c in enumerate(row[1:],1):
            h=sorted(H)[c%len(H)] if i<=25 else rng.choice(sorted(H))
            out.append(st[h]);prefix+=(h,)
            b=policy.setdefault(prefix,rng.choice([z for z in range(2) if ((d-h if z and h in (0,d) else h)-1)%83 not in H]))
            bits.append(b)
            if b:st[0],st[d]=st[d],st[0]
            st=st[1:]+st[:1]
        rows.append(out)
    return rows,deck,H,bits
def run(job):
    d,pos=job
    if pos:rows,deck,H,bits=plant(d)
    else:rows=list(D.values())
    f,card,seq=build(rows,d);itr=iter(seq)
    B=[[next(itr) for _ in row] for row in rows]
    for i,j in itertools.combinations(range(len(rows)),2):
        a,b=B[i],B[j];u,v=rows[i],rows[j];seen=set()
        for t in range(1,min(len(a),len(b))):
            if u[t]!=v[t]:break
            seen.add(u[t])
            pair=[card(h,c) for h in (0,d) for c in sorted(seen)]
            for eq in ([a[t],-b[t]],[-a[t],b[t]]):
                f.extend(([a[0],b[0]]+eq,[-a[0],-b[0]]+eq,pair+eq))
    if pos:
        for i,c in enumerate(deck):f.extend(([card(i,c)],[i+1 if i in H else -1-i]))
        for x,b in zip(seq,bits):f.append([x if b else -x])
    with Cadical195(bootstrap_with=f) as s:
        s.conf_budget(180000);ans=s.solve_limited()
        if pos:assert ans
        out=dict(job=job,status=str(ans),stats=s.accum_stats())
        if ans:
            m=set(s.get_model())
            deck=[next(c for c in range(83) if card(i,c) in m) for i in range(83)]
            R={h for h in range(83) if h+1 in m}
            flags=[int(x in m) for x in seq];it=iter(flags);policy={};errors=0
            for row in rows:
                st=deck[:];prefix=()
                for t,c in enumerate(row):
                    h=st.index(c);assert h in R
                    b=next(it)
                    if t:
                        prefix+=(h,)
                        if policy.setdefault(prefix,b)!=b:errors+=1
                    if b:st[0],st[d]=st[d],st[0]
                    st=st[1:]+st[:1]
                    assert st.index(c) not in R
            if pos:assert not errors
            out.update(key=[deck,sorted(R),flags],violations=errors)
            out['digest']=hashlib.sha256(json.dumps(out['key']).encode()).hexdigest()
    print(job,ans,out['stats']['conflicts'],flush=True)
    return out
if __name__=='__main__':
    with ProcessPoolExecutor(8) as pool:
        out=list(pool.map(run,[(d,p) for p in (True,False) for d in range(2,10)]))
    files=[C,P,P.with_name('route_free.py'),P.with_name('route_safe.py'),Path(wt.__file__)]
    P.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files},coordinates='all nine raw 0 to end',cap=180000,results=out))+'\n')
