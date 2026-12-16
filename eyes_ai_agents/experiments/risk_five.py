from risk_minfork import *
V=Path(__file__);K=V.with_name('risk_split.json')
def run(job):
    row,t,zero=job
    idx=row['idx']
    ev=row['events']+[[l,0 if l==zero else t] for l in ['E3','E4','W4','E5']]
    F.ends={l:len(r) if l in ('W1','E2') else 25 for l,r in D.items()}
    key=deepcopy(row['key'])
    F.src[0]=dict(job=[None,ev],key=key)
    deck=key[0];locked=set()
    out=dict(idx=idx,events=ev)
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
        r.update(fail=fail,pairs=pairs)
    return dict(out,**r)
if __name__=='__main__':
    rows=[x for x in json.loads(K.read_bytes())['results'] if 'key'in x]
    with ProcessPoolExecutor(7) as ex:
        rec=[]
        for zero in [None,'E3','E5','E4','W4']:
            todo=[(x,t,zero) for t in (6,7) for x in rows if not zero or x['events'][-1][1]!=0]
            batch=list(ex.map(run,todo));rec+=batch
            print(zero,Counter(x['status'] for x in batch),flush=True)
            if any('key'in r for r in batch):break
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,C,K,J,F.P,F.J,V.with_name('risk_minfork.py'),V.with_name('column_orbit.py'),V.with_name('fresh_clock.py'))},coordinates='W1 E2 full, other seven raw0 [0,25), five triggers among seven, 47 links and all 25 columns. No E1 ties.',cap=10000,results=rec))+'\n')
