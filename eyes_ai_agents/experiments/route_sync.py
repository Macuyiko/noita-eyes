from route_branch import C,D,wt,plant,build,Cadical195,ProcessPoolExecutor
from pathlib import Path
import hashlib,json,itertools
P=Path(__file__);F=P.with_name('route_free.json')
def run(job):
    d,mask=job
    pos=mask is None
    if pos:rows,deck,H,bits=plant(d)
    else:rows=list(D.values())
    f,card,seq=build(rows,d);itr=iter(seq)
    B=[[next(itr) for _ in row] for row in rows]
    if pos:
        for i,c in enumerate(deck):f.extend(([card(i,c)],[i+1 if i in H else -1-i]))
        for x,b in zip(seq,bits):f.append([x if b else -x])
    else:
        f.extend([[x] for x in mask])
        f.extend([[b[0] for b in B],[-b[0] for b in B]])
        for h in (0,d):
            for c in (66,5):f.append([-card(h,c)])
        for k in (1,2):
            for b in B[1:]:
                f.extend(([b[k],-B[0][k]],[-b[k],B[0][k]]))
    # Opposite headers exchange just two names. Track agreement through each shared prefix.
    for i,j in itertools.combinations(range(len(rows)),2):
        a,b=B[i],B[j];u,v=rows[i],rows[j];seen=set()
        for t in range(1,min(len(a),len(b))):
            if u[t]!=v[t]:break
            seen.add(u[t])
            pair=[card(h,c) for h in (0,d) for c in sorted(seen)]
            for eq in ([a[t],-b[t]],[-a[t],b[t]]):
                f.extend(([a[0],b[0]]+eq,[-a[0],-b[0]]+eq,pair+eq))
    with Cadical195(bootstrap_with=f) as s:
        s.conf_budget(140000);ans=s.solve_limited()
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
def jobs():
    a=json.loads(F.read_bytes())['results']
    return [(e['job'][1],v['mask']) for e in a if e['job'][0]==0 and not e['job'][2] and e['job'][1]<=7 for v in e['results'] if v['status']!='False']
if __name__=='__main__':
    with ProcessPoolExecutor(14) as pool:
        out=list(pool.map(run,[(d,None) for d in range(2,8)]+jobs()))
    files=[C,P,F,P.with_name('route_free.py'),P.with_name('route_branch.py'),P.with_name('route_safe.py'),Path(wt.__file__)]
    P.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files},coordinates='all nine raw 0 to end',cap=140000,results=out))+'\n')
