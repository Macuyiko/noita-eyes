"""Private per-panel affine clocks on the physical row-pair grid."""
import hashlib
import itertools
import json
from pathlib import Path
import random
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from eyes import parse_transcription
N=83
FULL=(1<<N)-1
def rot(x,k):
    k%=N
    return ((x<<k)|(x>>(N-k)))&FULL

def horizontal(line,col,mode,last):
    if line%2==0 or mode==0:return col
    edge=(0,0,25,last[line])[mode]
    return edge-col

def profile(row,coordinates,stride,snake):
    last=dict(coordinates)
    by={}
    for c,(line,col) in zip(row,coordinates):
        phase=(line*stride+horizontal(line,col,snake,last))%N
        by[c]=by.get(c,0)|(1<<phase)
    if any(v&rot(v,1) for v in by.values()):return None
    return by

def options(a,b):
    # Legal additive offsets of b relative to a.
    forbidden=0
    for c in a.keys() & b.keys():
        near=rot(a[c],1)|rot(a[c],-1)
        v=b[c]
        while v:
            bit=v&-v;v-=bit
            forbidden|=rot(near,1-bit.bit_length())
        if forbidden==FULL:break
    return FULL^forbidden

def solve(rows,coordinates,cap=200000):
    from functools import lru_cache
    models=[]
    for row,coords in zip(rows,coordinates):
        local={}
        for stride,snake in itertools.product(range(N),range(4)):
            m=profile(row,coords,stride,snake)
            if m is not None:local[stride,snake]=m
        models.append(local)
    @lru_cache(maxsize=200000)
    def pair(i,a,j,b):return options(models[i][a],models[j][b])
    order=sorted(range(len(rows)),key=lambda i:len(models[i]))
    nodes=0
    def search(depth,assigned):
        nonlocal nodes
        nodes+=1
        if nodes>cap:raise TimeoutError
        if depth==len(order):return assigned
        i=order[depth]
        for a in models[i]:
            allowed=1 if not assigned else FULL
            for j,b,s in assigned:
                allowed &=rot(pair(j,b,i,a),s)
                if not allowed:break
            while allowed:
                bit=allowed&-allowed;allowed-=bit
                ans=search(depth+1,assigned+[(i,a,bit.bit_length()-1)])
                if ans is not None:return ans
        return None
    try:
        witness=search(0,[])
        status='unsat' if witness is None else 'sat'
    except TimeoutError:
        status='unknown';witness=None
    if witness:
        palettes=[set() for _ in range(N)]
        for i,(stride,snake),s in witness:
            last=dict(coordinates[i])
            for c,(r,k) in zip(rows[i],coordinates[i]):
                palettes[(s+stride*r+horizontal(r,k,snake,last))%N].add(c)
        assert all(not(x & palettes[(i+1)%N]) for i,x in enumerate(palettes))
    return dict(local=[len(x) for x in models],order=order,nodes=nodes,status=status,witness=witness)

def main():
    corpus=ROOT/'data/corpus.json';raw=ROOT/'data/raw/messages.txt'
    data=json.loads(corpus.read_bytes());parsed,positions=parse_transcription()
    assert parsed==data['full']
    rows=[parsed[n][1:] for n in data['names']]
    coords=[]
    for n in data['names']:
        coord=[(min(r for r,c in tri)//2,t%26) for t,tri in enumerate(positions[n])]
        assert all(r==t//26 for t,(r,c) in enumerate(coord))
        coords.append(coord[1:])
    rng=random.Random(1885)
    plant=[];key=[]
    for coord in coords:
        stride=rng.randrange(83); s=rng.randrange(83);snake=rng.randrange(2)
        key.append([stride,s,snake])
        plant.append([(s+stride*r+(-k if snake and r%2 else k)+2*rng.randrange(20))%83 for r,k in coord])
    gate=solve(plant,coords)
    assert gate['status']=='sat'
    control=[]
    for row in rows:
        names=rng.sample(range(83),83);control.append([names[x] for x in row])
    target=solve(rows,coords)
    core=target['order'][:]
    for i in reversed(core[:]):
        ids=[j for j in core if j!=i]
        if ids and solve([rows[j] for j in ids],[coords[j] for j in ids])['status']=='unsat':
            core=ids
    proper={}
    for i in core:
        ids=[j for j in core if i!=j]
        proper[data['names'][i]]=solve([rows[j] for j in ids],[coords[j] for j in ids])
    return dict(target=target,core=[data['names'][i] for i in core],dropping=proper,control=solve(control,coords),gate=gate,keyHash=hashlib.sha256(json.dumps(key).encode()).hexdigest(),
        frame='raw [1,end), 26 cells per complete row pair, per-panel offset/stride; row direction fixed or odd rows reverse about column 0,25 or actual final column; common 83-phase tables with neighboring palettes disjoint',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (corpus,raw,ROOT/'eyes.py',Path(__file__))})

if __name__=='__main__':print(json.dumps(main()))
