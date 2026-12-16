from pathlib import Path
import itertools,hashlib,json
P=Path(__file__);C=P.parents[1]/'data/corpus.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
files=[P,C]
def load(k):
    f=P.with_name('route_'+k+'.json');files.append(f)
    data=json.loads(f.read_bytes())
    for name,val in data['hashes'].items():
        q=C if name==C.name else P.with_name(name)
        if not q.exists():q=P.parent/'faro_mirrors'/name
        assert sha(q)==val
    return data['results']
rows=json.loads(C.read_bytes())['full']
assert all(r[1:3]==[66,5] for r in rows.values())
F=load('front');V=load('verify');R=load('final');B=load('branch');M=load('free')
def status(doc,*args):
    v=[x['status'] for x in doc if x['job']==list(args)]
    assert len(v)==1
    return v[0]
for d in range(2,10):
    for t in (1,2):
        paths={}
        for seq in itertools.product((0,1),repeat=t):
            st=list(range(83))
            for b in seq:
                if b:st[0],st[d]=st[d],st[0]
                st=st[1:]+st[:1]
            for i,c in enumerate(st):paths.setdefault(c,set()).add(i)
        assert {k:v for k,v in paths.items() if len(v)>1}=={h:{83-t+q,d-t+q} for q in range(t) for h in (q,d+q)}
        for q in range(t):
            assert status(F,d,t,q,True)=='True' and status(F,d,t,q,False)=='False'
        assert status(V,d,t,True)=='True'
        if status(V,d,t,False)!='False':
            assert status(R,d,t,True,0)=='True'
            assert all(status(R,d,t,False,i)=='False' for i in [-1,0,1,d,d+1])
    assert status(B,d,True)=='True'
    for start in range(2):
        masks=next(x['results'] for x in M if x['job']==[start,d,False])
        expanded={tuple(y>0 for y in m['mask']) for m in masks}
        assert expanded=={(a,b,c,e) for a,b,c,e in itertools.product((0,1),repeat=4) if not ((a or b) and c and e) and not(d==2 and a and e)}
        assert all(m['status']=='False' for m in masks if all(h<0 for h in m['mask']))
print('Opening and coverage checks passed')
P.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:sha(f)for f in files},coordinates='raw 1 and 2, all nine, header included'))+'\n')
