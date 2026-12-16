"""Run finite glibc timestamp scans; independent forward-encrypted controls."""
import concurrent.futures
import hashlib
import itertools
import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

HERE=Path(__file__).resolve().parent
SRC=HERE.parent/'data/corpus.json'
EDGES=list(itertools.combinations(range(13),2))
PANEL_ORDER=('E1','W1','E2','W2','E3','W3','E4','W4','E5')
CALENDAR=(1483228800,1609459200)
PLANTED_SEED=1567890123


def rng(seed):
    a=[seed or 1]
    signed=a[0] if a[0]<2**31 else a[0]-2**32
    a.append((signed*16807)%2147483647)
    while len(a)<31:a.append(a[-1]*16807%2147483647)
    j=0
    for t in range(310):
        k=(j+3)%31
        a[k]=(a[k]+a[j])&0xffffffff
        j=(j+1)%31
    while True:
        k=(j+3)%31
        a[k]=(a[k]+a[j])&0xffffffff
        yield a[k]>>1
        j=(j+1)%31


def shuffled(n,stream):
    items=list(range(n))
    for k in range(n-1,0,-1):
        j=next(stream)%(k+1)
        items[k],items[j]=items[j],items[k]
    return items


def plant(rows,seed,variant):
    stream=rng(seed)
    chart=shuffled(83,stream)
    if variant&4:chart=[chart.index(i) for i in range(83)]
    next_deck=shuffled(13,stream)
    root=next_deck if variant&2 else list(range(13))
    pr=random.Random(2038)
    template=[pr.randrange(71) for _ in range(26)]
    out=[]
    for row in rows:
        d=root.copy();ct=[]
        if variant&1:ct.append(pr.randrange(83))
        while len(ct)<len(row):
            i=len(ct)
            cmd=template[i] if 1<=i<24 else pr.randrange(71)
            if cmd>=66:id=78+cmd-66
            else:
                a,b=list(itertools.combinations(range(1,13),2))[cmd]
                id=EDGES.index(tuple(sorted((d[a],d[b]))))
                d[0],d[a],d[b]=d[a],d[b],d[0]
            ct.append(chart.index(id))
        out.append(ct)
    return out


def serialize(rows):
    return ''.join(f"{len(r)} "+' '.join(map(str,r))+'\n' for r in rows).encode()


def scan(exe,left,right,lo,hi):
    result=subprocess.run([exe,left,right,str(lo),str(hi)],check=True,text=True,capture_output=True)
    stats={};hits=[]
    for row in result.stdout.splitlines():
        tag,*vals=row.split()
        d,v,*rest=map(int,vals)
        if tag=='S':stats[d,v]=rest
        else:
            assert tag=='H'
            hits.append((d,v,rest[0]))
    assert len(stats)==16
    return stats,hits


def main():
    exe=Path(sys.argv[1]).resolve();rows=[json.loads(SRC.read_bytes())['full'][m] for m in PANEL_ORDER]
    assert next(rng(1))==1804289383
    full=len(sys.argv)>2 and sys.argv[2]=="--full"
    with tempfile.TemporaryDirectory() as folder:
        actual=Path(folder)/'a';synthetic=Path(folder)/'b';actual.write_bytes(serialize(rows))
        gates=[]
        for v in range(8):
            seed=(2**32-512 if full else 50003)+v*7
            synthetic.write_bytes(serialize(plant(rows,seed,v)))
            stats,hits=scan(exe,actual,synthetic,seed-128,seed+128)
            assert (1,v,seed) in hits
            gates.append(dict(v=v,seed=seed,hits=hits))
        synthetic.write_bytes(serialize(plant(rows,PLANTED_SEED,6)))
        ranges=[(0,65536),CALENDAR,(1792547164,1792547165)]
        if full:ranges=[(0,2**32)]
        block=2000000 if full else 500000
        chunks=[(i,min(i+block,hi)) for lo,hi in ranges for i in range(lo,hi,block)]
        total={(d,v):[0]*5 for d in range(2) for v in range(8)}
        hits=[]
        with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
            jobs=[pool.submit(scan,exe,actual,synthetic,lo,hi) for lo,hi in chunks]
            for i,job in enumerate(concurrent.futures.as_completed(jobs),1):
                stats,found=job.result()
                hits.extend(found)
                for k,values in stats.items():total[k]=[x+y for x,y in zip(total[k],values)]
                if i%50==0:print(i,'/',len(chunks),flush=True)
        assert (1,6,PLANTED_SEED) in hits
        report=dict(ranges=ranges,num_seeds=sum(hi-lo for lo,hi in ranges),gates=gates,planted_seed=PLANTED_SEED,
                    planted_sha256=hashlib.sha256(synthetic.read_bytes()).hexdigest(),hits=sorted(hits),
                    stages=['E1 first24','E1 first50','all E1','all E1 and W1','all nine'],
                    stats={str(k):v for k,v in total.items()},coords='raw0 or raw1 to panel end. Exact common reset. Fully exposed; first panel preliminary screen, remaining panels confirm. v=4*inverse+2*shuffled_root+skip_header.',
                    hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (SRC,Path(__file__),HERE/'pair_seed_calendar.c',exe)})
        result_path=Path(__file__).with_name('pair_seed_all32.json' if full else 'pair_seed_calendar.json')
        result_path.write_text(json.dumps(report,indent=1))
        print(report['hits'],report['num_seeds'],flush=True)


if __name__=='__main__':main()
