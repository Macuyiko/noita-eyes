from pathlib import Path
from collections import Counter,defaultdict
import hashlib,itertools,json,math,random
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
KEY=HERE.parent/'three_slot_joint_partition/all_93.json'
CORPUS=ROOT/'data/corpus.json'
def bound(word,ct,z):
    slots=list(range(2*len(z)+1));m={}
    for u,c in zip(word,ct,strict=True):
        h,t,s=2*u+1,2*u+2,z[u];v=slots[h]
        assert m.setdefault(c,v)==v
        slots[h],slots[t],slots[s]=slots[s],slots[h],slots[t]
    assert len(set(m.values()))==len(m)
    return m
def symmetries(z):
    def tree(q):
        children=[(tree(2*u+1),tree(2*u+2)) for u,s in enumerate(z) if s==q]
        shapes=[(h[0],t[0]) for h,t in children]
        return tuple(sorted(shapes)),math.prod(h[1]*t[1] for h,t in children)*math.prod(math.factorial(n) for n in Counter(shapes).values())
    size=tree(0)[1];parents={(s-1)//2 for s in z if s}
    groups=defaultdict(list)
    for u,s in enumerate(z):
        if u not in parents:groups[s].append(u)
    groups=[v for v in groups.values() if len(v)>1]
    assert math.prod(math.factorial(len(v)) for v in groups)==size
    return size,{s for us in groups for u in us for s in (2*u+1,2*u+2)}
def transport(a,b,fixed):
    return {s:(b[c],c) for c,s in a.items() if c in b and s in fixed and b[c] in fixed}
def conflicts(A,B):
    failures=[]
    for x in A.keys()&B.keys():
        y,ca=A[x];z,cb=B[x]
        if y in B and z in A and B[y][0]!=A[z][0]:
            failures.append(dict(start=x,ab=[y,B[y][0]],ba=[z,A[z][0]],labels=[ca,B[y][1],cb,A[z][1]]))
    return failures
def main():
    key=json.loads(KEY.read_bytes());rows=json.loads(CORPUS.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    z=key['recipe'];group,moving=symmetries(z);fixed=set(range(83))-moving
    maps={p:bound(key['panels'][p]['word'],ct,z) for p,ct in rows.items()}
    for p,m in maps.items():assert all(key['panels'][p]['deck'][s]==c for c,s in m.items())
    cut={};dihedral={};squares={}
    for a,b in itertools.combinations(rows,2):
        trans=transport(maps[a],maps[b],fixed)
        still=[(x,c) for x,(y,c) in trans.items() if x==y]
        shifted=[(x,y,c) for x,(y,c) in trans.items() if x!=y]
        if still and shifted:cut[a+'-'+b]=[still[0],shifted[0]]
        if len(still)>=2 and shifted:dihedral[a+'-'+b]=[still[:2],shifted[0]]
    for a in rows:
        for b,c in itertools.combinations([p for p in rows if p!=a],2):
            A=transport(maps[a],maps[b],fixed);B=transport(maps[a],maps[c],fixed)
            fail=conflicts(A,B)
            if fail:squares['-'.join([a,b,c])]=fail
    rng=random.Random(1004)
    for n in range(3,14):
        for _ in range(20):
            reset=rng.sample(range(n),n);decks=[];power=list(range(n))
            for k in range(3):
                for _ in range(rng.randrange(1,8)):power=[reset[j] for j in power]
                decks.append({c:power[c] for c in range(n) if rng.randrange(5)>0})
            f=set(range(n));assert not conflicts(transport(decks[0],decks[1],f),transport(decks[0],decks[2],f))
    result=dict(symmetries=group,fixed=sorted(fixed),cut=cut,dihedral=dihedral,squares=squares,
                hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (CORPUS,KEY,Path(__file__))})
    (HERE/'result.json').write_text(json.dumps(result,indent=2))
    print(group,len(fixed),len(cut),len(dihedral),len(squares))
    for trio,ob in squares.items():
        if trio.startswith('E2-'):print(trio,ob[:1]);break
if __name__=='__main__':main()
