from risk_minfork import *
V=Path(__file__);K=V.with_name('risk_next.json');L=V.with_name('risk_stutter.json')
F.ends={k:len(row) if k in ('W1','E2') else 50 if k=='E1' else 25 for k,row in D.items()}
F.eq+=[(('W1',i),('E1',i)) for i in [*range(29,33),*range(37,50)]]
def run(job):
    row,t,u=job
    ev=row['events']+[['E1',t],['W3',u]]
    key=deepcopy(row['key'])
    F.src[0]=dict(job=[None,ev],key=key)
    deck=key[0];locked=set()
    out=dict(events=ev)
    for l,i in ev:
        c=D[l][i];j=deck.index(c)
        deck[j],deck[i]=deck[i],deck[j];locked.add(c)
    if any(deck[i]!=D[l][i] for l,i in ev):return dict(out,status='collision')
    known={(l,j):(deck.index(c)-j)%83 for l,r in D.items() for j,c in enumerate(r[:min([F.ends[l]]+[i+1 for z,i in ev if z==l])]) if c in locked}
    if any(u in known and v in known and known[u]!=known[v] for u,v in F.eq):return dict(out,status='conflict')
    if any((v==0)!=([u[0],u[1]] in ev) for u,v in known.items()):return dict(out,status='timing')
    s,ask=F.build(0,set(range(83))-locked)
    r=ask({},cap=10000);s.delete()
    if 'key'in r:
        a,p,H=r['key'];h={};tr=[];fail={}
        for l,rr in D.items():
            b=a[:]
            for i,c in enumerate(rr):
                v=b.index(c)
                if v not in H:break
                h[l,i]=v
                if i<F.ends[l] and v==0:tr.append([l,i])
                b=b[1:]+b[:1] if v else [b[p.index(j)] for j in range(83)]
            else:i=len(rr)
            assert i>=F.ends[l];fail[l]=i
        assert sorted(tr)==sorted(ev) and all(h[u]==h[v] for u,v in F.eq)
        pairs=[(i,p[0] if not i else i-1) for i in H if (p[0] if not i else i-1) in H]
        assert pairs==[(h['E2',27],h['W1',28])]
        r.update(fail=fail,pairs=pairs,agreements=sum(j==(i-1)%83 for i,j in enumerate(p)))
    return dict(out,**r)
if __name__=='__main__':
    files=[V.with_name('risk_'+k+'.json') for k in ['five','zero']]
    rows=[x for f in files for x in json.loads(f.read_bytes())['results'] if 'key'in x]
    ok=[x['events'] for x in json.loads(L.read_bytes())['results'] if 'key'in x]
    rng=random.Random(2196);rec=[]
    todo=[(x,t,u) for x in rows for t in (25,26,27) if x['events'][:2]+[['E1',t]] in ok for u in [6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24] if u not in {i for k,i in x['events']}]
    rng.shuffle(todo)
    with ProcessPoolExecutor(7) as ex:
        for i in range(0,200,25):
            batch=list(ex.map(run,todo[i:i+25]));rec+=batch
            print(i,Counter(r['status'] for r in batch),flush=True)
            if any('key'in r for r in rec):break
    print(len(todo),Counter(r['status'] for r in rec))
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,C,*files,L,J,F.P,F.J,V.with_name('risk_minfork.py'),V.with_name('column_orbit.py'),V.with_name('fresh_clock.py'))},coordinates='W1 E2 full, E1 [0,50) stutter ties and one trigger; other six raw [0,25), six triggers among seven before 25 including W3. 47 links and all 25 columns.',cap=10000,seed=2196,results=rec))+'\n')
