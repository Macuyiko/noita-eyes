from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import hashlib, json, random
import sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from eyes import load_corpus, pattern
ROWS=load_corpus()
MOTIF=pattern(ROWS["E2"][45:54])
def anchors(row):
    return [i for i in range(len(row)-8) if pattern(row[i:i+9])==MOTIF]
def slots(block,short):
    fixed={n:{0} for n in ROWS}
    triples=defaultdict(list)
    for n,r in ROWS.items():
        for i,x in enumerate(r):
            for j in range(max(0,i-short),i):
                if x==r[j]:fixed[n].update((i,j))
        for i in range(len(r)-2):triples[tuple(r[i:i+3])].append((n,i))
        for i in anchors(r):fixed[n].update(range(i,i+9))
    for hits in triples.values():
        if len(hits)>1:
            for n,i in hits:fixed[n].update(range(i,i+3))
    for n,i,end in [('W1',29,57),('E2',34,62),('E4',68,102),('W4',71,105)]:
        fixed[n].update(range(i,end))
    groups={}
    for n,row in ROWS.items():
        lengths=defaultdict(list)
        i=0
        while i<len(row):
            if i in fixed[n]:i+=1;continue
            start=i
            while i<len(row) and i not in fixed[n] and i-start<block:i+=1
            lengths[i-start].append(start)
            i+=1
        groups[n]=lengths
    return groups

def score(row,a,b):
    # Try every left extent; grow the right extent to the first incompatible pair.
    best=-1
    for left in range(a,-1,-1):
        f={};inv={};r=0
        for i in range(left,len(row)-(b-a)):
            x,y=row[i],row[i+b-a]
            if f.get(x,y)!=y or inv.get(y,x)!=x:break
            r+=x in f
            f[x]=y;inv[y]=x
            if i>=a+8:best=max(best,r-(9-len(set(MOTIF))))
        else:continue
        if i<a+8:break
    return best

def run(block,short=0,score_fn=score):
    rng=random.Random(102700+block+100*short)
    groups=slots(block,short)
    design={}
    for n,row in ROWS.items():
        parts=[]
        for length,starts in groups[n].items():
            chunks=[row[i:i+length] for i in starts]
            allowed=[[ (i==0 or row[i-1]!=c[0]) and (i+length==len(row) or row[i+length]!=c[-1]) for c in chunks] for i in starts]
            parts.append((starts,chunks,allowed))
        design[n]=parts
    fixed_anchors={n:anchors(r) for n,r in ROWS.items() if anchors(r)}
    assert fixed_anchors=={'E1':[40,68],'W1':[40,70],'E2':[45,80]}
    observations={n:score_fn(ROWS[n],*ab) for n,ab in fixed_anchors.items()}
    counts={n:Counter() for n in [*fixed_anchors,'max']}
    checks={}
    for n in fixed_anchors:
        mobile={i for starts,chunks,_ in design[n] if len(starts)>1
                for start in starts for i in range(start,start+len(chunks[0]))}
        checks[n]=[(i,j) for i in range(len(ROWS[n])) for j in range(max(0,i-short),i)
                   if (i in mobile or j in mobile) and ROWS[n][i]!=ROWS[n][j]]
    for t in range(10000):
        values=[]
        for n,ab in fixed_anchors.items():
            while True:
                row=ROWS[n].copy()
                for starts,chunks,allowed in design[n]:
                    p=list(range(len(starts)))
                    while True:
                        rng.shuffle(p)
                        if all(allowed[i][j] for i,j in enumerate(p)):break
                    for i,j in enumerate(p):
                        k=starts[i]; row[k:k+len(chunks[j])]=chunks[j]
                if not short or all(row[i]!=row[j] for i,j in checks[n]):break
            if t%100==0:
                assert Counter(row)==Counter(ROWS[n]) and all(x!=y for x,y in zip(row,row[1:]))
                assert all(row[i:i+9]==ROWS[n][i:i+9] for i in ab)
            v=score_fn(row,*ab)
            counts[n][v]+=1;values.append(v)
        counts['max'][max(values)]+=1
    return dict(observations=observations,hist=counts,seed=102700+block+100*short,
                eligible={n:sum(k*len(v) for k,v in d.items() if len(v)>1) for n,d in groups.items()})
if __name__=='__main__':
    res={f'{k}-{s}':run(k,s) for s in [0,10] for k in [1,4]}
    for k,r in res.items():print(k,r)
    out=dict(cases=res,coordinates='zero-based header-inclusive half-open',corpus_sha256=hashlib.sha256((ROOT/'data/corpus.json').read_bytes()).hexdigest(),code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'result.json').write_text(json.dumps(out,indent=2))


