"""Pack equal-count card trajectories into a physical local Naugam replay."""
import hashlib,json
from pathlib import Path
from pysat.solvers import Solver
from overlap_naugam_forks import fill
HERE=Path(__file__).resolve().parent
def lanes(a,b,skip):
    pairs={}
    for i,(x,y) in enumerate(zip(a,b)):
        if i not in skip:
            if x in pairs and pairs[x]!=y:return
            pairs[x]=y
    if len(set(pairs.values()))!=len(pairs):return
    blocks=[(x,y) for x,y in pairs.items()]
    blocks.extend((x,None) for x in set(a)-pairs.keys())
    blocks.extend((None,y) for y in set(b)-set(pairs.values()))
    out=[]
    for x,y in blocks:
        reads=[]
        for row,c in ((a,x),(b,y)):
            reads.extend((t,j) for j,t in enumerate(i for i,v in enumerate(row) if v==c))
        width=1+max(a.count(x),b.count(y))
        out.append((x,y,width,sorted(set(reads))))
    return out

def pack(blocks,K,D,S):
    inv=pow(D,-1,83)
    groups=[]; choices=[];cover=[[] for _ in range(83)]
    for x,y,width,reads in blocks:
        starts=set(range(83))
        for t,j in reads:
            starts.intersection_update((inv*(h-t*S)-j)%83 for h in range(K))
            if not starts:return False
        group=[]
        for start in sorted(starts):
            choices.append(start);v=len(choices);group.append(v)
            for k in range(width):cover[(start+k)%83].append(v)
        groups.append(group)
    from pysat.card import CardEnc
    from pysat.formula import IDPool
    pool=IDPool(start_from=len(choices)+1)
    with Solver(name='cadical195') as solver:
        for group in groups:solver.add_clause(group)
        for group in cover:
            if len(group)>1:solver.append_formula(CardEnc.atmost(group,1,vpool=pool).clauses)
        solver.conf_budget(3000);res=solver.solve_limited()
        if res is not True:return res
        m=set(solver.get_model())
        return [choices[next(v for v in group if v in m)-1] for group in groups]

def witness(blocks,starts,D,S,K,rows,skip):
    decks=[fill({bl[z]:d*D%83 for bl,d in zip(blocks,starts) if bl[z] is not None}) for z in range(2)]
    words=[];nextheads=[]
    for deck,row in zip(decks,rows):
        d=deck[:];word=[]
        for c in row[:-1]:
            h=d.index(c);assert h<K
            word.append(h);j=(h+D)%83;d[h],d[j]=d[j],d[h]
            d=d[-S:]+d[:-S] if S else d
        nextheads.append(d.index(row[-1]));words.append(word)
    assert [i for i,(x,y) in enumerate(zip(*words)) if x!=y]==skip
    assert all((h+D+S)%83>=K for h in range(K))
    return dict(K=K,D=D,S=S,decks=decks,words=words,nextheads=nextheads,
                deckhash=[hashlib.sha256(bytes(deck)).hexdigest() for deck in decks])
def run(rows,skip):
    blocks=lanes(*(r[:-1] for r in rows),skip)
    if blocks is None:return dict(reason='inconsistent assigned pairs')
    width=sum(b[2] for b in blocks)
    if width>83:return dict(width=width,reason='construction capacity')
    attempts=caps=0
    for K in (37,41):
        for D in [8,33,*[i for i in range(1,83) if i not in (8,33)]]:
            for G in sorted(range(K,84-K),key=lambda v:abs(v-41)):
                S=(G-D)%83;attempts+=1;res=pack(blocks,K,D,S)
                if res is None:caps+=1
                if isinstance(res,list):
                    return dict(width=width,attempts=attempts,caps=caps,witness=witness(blocks,res,D,S,K,rows,skip))
    return dict(width=width,attempts=attempts,caps=caps)

def main():
    source=HERE.parent/'data/corpus.json';r=json.loads(source.read_bytes())['full']
    rr=[r['E4'][68:112],r['W4'][71:115]];skip=[34,35,40,41]
    target=run(rr,skip)
    controls=[]
    for n in (1,7):
        a=rr[0];shifted=a[:28]+a[28+n:43]+a[28:28+n]+a[43:]
        controls.append(run([shifted,rr[1]],skip))
    return dict(target=target,controls=controls,frame='E4 raw[68,111), W4 raw[71,114); next raw111/114 frozen; arbitrary private entries',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__),HERE/'overlap_naugam_forks.py')})

if __name__=='__main__':print(json.dumps(main()))
