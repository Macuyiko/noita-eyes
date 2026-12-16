"""Check inherited reductions, subdivision coverage and pinned tests."""
from pathlib import Path
import json,itertools,hashlib
P=Path(__file__);C=P.parents[1]/'data/corpus.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
files=[P,C]
def read(n):
    f=P.with_name('route_'+n+'.json');files.append(f)
    j=json.loads(f.read_bytes())
    for name,val in j['hashes'].items():
        p=C if name==C.name else P.with_name(name)
        if not p.exists():p=P.parent/'faro_mirrors'/name
        assert sha(p)==val,(p,val)
    return j['results']
for d in range(2,8):
    for a,b in itertools.product((0,1),repeat=2):
        paths=[]
        for g in (0,1):
            st=list(range(83));traj=[]
            for x in (g,a):
                if x:st[0],st[d]=st[d],st[0]
                st=st[1:]+st[:1];traj.append([st.index(0),st.index(d)])
            paths.append(traj)
        assert all(paths[0][i][j]!=paths[1][i][j] for i,j in itertools.product((0,1),repeat=2))
for n in ['causal','check']:
    a=read(n)
    assert {e['job'][0] for e in a if not e['job'][1] and e['status']=='False'}==set(range(2,10))
assert all(e['status']=='False' for e in read('front') if not e['job'][-1])
b=read('branch')
assert {e['job'][0] for e in b if not e['job'][1] and e['status']=='None'}==set(range(2,8))
expected=set()
for e in read('free'):
    s,d,pos=e['job']
    if pos or s or d>7:continue
    for v in e['results']:
        if v['status']!='False':expected.add((d,tuple(v['mask'])))
def record(n):
    r={}
    for e in read(n):
        d,m=e['job']
        if m is None:continue
        assert (d,tuple(m)) not in r
        r[d,tuple(m)]=e
    return r
controls=record('shape')|record('depth_controls')
summary={}
for n,positions in [('sync',[79,80]),('retry',[54,55,56]),('depth',[])]:
    r=record(n);assert set(r)==expected
    for k in r:
        e=controls.pop(k);assert e['status']=='True' and not e['violations']
        assert all((abs(v)-1 in e['key'][1])==(v>0) for v in k[1])
    live=[k for k,e in r.items() if e['status']!='False']
    summary[n]=[len(r),len(live)]
    expected={(d,m+tuple((h+1)*v for h,v in zip(positions,bits))) for d,m in live for bits in itertools.product((-1,1),repeat=len(positions)) if all(x+y<2 for x,y in zip(bits,bits[1:]))}
assert not controls
print(summary,live)
P.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:sha(f)for f in files},coordinates='all nine raw 0 to end',summary=summary,live=live))+'\n')
