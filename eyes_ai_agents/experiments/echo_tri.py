"""Conditional scan of long then short (or short then long) returns."""
from pathlib import Path
import sys
strata="--rows" in sys.argv
import random,json,hashlib,itertools,collections
P=Path(__file__);C=P.parents[1]/'data/corpus.json'
D=json.loads(C.read_bytes())['full']
seed=2207;rng=random.Random(seed)
windows={'E1':[(0,50)],'W1':[(0,96)],'E2':[(0,106)],'E4':[(0,43),(57,102)],'E5':[(0,43),(58,103)],'W4':[(0,25),(34,105)],'W2':[(0,35)],'W3':[(0,40)],'E3':[(0,41)]}
def near(r):
    return [(i,j)for i,x in enumerate(r) for j in range(i+1,min(i+11,len(r))) if x==r[j]]
def free(k,r):
    fixed=set(itertools.chain.from_iterable(near(r)))
    for a,b in windows[k]:fixed.update(range(a,b))
    return sorted(set(range(len(r)))-fixed)
M={k:free(k,r) for k,r in D.items()}
def walk(data):
    out={}
    for k,row in data.items():
        m=M[k];r=out[k]=row[:]
        if len(m)<2:continue
        for a,b in zip(rng.choices(m,k=len(m)*6),rng.choices(m,k=len(m)*6)):
            if a==b or (strata and a//26!=b//26):continue
            u,v=r[a],r[b]
            r[a],r[b]=v,u
            if (v in r[max(0,a-10):a] or v in r[a+1:a+11] or u in r[max(0,b-10):b] or u in r[b+1:b+11]):r[a],r[b]=u,v
        assert sorted(r)==sorted(row) and near(r)==near(row)
    return out
def scan(data):
    hits=collections.defaultdict(dict)
    for k,r in data.items():
        for i,j in near(r):
            for z in range(max(0,j-40),i-10):
                if r[z]==r[i]:hits[i-z,j-i][k]=z
            for z in range(j+11,min(i+41,len(r))):
                if r[z]==r[i]:hits[j-i,z-j][k]=z
    return hits
def brute(data):
    out=collections.defaultdict(set)
    for k,r in data.items():
        for a,b,c in itertools.combinations(range(len(r)),3):
            if c-a<=40 and min(b-a,c-b)<=10<max(b-a,c-b) and r[a]==r[b]==r[c]:out[b-a,c-b].add(k)
    assert out=={g:set(v) for g,v in scan(data).items()}
def calls(data,h):
    proposals=collections.defaultdict(set)
    for (a,b),donors in h.items():
        if len(donors)<2:continue
        for k,r in data.items():
            if len(donors)-int(k in donors)<2:continue
            for i,j in near(r):
                if a==j-i:z=j+b
                elif b==j-i:z=i-a
                else:continue
                if z in M[k]:proposals[k,z].add(r[i])
    return [(k,z,next(iter(v)),data[k][z]) for (k,z),v in proposals.items() if len(v)==1]
def stats(data):
    h=scan(data)
    c=calls(data,h)
    return [len(c),sum(x==y for k,z,x,y in c),len(h.get((25,6),{})),max(map(len,h.values()),default=0),max([len(v)-len(fixed.get(g,[])) for g,v in h.items()] or [0]),max([len(v)-1 for g,v in h.items() if len(fixed.get(g,[]))==1] or [0])]
if __name__=='__main__':
    brute(D)
    fake={k:list(range(41)) for k in D}
    for r in fake.values():r[25]=r[31]=r[0]
    brute(fake);assert len(scan(fake)[25,6])==9
    fixed={g:[k for k,z in v.items() if z not in M[k]] for g,v in scan(D).items()}
    print(calls(D,scan(D)));obs=stats(D);hub=walk(D);brute(hub)
    samples=[stats(walk(hub)) for _ in range(2000)]
    hist=[dict(collections.Counter(v))for v in zip(*samples)]
    print(obs,hist,scan(D)[25,6],fixed[25,6],{k:len(v)for k,v in M.items()})
    P.with_name('echo_tri_rows.json' if strata else 'echo_tri.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [P,C]},calls=calls(D,scan(D)),rows=strata,seed=seed,coordinates='raw zero-based all nine, half-open',frozen=windows,movable=M,hits={str(k):v for k,v in scan(D).items()},fixed={str(k):v for k,v in fixed.items()},obs=obs,hist=hist,samples=samples))+'\n')



