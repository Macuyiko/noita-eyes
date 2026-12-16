from pathlib import Path
import sys,random,json,hashlib,itertools
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sys.path.insert(0,str(ROOT))
from eyes import load_corpus
spec=[(6,68,7,71,34),(1,29,2,34,28),(2,39,2,74,32)]
def gaps(rows):
    G=set()
    for r in rows:
        prev={}
        for t,c in enumerate(r):
            if c in prev:G.add((c,tuple(sorted(set(r[prev[c]+1:t])))))
            prev[c]=t
    return sorted(G,key=lambda g:len(g[1]))
def rules():
    seen=set()
    for coord,d in enumerate([25,5,1]):
        for mask in range(2,32,2):
            bank=frozenset(c for c in range(83) if mask>>(c//d%5)&1)
            if not bank or bank in seen:continue
            seen.add(bank)
            yield (coord,mask),bank
def first_hit(rows,bank):
    a=set();b=set()
    for r in rows:
        x=next((c for c in r if c in bank),None);y=next((c for c in r if c not in bank),None)
        a.add(x);b.add(y)
    return sorted(bank-a),sorted(set(range(83))-bank-b)
def failures(G,bank):
    return sum(all((y in bank)!=(c in bank) for y in ys) for c,ys in G)
def run():
    result={};R=list(rules())
    for begin in (0,1):
        rows=[r[begin:] for r in load_corpus().values()];G=gaps(rows);scores=[]
        for rule,bank in R:
            scores.append([rule,len(bank),failures(G,bank),list(map(len,first_hit(rows,bank)))])
        rng=random.Random(1041);best=[];p=list(range(83))
        for _ in range(256):
            rng.shuffle(p)
            # Same chart scan on global label relabelings. Apply the permutation to the banks.
            best.append(min(failures(G,{p[c] for c in bank}) for _,bank in R))
        result[begin]=dict(rules=scores,null_min=best)
        print(begin,sorted(scores,key=lambda x:x[2])[:5],min(best),max(best))
    (HERE/'digits.json').write_text(json.dumps(result))
if __name__=='__main__':run()
