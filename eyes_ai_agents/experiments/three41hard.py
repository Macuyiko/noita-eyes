from three41sat import *
from three41retry import retry
import os,sys
F=Path(__file__)
def work(job):
    idx,g,h,rs,tag=job
    out=retry((idx,g,[h],rs,137,30000))
    if out[3][0]=='True':
        full=solve((idx,g,[h],rs,40000,None))
        return idx,g,h,tag,out[3][0],out[4],full[3][0]
    return idx,g,h,tag,out[3][0],out[4]
def main():
    rows=list(json.loads(C.read_bytes())['full'].values())
    old=P.with_name('three41rest.jsonl')
    info=P.with_name('three41.json')
    order=json.loads(info.read_bytes())['order']
    ctrl=[r[:1]+sum((r[1+16*j:17+16*j] for j in order),[])+r[97:] for r in rows]
    stored=F.with_suffix('.jsonl')
    done=set()
    if stored.exists():done={(idx,str(g),h) for idx,g,h,*_ in map(json.loads,stored.read_text().splitlines())}
    jobs=[];checks=[]
    records=old.read_bytes().splitlines(keepends=True)
    records=[json.loads(line) for line in records if line.endswith(b'\n')]
    for idx,g,hs,vs in records:
        if idx<0:continue
        rs=[r[idx%2:] for r in (rows if idx<2 else ctrl)]
        for h,v in zip(hs,vs,strict=True):
            if (idx,str(g),h) in done:continue
            if v=='None':jobs.append((idx,g,h,rs,'cap'))
            elif v=='False':checks.append((idx,g,h,rs,'check'))
    rng=random.Random(2124)
    if not done:
        samples=rng.sample(checks,10)
        for idx,g,h,rs,_ in samples:
            a,b=expand(*g)
            heads=[x for x in range(83) if h>>x&1]
            flags=[rng.choice([k for k,m in enumerate((a,b)) if m[x] not in heads]) if x in heads else 0 for x in range(83)]
            deck=rng.sample(range(83),83)
            fake=[]
            for row in rs:
                st=deck[:];out=[]
                for x in rng.choices(heads,k=len(row)):
                    out.append(st[x]);orig=st[:]
                    for u,v in enumerate((a,b)[flags[x]]):st[v]=orig[u]
                fake.append(out)
            assert type(solve((idx,g,[h],fake,30000,(deck,flags)))[3][0])==list
        F.with_suffix('.controls.json').write_text(json.dumps(dict(seed=2124,records=len(records),sample=[(i,g,h) for i,g,h,rs,t in samples],hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (C,F,P,info,F.with_name('three41retry.py'))})))
        jobs=samples+jobs
    print(len(jobs),'queued',flush=True)
    counts=Counter()
    with stored.open('a') as f,ProcessPoolExecutor(5) as pool:
        for record in pool.map(work,jobs):
            print(json.dumps(record),file=f,flush=True)
            counts[record[3],record[4]]+=1
            if counts.total()%25==0:print(counts,flush=True)
    print(counts)
if __name__=='__main__':main()
