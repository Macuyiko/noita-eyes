import risk_pair_model as F
from column_orbit import *
from concurrent.futures import ProcessPoolExecutor
V=Path(__file__);files=[V.with_name('risk_'+x+'.json') for x in ('five','zero')]
rows=[q for f in files for q in json.loads(f.read_bytes())['results'] if 'key'in q]
F.ends={k:len(row) if k in ('W1','E2') else 25 for k,row in D.items()}
real={k:row[25] for k,row in D.items() if k not in ('W1','E2')}
cases=[real]
rng=random.Random(2194)
for _ in range(7):
    vals=sorted(set(real.values()))
    mp=dict(zip(vals,rng.sample(sorted(set(range(83))-{D[k][24] for k in real}),len(vals))))
    cases.append({k:mp[v] for k,v in real.items()})
order=list(range(len(cases)));rng.shuffle(order)
def run(row):
    ev=row['events'];key=row['key']
    F.src[0]=dict(job=[None,ev],key=key)
    free=set(range(83))-{D[k][i] for k,i in ev}
    s,ask=F.build(0,free)
    assert ask({},True)['status']=='True'
    out={}
    for i in order:
        q=ask(cases[i],cap=8000)
        if 'key'in q:
            a,p,H=q['key'];M={};tr=[];plus={}
            for k,rr in D.items():
                b=a[:]
                for j,c in enumerate(rr[:F.ends[k]]):
                    h=M[k,j]=b.index(c)
                    assert h in H
                    if h==0:tr.append([k,j])
                    b=b[1:]+b[:1] if h else [b[p.index(z)] for z in range(83)]
                if k in real:
                    plus[k]=b.index(cases[i][k])
                    assert plus[k] in H
            assert sorted(tr)==sorted(ev)
            assert all(M[u]==M[v] for u,v,d in fixed)
            assert all(len({M[x] for x in g})==1 for g in cells.values())
            q.update(heads=plus)
        out[i]=q
    s.delete()
    return dict(events=ev,base=row['sha'],answers=[out[i] for i in range(len(cases))])
if __name__=='__main__':
    with ProcessPoolExecutor(7) as ex:
        rec=[]
        for i,q in enumerate(ex.map(run,rows)):
            rec.append(q)
            if i%10==9:print(i+1,Counter(x['answers'][0]['status'] for x in rec),flush=True)
    for i,c in enumerate(cases):print(i,Counter(x['answers'][i]['status'] for x in rec))
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,C,*files,F.P,F.J,V.with_name('column_orbit.py'),V.with_name('fresh_clock.py'))},coordinates='W1 E2 full, other seven raw0 [0,25), five triggers among seven, 47 links and all 25 columns. Seven raw25 probes with free trigger choices.',cases=cases,order=order,seed=2194,cap=8000,results=rec))+'\n')
