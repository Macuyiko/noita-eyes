from seed_links import *
import subprocess
Z=Path(__file__);tmp=Z.parents[1]/'tmp'
files=[V,C,J,Z,V.with_name('seed_fast.py'),V.with_name('pair_seed_calendar.c'),V.with_name('column_orbit.py'),V.with_name('fresh_clock.py')]
controls=[]
rng=random.Random(2196)
def plant(idx,key):
    root,p,H=key;ev=jobs[idx]['events'];used={0};M={}
    for k,i in ev:
        b=root[:]
        for t,c in enumerate(D[k]):
            h=M[k,t]=b.index(c)
            assert h in H and (h==0)==(t==i)
            if t>i:used.add((root.index(c)-i)%83)
            b=b[1:]+b[:1] if h else [b[p.index(j)] for j in range(83)]
    assert all(M[u]==M[v] for u,v in links)
    assert sum((h-1 if h else p[0]) in H for h in H)==1
    for j in range(4):
        q=p.copy()
        slots=sorted(set(range(83))-used)
        if j:
            order=slots[:];rng.shuffle(order)
            for x,y in zip(slots,order):q[x]=p[y]
        controls.append((idx,q))
for name in ['pair','stutter','five','zero','open']:
    f=V.with_name('risk_'+name+'.json');files.append(f)
    for r in json.loads(f.read_bytes())['results']:
        if name=='open':r=dict(events=r['events'],**r['result'])
        if 'key'in r:
            idx=next(i for i,x in enumerate(jobs) if x['events']==r['events'][:2])
            plant(idx,r['key'])
text=''.join(str(i)+' '+' '.join(map(str,p))+'\n' for i,p in controls)
for name in ['links','fast']:
    exe=tmp/('seed_'+name+'.exe')
    files.extend([exe,V.with_name('seed_'+name+'.inc'),V.with_name('seed_'+name+'.cpp')])
    subprocess.run([exe],input=text,text=True,check=True)
out=[]
for low,high in [(1483228800,1533228800),(1533228800,1583228800),(1583228800,1633046400)]:
    result=subprocess.run([exe,str(low),str(high),'0'],input=text,text=True,capture_output=True,check=True)
    print(low,high,result.stderr,len(result.stdout),flush=True)
    out.append(dict(lo=low,hi=high,hits=result.stdout.splitlines()))
    Z.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in files},coordinates='W1 E2 full raw0, N2189 two triggers and one possible double pair, all 25 columns and 47 links',controls=len(controls),controlsha=sha(text.encode()),seed=2196,results=out))+'\n')
