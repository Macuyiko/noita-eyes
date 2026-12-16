"""Independent five-card exhaustive oracle and shortest single-eye certificate."""
import hashlib
import itertools
import json
from pathlib import Path
from short_clock_run_cover import ROOT,feasible,types


def pattern(seq):
    table={}
    return tuple(table.setdefault(c,len(table)) for c in seq)


def main():
    seen=set()
    for perm in itertools.permutations(range(5)):
        if any(perm[x]!=x and perm[perm[x]]!=x and perm[perm[perm[x]]]!=x for x in range(5)):continue
        for size in (1,2):
            for H in itertools.combinations(range(5),size):
                if any(perm[x] in H for x in H):continue
                for word in itertools.product(H,repeat=5):
                    deck=list(range(5))
                    ct=[]
                    for x in word:
                        ct.append(deck[x])
                        deck=[deck[j] for j in perm]
                    seen.add(pattern(ct))
    patterns={pattern(w) for w in itertools.product(range(5),repeat=5)}
    inventory={x:5//x[0] for x in types(3)}
    assert all(feasible(w,inventory,5)==(w in seen) for w in patterns)
    source=ROOT/'data/corpus.json'
    witnesses=[]
    for name,row in json.loads(source.read_text())['full'].items():
        for c in set(row):
            ts=[i for i in range(1,len(row)) if row[i]==c]
            for a in range(len(ts)):
                for b in range(a+1,len(ts)):
                    local=ts[a:b+1]
                    if all(any((u-t)%n in (1,n-1) for t,u in itertools.combinations(local,2)) for n in range(2,8)):
                        witnesses.append((local[-1]-local[0]+1,name,c,local))
                        break
    path=Path(__file__)
    verified=dict(tiny_checked=len(patterns),tiny_pass=len(seen),shortest=sorted(witnesses)[:2],hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,path,path.with_name('short_clock_run_cover.py'))})
    path.with_suffix('.json').write_text(json.dumps(verified))
    print(verified)
if __name__=='__main__':main()
