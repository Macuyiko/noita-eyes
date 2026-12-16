"""Minimum transposition cost between the two label maps at one changed input."""
from itertools import permutations
import json
import hashlib
from pathlib import Path
import random

ROOT=Path(__file__).resolve().parents[1]


def partial(pairs):
    pairs=list(pairs)
    f=dict(pairs)
    if len(f)!=len(set(f.values())) or any(f[x]!=y for x,y in pairs):
        return None
    return f


def solve(pairs,edit,n,cap):
    left=partial(pairs[:edit])
    right=partial(pairs[edit+1:])
    if left is None or right is None:
        return None
    x,y=pairs[edit]
    def visit(before,mark,depth):
        # before = Q*left, mark = Q(y). Extend to after = Q*f.
        conflict=None
        for u,v in before.items():
            if u in right and right[u]!=v:
                conflict=(v,[right[u]])
                break
        if conflict is None:
            back={v:u for u,v in right.items()}
            for u,v in before.items():
                if v in back and back[v]!=u:
                    conflict=(v,range(n))
                    break
        if conflict is None:
            merged=before|right
            if x in before and before[x]==mark:
                return None
            if x in right and right[x]==mark:
                conflict=(mark,range(n))
            elif x not in merged and mark not in merged.values() and len(merged)==n-1:
                # Only one possible image for x. A future change could release
                # another image by making two entries agree on one source,
                # but the union of source sets has fixed size.
                conflict=(mark,range(n))
            else:
                return []
        if not depth:
            return None
        a,choices=conflict
        for b in choices:
            if a==b:
                continue
            def swap(v):
                return b if v==a else a if v==b else v
            ans=visit({u:swap(v) for u,v in before.items()},swap(mark),depth-1)
            if ans is not None:
                return [(a,b)]+ans
        return None
    for depth in range(cap+1):
        answer=visit(left,y,depth)
        if answer is not None:
            return answer
    return None


def brute(pairs,e,n):
    x,y=pairs[e]
    perms=list(permutations(range(n)))
    left=[p for p in perms if p[x]!=y and all(p[a]==b for a,b in pairs[:e])]
    right=[p for p in perms if all(p[a]==b for a,b in pairs[e+1:])]
    best=None
    for p in left:
        for r in right:
            q=dict(zip(p,r))
            seen=set();cost=0
            for a in q:
                if a in seen:continue
                seen.add(a);a=q[a]
                while a not in seen:
                    seen.add(a);cost+=1;a=q[a]
            best=cost if best is None else min(best,cost)
    return best


def run():
    rng=random.Random(1420)
    for case in range(300):
        n=3+case%2
        pairs=[(rng.randrange(n),rng.randrange(n)) for _ in range(rng.randrange(2,9))]
        e=rng.randrange(len(pairs))
        got=solve(pairs,e,n,n-1)
        assert (None if got is None else len(got))==brute(pairs,e,n),(pairs,e,got)
    src=ROOT/'data/corpus.json'
    rows=json.loads(src.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    def scan(row):
        pairs=list(zip(rows['E4'][57:98],row,strict=True))
        out={}
        for i in range(len(pairs)):
            w=solve(pairs,i,83,4)
            if w is not None:out[i+57]=w
        return out
    row=rows['E5'][58:99]
    def fits67(start,end):
        pairs=list(zip(rows['E4'][start:end],rows['E5'][start+1:end+1],strict=True))
        return solve(pairs,67-start,83,2) is not None
    left=dict(zip(rows['E4'][57:67],rows['E5'][58:68]))
    right=dict(zip(rows['E4'][68:98],rows['E5'][69:99]))
    # Q(75)=70 and Q(8)!=8. Exhaust the two possible cycle structures
    # of a permutation at transposition distance two satisfying these facts.
    corrections=[]
    for z in range(83):
        if z in (8,70,75):continue
        corrections.append({75:70,70:75,8:z,z:8})
    corrections.append({75:70,70:8,8:75})
    allowed=[]
    for q in corrections:
        before={x:q.get(y,y) for x,y in left.items()}
        merged=partial([*before.items(),*right.items()])
        if merged is not None and merged[26]!=q.get(54,54):
            allowed.append(q)
    # Independent physical model: two rows differ by one transposition.
    # Give both copies arbitrary entry decks, and change one input class.
    for _ in range(40):
        n=9
        row0=list(range(n));rng.shuffle(row0)
        row1=row0.copy();row1[0],row1[1]=row1[1],row1[0]
        text=rng.choices(range(n),k=20);edit=rng.randrange(len(text))
        streams=[]
        for branch in range(2):
            deck=rng.sample(range(n),n);stream=[]
            for i,h in enumerate(text):
                if branch and i==edit:h=1 if h%2==0 else 0
                stream.append(deck[h])
                deck=[deck[k] for k in (row1 if h%2 else row0)]
            streams.append(stream)
        assert solve(list(zip(*streams)),edit,n,1) is not None
    return dict(target=scan(row),rotated=scan(row[1:]+row[:1]),oracles=300,physical_plants=40,
                allowed_at_67=allowed,left_extension=fits67(56,98),right_extension=fits67(57,99),
                coords='E4 raw[57:98), E5 raw[58:99), edit indexed in E4. retrospective',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [src,Path(__file__)]})


if __name__=='__main__':
    r=run()
    print({k:[i for i,s in r['target'].items() if len(s)==k] for k in range(5)})
    Path(__file__).with_suffix('.json').write_text(json.dumps(r,indent=2))
