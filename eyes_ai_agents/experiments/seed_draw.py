from seed_links import *
from pair_seed_calendar import rng
import subprocess
Z=Path(__file__);tmp=Z.parents[1]/'tmp'
r=random.Random(2196)
seeds=[0,1,2,9999999,1483228800,1533228799,1533228800,1583228799,1583228800,1633046399,1792547164]+r.sample(range(2**32),1000)
res=subprocess.run([tmp/'seed_draw.exe'],input=' '.join(map(str,seeds)),capture_output=True,check=True,text=True)
assert len(res.stdout.splitlines())==len(seeds)
for seed,line in zip(seeds,res.stdout.splitlines()):
    a=list(itertools.islice(rng(seed),82));out=a.copy()
    if seed in (0,1):assert a[:3]==[1804289383,846930886,1681692777]
    for order in [range(82,0,-1),range(1,83)]:
        p=list(range(83))
        for i,v in zip(order,a):
            j=v%(i+1);p[i],p[j]=p[j],p[i]
        out.extend(p);out.extend(map(p.index,range(83)))
    assert list(map(int,line.split()))==out
def loop(p,a,b,root):
    w=(root.index(64)-a)%83;d=b-a;e=(w-d)%83
    F=lambda t:(p[t]-29)%83
    G=lambda t:p.index((t+39)%83)
    assert (F(F(F(w)))-5-d)%83==G(G(G(e)))
    assert (G((F(w)-d)%83)+5)%83==G((G(e)-5)%83)
    c=(root.index(25)-b)%83
    assert G(G(c))==(c+5)%83
for x in jobs:
    root,p,_=x['key']
    loop(p,*[t for k,t in x['events']],root)
files=[C,J,V,Z,Z.with_suffix('.cpp'),V.with_name('seed_fast.cpp'),V.with_name('pair_seed_calendar.c'),V.with_name('pair_seed_calendar.py')]
Z.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:sha(f.read_bytes()) for f in files},coordinates='W1 E2 full raw0, N2189 schedules',seeds=seeds,checks=len(jobs),outsha=sha(res.stdout.encode())))+'\n')
print(len(seeds),len(jobs))
