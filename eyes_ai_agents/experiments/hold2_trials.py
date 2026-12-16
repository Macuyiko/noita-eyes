from hold2_walk import *
from concurrent.futures import ThreadPoolExecutor
import subprocess,time
src=Path(__file__)
exe=src.parents[1]/'tmp'/'hold2_walk.exe'
data=desc(D)
def run(pair,k=6,timeout=60,extra=(),source=data):
    t=time.monotonic()
    try:
        v=subprocess.run([str(exe),*map(str,(*pair,k,3,*extra))],input=source.encode(),capture_output=True,timeout=timeout,check=True)
        return list(map(int,v.stdout.split()))+[round(time.monotonic()-t,3)]
    except subprocess.TimeoutExpired:return [*pair,k,'timeout']
def control(pair):
    rng=random.Random(82250+pairs.index(pair))
    deck=rng.sample(range(83),83);heads=sorted(rng.sample(range(82),6));f={x:rng.choice(pair)for x in heads}
    first=rng.choice(heads);rows={}
    for k,row in D.items():
        a=deck[:];r=[None];ph=0
        for t in range(1,len(row)):
            h=first if t==1 else rng.choice(heads)
            i=(ph+h)%82;r.append(a[i]);a[82],a[i]=a[i],a[82]
            ph=(ph+f[h])%82
        rows[k]=r
    ans=run(pair,extra=heads,source=desc(rows))
    assert ans[5]==1,(pair,heads,ans)
    return hashlib.sha256(bytes(deck+heads+list(f.values()))).hexdigest()
def oracle():
    with ThreadPoolExecutor(max_workers=8)as ex:
        c=list(ex.map(control,pairs))
    for k in (2,3):
        q=sum(1 for v in itertools.combinations(range(1,82),k-1)if max(b-a for a,b in zip((0,)+v,v))<=82-v[-1])
        assert q==run((2,3),k)[3]
    return c
if __name__=='__main__':
    tests=oracle();print('controls',len(tests),flush=True)
    src.with_suffix('.json').write_text(json.dumps(tests))
    with ThreadPoolExecutor(max_workers=10)as ex,src.with_suffix('.jsonl').open('w')as stream:
        jobs=[ex.submit(run,pair)for pair in pairs]
        from concurrent.futures import as_completed
        for f in as_completed(jobs):
            row=f.result();print(row,flush=True);print(json.dumps(row),file=stream,flush=True)

