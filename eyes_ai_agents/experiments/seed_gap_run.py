from seed_links import *
import subprocess
Z=Path(__file__);tmp=Z.parents[1]/'tmp'
exe=tmp/'seed_gap.exe'
files=[V,C,J,Z,exe]+[V.with_name(n) for n in ('seed_gap.py','seed_gap.cpp','seed_gap.inc','pair_seed_calendar.c','column_orbit.py','fresh_clock.py')]
controls=[]
rng=random.Random(2196)
for x in jobs:
    root,p,_=x['key']
    a,b=[t for k,t in x['events']]
    slots=sorted(set(range(83))-{(root.index(get(u))-t)%83 for g in cells.values() for u,t in zip(g[2:],(a,b))})
    for j in range(50):
        q=p.copy()
        order=slots[:]
        if j:rng.shuffle(order)
        for v,w in zip(slots,order):q[v]=p[w]
        for i,(A,B,L,R) in data.items():
            assert len({(root.index(A)-i)%83,(root.index(B)-i-5)%83,(q[(root.index(L)-a)%83]+a+1-i-30)%83,(q[(root.index(R)-b)%83]+b+1-i-40)%83})==1
        controls.append((b-a,q))
text=''.join(str(i)+' '+' '.join(map(str,p))+'\n' for i,p in controls)
out=[]
for low,high,pilot in [(0,100000,1),(1792547164,1792547165,0),(0,10000000,0),(1483228800,1533228800,0),(1533228800,1583228800,0),(1583228800,1633046400,0)]:
    result=subprocess.run([exe,str(low),str(high),str(pilot)],input=text,text=True,capture_output=True,check=True)
    print(low,high,result.stderr,len(result.stdout),flush=True)
    out.append(dict(lo=low,hi=high,pilot=pilot,hits=result.stdout.splitlines()))
    Z.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in files},coordinates='W1 E2 full raw0, 25 columns i=32..56 offsets 0,5,30,40, single update per gap, d=1..14',controls=len(controls),controlsha=sha(text.encode()),seed=2196,results=out))+'\n')
