"""Bound the turns of any fixed rewrite permutation by weighted matching."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import random
import string


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
P = 83


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def turn_weights(rows,skip):
    pairs = Counter((row[t-2],row[t]) for row in rows for t in range(skip+2,len(row)))
    return [[pairs[x,y] for y in range(P)] for x in range(P)]


def maximize(weights):
    # Hungarian assignment on the negated weights. Also return dual prices
    # for the maximum-score convention, so the bound can be checked directly.
    n = len(weights)
    u,v = [0]*(n+1),[0]*(n+1)
    source_for = [0]*(n+1)
    path = [0]*(n+1)
    for left in range(1,n+1):
        source_for[0]=left
        col=0
        free=[10**9]*(n+1)
        seen=[False]*(n+1)
        while True:
            seen[col]=True
            row=source_for[col]
            delta=10**9
            new=0
            for j in range(1,n+1):
                if not seen[j]:
                    cost=-weights[row-1][j-1]-u[row]-v[j]
                    if cost<free[j]:
                        free[j]=cost
                        path[j]=col
                    if free[j]<delta:
                        delta=free[j]
                        new=j
            for j in range(n+1):
                if seen[j]:
                    u[source_for[j]]+=delta
                    v[j]-=delta
                else:
                    free[j]-=delta
            col=new
            if source_for[col]==0:
                break
        while col:
            old=path[col]
            source_for[col]=source_for[old]
            col=old
    permutation=[0]*n
    for j in range(1,n+1):
        permutation[source_for[j]-1]=j-1
    return permutation,[-x for x in u[1:]],[-x for x in v[1:]]


def min_changes(letters,width,n,reverse):
    patterns = []
    for x in letters:
        b = f"{x:0{width}b}"
        if reverse:
            b=b[::-1]
        changes=sum(u!=v for u,v in zip(b,b[1:]))
        patterns.append((int(b[0]),int(b[-1]),changes))
    cost = [0,0]
    for _ in range(n):
        following = [10**9,10**9]
        for start,end,inside in patterns:
            following[end] = min(following[end], inside+min(cost[start],cost[1-start]+1))
        cost=following
    return min(cost)


PROFILES = (
    ("ascii7_printable",7,tuple(range(32,127))),
    ("ascii8_printable",8,tuple(range(32,127))),
    ("ascii7_alphanumeric_space",7,tuple(map(ord,string.ascii_letters+string.digits+" "))),
)


def summarize(rows,skip):
    w=turn_weights(rows,skip)
    table,left,right=maximize(w)
    maximum=sum(w[i][j] for i,j in enumerate(table))
    assert maximum==sum(left)+sum(right)
    assert all(left[x]+right[y]>=w[x][y] for x in range(P) for y in range(P))
    profile=[]
    for name,width,letters in PROFILES:
        groups=[max(0,(len(row)-skip-1-(width-1))//width) for row in rows]
        for reverse in (False,True):
            minimum=sum(min_changes(letters,width,n,reverse) for n in groups)
            profile.append(dict(name=name,reverse=reverse,minimum=minimum,groups=groups))
    return dict(maximum=maximum,permutation=table,dual_rows=left,dual_cols=right,profile=profile)


def ascii_plant(lengths,seed):
    rng=random.Random(seed)
    update=rng.sample(range(P),P)
    source="the eye reads the tape and the next step depends on the bit"
    rows,moves,roots=[],[],[]
    for panel,length in enumerate(lengths):
        text=(source[panel:]+source[:panel])*4
        word="".join(f"{ord(x):08b}" for x in text)[:length-1]
        directions=[1 if x==word[0] else -1 for x in word]
        for attempt in range(5000):
            original=rng.sample(range(P),P)
            tape=original[:]
            site=0
            out=[tape[site]]
            for d in directions:
                left,right=(site+d)%P,(site-d)%P
                if tape[left] in (tape[right],out[-1]):
                    break
                tape[site]=update[out[-1]]
                site=left
                out.append(tape[site])
            else:
                rows.append(out)
                moves.append(directions)
                roots.append(original)
                break
        else:
            raise ValueError("ASCII fixture generation exhausted")
    return dict(seed=seed,update=update,rows=rows,moves=moves,roots=roots,text=source)


def main():
    eyes=list(json.loads(CORPUS.read_bytes())["full"].values())
    assert sum(map(len,eyes))==1036
    labels=random.Random(111490).sample(range(P),P)
    renamed=[[labels[x] for x in r] for r in eyes]
    plant=ascii_plant(list(map(len,eyes)),111401)
    results={}
    for tag,rows in (("eyes",eyes),("renamed",renamed),("plant",plant["rows"])):
        for skip in ((0,) if tag=="plant" else (0,1)):
            found=summarize(rows,skip)
            results[f"{tag}_{skip}"]=found
            print(tag,skip,found["maximum"],[x["minimum"] for x in found["profile"]],flush=True)
    result=dict(corpus_sha256=sha(CORPUS),source_sha256=sha(Path(__file__)),renamed=labels,
                control=plant,results=results,coordinates="zero-based header-inclusive",
                prior_exposure=True)
    (HERE/"result.json").write_text(json.dumps(result,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
