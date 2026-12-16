"""Independent forward-state and glibc reference checks against native scan totals."""
import json,sys,tempfile
from hashlib import sha256
from pathlib import Path
from pair_seed_calendar import SRC,PANEL_ORDER,EDGES,plant,scan,serialize,rng

def reference(seed):
    word=(seed or 1)
    state=[word]
    if word>=2**31:word-=2**32
    for _ in range(30):
        hi=abs(word)//127773 * (-1 if word<0 else 1)
        word=16807*(word-hi*127773)-2836*hi
        if word<0:word+=2147483647
        state.append(word)
    f,r=3,0
    for step in range(310+94):
        state[f]=(state[f]+state[r]) % (1<<32)
        if step>=310:yield state[f]//2
        f=(f+1)%31;r=(r+1)%31


def read(row,start,chart,root):
    deck=root[:]
    for i,c in enumerate(row[start:]):
        v=chart[c]
        if v<78:
            a,b=sorted(deck.index(x) for x in EDGES[v])
            if a==0:return i
            deck[0],deck[a],deck[b]=deck[a],deck[b],deck[0]
    return len(row)-start


def main():
    exe=Path(sys.argv[1]).resolve();p=json.loads(SRC.read_bytes())['full']
    rows=[p[k] for k in PANEL_ORDER]
    spans=[(0,128),(2147483616,2147483712),(4294967200,4294967296),(1567890080,1567890180)]
    with tempfile.TemporaryDirectory() as tmp:
        a,b=[Path(tmp)/s for s in ('a','b')]
        synthetic=plant(rows,1567890123,6)
        a.write_bytes(serialize(rows));b.write_bytes(serialize(synthetic))
        for lo,hi in spans:
            actual,hits=scan(exe,a,b,lo,hi)
            counts={k:[0]*5 for k in actual}
            for seed in range(lo,hi):
                nums=list(reference(seed)); stream=rng(seed)
                assert nums==[next(stream) for i in nums]
                order=list(range(83));deck=list(range(13))
                for i,n in zip(range(82,0,-1),nums):
                    j=n%(i+1);order[i],order[j]=order[j],order[i]
                for i,n in zip(range(12,0,-1),nums[82:]):
                    j=n%(i+1);deck[i],deck[j]=deck[j],deck[i]
                for d,corpus in enumerate((rows,synthetic)):
                    for v in range(8):
                        chart=[order.index(i) for i in range(83)] if v&4 else order
                        start=v&1;root=deck if v&2 else list(range(13))
                        lengths=[read(row,start,chart,root) for row in corpus]
                        complete=[n==len(r)-start for n,r in zip(lengths,corpus)]
                        funnel=[lengths[0]>=24,lengths[0]>=50,complete[0],all(complete[:2]),all(complete)]
                        counts[d,v]=[x+y for x,y in zip(counts[d,v],funnel)]
            assert counts==actual
    report=dict(spans=spans,verified=sum(hi-lo for lo,hi in spans),reference='https://codebrowser.dev/glibc/glibc/stdlib/random_r.c.html',
                hashes={f.name:sha256(f.read_bytes()).hexdigest() for f in (SRC,Path(__file__),Path(__file__).with_name('pair_seed_calendar.py'),exe)})
    Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=1))
    print(report['verified'])

if __name__=='__main__':main()
