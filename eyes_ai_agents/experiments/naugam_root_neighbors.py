"""Run full-corpus neighbor filtering with matched physical controls."""
import hashlib
import json
import random
import subprocess
import tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def control(rows,d,s,k):
    rng=random.Random(1906)
    root=rng.sample(range(83),83);children={};used={};out=[]
    for row in rows:
        deck=root.copy();word=[];prefix=()
        for c in row:
            child=prefix+(c,)
            if child not in children:
                choices=set(range(k))-used.setdefault(prefix,set())
                h=rng.choice(sorted(choices));children[child]=h;used[prefix].add(h)
            h=children[child];prefix=child
            word.append(deck[h]);j=(h+d)%83;deck[h],deck[j]=deck[j],deck[h]
            deck=deck[-s:]+deck[:-s]
        out.append(word)
    return out,root

def local_certificate(row):
    # Independent forward check: enumerate every available input at each read.
    motif=row[88:109]
    def trace(k,wild=None):
        positions=set(range(83));hits=[]
        for t,c in enumerate(motif):
            feasible=set()
            post=set()
            for x in positions:
                for h in range(k):
                    if t!=wild and (c==11)!=(h==x):continue
                    feasible.add(x);other=(h+2)%83
                    u=other if x==h else h if x==other else x
                    post.add((u+39)%83)
            if c==11:hits.append(len(feasible))
            positions=post
        return hits,bool(positions)
    assert [i+88 for i,c in enumerate(motif) if c==11]==[88,94,96,108]
    minimum=next(k for k in range(41,84) if trace(k)[1])
    full=(1<<83)-1
    def rotate(x,d):
        d%=83
        return ((x<<d)|(x>>(83-d)))&full
    failed=0
    for d in range(1,83):
        for s in range(83):
            guard=(d+s)%83;k=min(guard,83-guard)
            if k<9:continue
            heads=(1<<k)-1;partner=rotate(heads,d);possible=full
            for c in reversed(motif):
                possible=rotate(possible,-d-s)&heads if c==11 else rotate(possible,-s)|(rotate(possible,d-s)&partner)
            failed+=not possible
    return dict(grid_excluded=failed,raw_hits=[88,94,96,108],feasible_counts=trace(41)[0],minimum_width=minimum,
                omit_one_hit=[trace(41,t)[1] for t,c in enumerate(motif) if c==11])


if __name__=='__main__':
    source=ROOT/'data/corpus.json'
    rows=list(json.loads(source.read_bytes())['full'].values())
    sets={'target':rows};plants={}
    for d,s,k in [(2,39,41),(30,11,37)]:
        n=f'{d}/{s}';sets[n],root=control(rows,d,s,k)
        plants[n]=dict(root=root,K=k,input_sha256=hashlib.sha256(json.dumps(sets[n]).encode()).hexdigest())
    cs=Path(__file__).with_name('NaugamRootNeighbors.cs')
    with tempfile.TemporaryDirectory() as work:
        tmp=Path(work)
        (tmp/'Program.cs').write_bytes(cs.read_bytes())
        (tmp/'scan.csproj').write_text('<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><OutputType>Exe</OutputType><TargetFramework>net9.0</TargetFramework><ImplicitUsings>enable</ImplicitUsings></PropertyGroup></Project>')
        (tmp/'input.json').write_text(json.dumps(sets))
        subprocess.run(['dotnet','run','--configuration','Release','--project',str(tmp/'scan.csproj'),'--',str(tmp/'input.json'),str(tmp/'out.json')],check=True)
        result=json.loads((tmp/'out.json').read_bytes())
    for name in plants:assert result[name][name]=='survives'
    cert=local_certificate(json.loads(source.read_bytes())['full']['W3'])
    assert cert['feasible_counts']==[41,28,25,0] and cert['minimum_width']==44
    path=Path(__file__)
    path.with_suffix('.json').write_text(json.dumps(dict(results=result,plants=plants,local_certificate=cert,frame='common reset before raw0; all cells; maximal guard width for each pair',hashes={p.name:sha(p) for p in (source,cs,path)})))
