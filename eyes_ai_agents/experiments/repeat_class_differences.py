"""Consequences of tying only repeated offsets in the 22-cell W1/E2 passage."""
import itertools
import json
import hashlib
import random
from collections import Counter
from pathlib import Path
from stutter_cross_cut import components
here=Path(__file__).parent
src=here.parent/"data/corpus.json"
rows=json.loads(src.read_bytes())["full"]
assert sum(map(len,rows.values()))==1036
A=rows["W1"][30:52];B=rows["E2"][35:57];n=len(A)
assert all((A[i]==A[j])==(B[i]==B[j]) for i,j in itertools.combinations(range(n),2))
tied=[i for i in range(n) if A.count(A[i])>1]
free=[i for i in range(n) if i not in tied]
spans=[(i,j) for i,j in itertools.combinations(tied,2) if A[i]==A[j]]
patterns=[]
for values in itertools.product((-1,0,1),repeat=len(free)):
    diff=[0]*n
    for i,x in zip(free,values):diff[i]=x
    if all(sum(diff[i:j])==0 for i,j in spans):patterns.append(diff)
# Independent compact description of the entire signed-pattern set.
expected=set()
for pair in itertools.product((-1,0,1),repeat=2):
    for triple in itertools.product((-1,0,1),repeat=3):
        if sum(pair) or sum(triple):continue
        row=[0]*n;row[2:4]=pair;row[5:8]=triple;expected.add(tuple(row))
assert expected==set(map(tuple,patterns))
assert sorted(i for i in range(n) if any(sum(r[:i]) for r in patterns))==[3,6,7]
# Try fixed layouts that guarantee no doubles -- start with independent read
# positions for left1, give only head0 the other cut. A shared card chart
# must then assign each equality component consistently and injectively.
def try_key(diff,d,phase,layout):
    tape=[[x<0 for x in diff],[x>0 for x in diff]]
    phases=[]
    for start,flags in zip((0,phase),tape):
        z=start;zs=[]
        for bit in flags:zs.append(z);z=(z+1+d*bit)%83
        phases.append(zs)
    gs=components([(A[i],B[i],phases[1][i]-phases[0][i]) for i in tied])
    if not gs:return
    occ={}
    for ct,flags,zs in zip((A,B),tape,phases):
        for c,h,z in zip(ct,flags,zs):occ.setdefault(c,[]).append((z,h))
    groups=[]
    for rel in gs:
        if not any(c in occ for c in rel):continue
        pos=next(( (z-rel[c])%83 for c in rel for z,h in occ.get(c,()) if h),None)
        choices=[]
        for off in range(83) if pos is None else (pos,):
            if all(((head:=(r+off-z)%83) in layout and (head==0)==h)
                   for c,r in rel.items() for z,h in occ.get(c,())):
                slots={c:(r+off)%83 for c,r in rel.items()}
                choices.append((sum(1<<j for j in slots.values()),slots))
        if not choices:return
        groups.append(choices)
    def place(rest,used,chart):
        if not rest:return chart
        options=[[v for v in group if not v[0]&used] for group in rest]
        i=min(range(len(rest)),key=lambda j:len(options[j]))
        for bits,cards in options[i]:
            result=place(options[:i]+options[i+1:],used|bits,chart|cards)
            if result is not None:return result
    chart=place(groups,0,{})
    if chart is None:return
    empty=iter(sorted(set(range(83))-set(chart.values())))
    chart.update((c,next(empty)) for c in range(83) if c not in chart)
    root=sorted(chart,key=chart.get);words=[]
    for ct,start in zip((A,B),(0,phase)):
        deck=root[start:]+root[:start];word=[]
        for c in ct:
            h=deck.index(c);word.append(h);cut=1+d*(h==0)
            deck=deck[cut:]+deck[:cut]
        words.append(word)
    H=set(sum(words,[]))|{0}
    assert [int(y==0)-int(x==0) for x,y in zip(*words)]==diff
    assert all(words[0][i]==words[1][i] for i in tied)
    assert all((h-1-d*(h==0))%83 not in H for h in H)
    return dict(root=root,heads=sorted(H),delta=d,phase=phase,words=words,
                key_hash=hashlib.sha256(repr((root,sorted(H),d,phase)).encode()).hexdigest())

def run():
    rng=random.Random(1695)
    results=[]
    for diff in patterns:
        support=[i for i,x in enumerate(diff) if x]
        found=None
        for trial in range(1000):
            d=rng.randrange(1,82);phase=rng.randrange(83)
            # Random maximal nonadjacent subset containing the trigger head.
            H={0};slots=list(range(2,82));rng.shuffle(slots)
            for x in slots:
                if x!=(-1-d)%83 and (x-1)%83 not in H and (x+1)%83 not in H:H.add(x)
            found=try_key(diff,d,phase,H)
            if found:break
        results.append(dict(diff=diff,witness=found,attempts=trial+1))
    print("patterns",len(results),"physical",sum(r["witness"] is not None for r in results))
    print("physical by deviations",Counter(sum(x!=0 for x in r["diff"]) for r in results if r["witness"]))
    return results

if __name__=="__main__":
    result=run()
    files=(Path(__file__),here/"stutter_cross_cut.py",src)
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(records=result,free=free,tied=tied,scopes="W1[30,52) and E2[35,57), equality on repeated CT offsets only. Exact signed-count projection. Physical search 1000 seeded trials per pattern, common ring chart with free entry phases; only head0 triggers, ordinary left1.",hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
