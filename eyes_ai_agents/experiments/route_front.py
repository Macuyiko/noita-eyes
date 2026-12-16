from route_free import *
import random
Q=Path(__file__)
def run(job):
    d,t,q,pos=job
    label=(66 if t==1 else 5)
    sources=[q,d+q];targets=[83-t+q,d-t+q]
    rows=list(D.values())
    if pos:
        rng=random.Random(221100+100*d+10*t+q)
        H=set(targets)|set(range(17,77,3))
        root=rng.sample(range(83),83)
        for c,h in [(label,q),(5 if t==1 else 66,34 if t==1 else 33)]:
            j=root.index(c);root[j],root[h]=root[h],root[j]
        flags=[];rows=[]
        for i,r in enumerate(D.values()):
            deck=root[:];out=[];rows.append(out)
            for k in range(len(r)):
                b=i%2 if k==q else rng.randrange(2)
                if k==0:h=17+3*i
                elif k in (1,2):h=deck.index(66 if k==1 else 5)
                else:h=rng.choice(list(range(17,77,3)))
                assert h in H
                out.append(deck[h]);flags.append(b)
                if b:deck[0],deck[d]=deck[d],deck[0]
                deck=deck[1:]+deck[:1]
                assert deck.index(out[-1]) not in H
    f,card,seq=build(rows,d)
    f.append([card(x,label) for x in sources])
    f.extend([[1+x]for x in targets])
    j=0;bits=[]
    for row in rows:
        bits.append(seq[j+q]);j+=len(row)
    f.extend([bits,[-x for x in bits]])
    if pos:
        for i,c in enumerate(root):f.extend(([card(i,c)],[i+1 if i in H else -1-i]))
        for x,b in zip(seq,flags):f.append([x if b else -x])
    with Cadical195(bootstrap_with=f) as s:
        s.conf_budget(140000);ans=s.solve_limited()
        if pos:assert ans
        out=dict(job=job,status=str(ans),stats=s.accum_stats())
        if ans:
            m=set(s.get_model())
            deck=[next(c for c in range(83) if card(i,c) in m) for i in range(83)]
            R={h for h in range(83) if h+1 in m}
            flags=[int(x in m) for x in seq];it=iter(flags);seen=set()
            for row in rows:
                st=deck[:]
                for i,c in enumerate(row):
                    h=st.index(c);assert h in R
                    if i==t:seen.add(h)
                    if next(it):st[0],st[d]=st[d],st[0]
                    st=st[1:]+st[:1]
                    assert st.index(c) not in R
            assert seen==set(targets)
            out.update(key=[deck,sorted(R),flags])
            out['digest']=hashlib.sha256(json.dumps(out['key']).encode()).hexdigest()
    if not pos:print(job,ans,out['stats']['conflicts'],flush=True)
    return out
if __name__=='__main__':
    with ProcessPoolExecutor(10) as pool:
        out=list(pool.map(run,[(d,t,q,p) for p in (True,False) for t,q in [(1,0),(2,0),(2,1)] for d in range(2,10)]))
    files=[C,Q,P,Q.with_name('route_safe.py'),Path(wt.__file__)]
    Q.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files},coordinates='all nine raw 0 to end, jobs d,raw target,raw switch,plant',cap=140000,results=out))+'\n')

