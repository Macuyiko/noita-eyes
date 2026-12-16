import os,subprocess
from clip_stutter import *
def run(a,b,lo,hi,cap,known=None,limit=3000000):
    arg=[lo,hi,cap,int(known is not None),*(known or (0,0,0)),limit]
    inp=' '.join(map(str,arg+[x for i in range(66) for x in (a[i],b[i+(i>=33)])]))
    res=subprocess.run([str(Path(os.environ["TEMP"])/"clip_unbound.exe")],input=inp,text=True,capture_output=True,check=True)
    stats=[list(map(int,l.split())) for l in res.stderr.splitlines()]
    return stats,res.stdout.splitlines()
a=D['E5'][33:99];b=D['W4'][34:101]
def plant(t):
    rng=random.Random(2146+t)
    for _ in range(500):
        c=rng.sample(range(83),83)
        table=rng.choices(S,k=82)
        heads=[0,15,66,81]
        for h in heads:table[h]=h+1
        d=rng.randrange(1,42)
        l=rng.choices(heads,k=t)+rng.choices(range(82),k=66-t)
        r=l.copy();r[t]=(l[t]+1)%82
        u=(table[r[t]]-table[l[t]])%83
        r.insert(33,rng.randrange(82));s=table[r[33]]
        x=emit(c,table,c[82],l)[1:]
        y=emit(c,table,c[d],r,d)[1:]
        e=[(c.index(y[i+(i>=33)])-c.index(x[i])-d-s*(i>=33)-u*(i>t)+1)%83-1 for i in range(66)]
        if any(e[36:]):continue
        assert e[:t]==[1]*t
        goal=''.join('x' if i==t else {-1:'-',0:'0',1:'+'}[v] for i,v in enumerate(e))
        stats,hits=run(x,y,t,t,33,(d,s,u),10000000)
        assert any(z.split()[-1]==goal for z in hits),(stats,t)
        return dict(t=t,phase=[d,s,u],stats=stats,key_sha=sha(json.dumps([c,table,l,r]).encode()))
    raise ValueError(t)

def main():
    from concurrent.futures import ThreadPoolExecutor
    from clip_delay import blocks,certify
    p=Path(__file__)
    old=json.loads(p.with_name("clip_delay.json").read_bytes())
    expected=set()
    for k,options in old["projected"].items():
        for ws,v in options:
            t=int(k)
            certify(t,ws,v)
            e=['0']*66;e[t]='x'
            for g,w in zip(blocks(t),ws):
                for i,z in zip(g,w):e[i]='+' if z==1 else '-'
            expected.add(' '.join(map(str,[t,*v,''.join(e)])))
    tests=[plant(t) for t in (8,13,16,24,28,32)]
    reports={}
    for cap in (7,33):
        with ThreadPoolExecutor(12) as pool:
            batches=list(pool.map(lambda t:run(a,b,t,t,cap,limit=30000000),range(66)))
        stats=[s[0] for s,_ in batches];rows=[r for _,rr in batches for r in rr]
        assert all(t==i and n<=30000000 and cnt<2000 for i,(t,n,cnt) in enumerate(stats))
        assert set(rows)==expected and len(rows)==len(expected)==23
        print(cap,sum(r[1] for r in stats),len(rows),flush=True)
        reports[cap]=stats
    files=[p,p.with_suffix('.c')]+[p.with_name(f) for f in ('clip_delay.py','clip_stutter.py','clip_delay.json','clip_west.py','clip_west.json')]
    out=dict(corpus=sha(C.read_bytes()),hashes={v.name:sha(v.read_bytes()) for v in files},
             coordinates=old["coordinates"],plants=tests,stats=reports,projection=sorted(expected),physical=0)
    p.with_suffix('.json').write_text(json.dumps(out,indent=2))
if __name__=="__main__":main()
