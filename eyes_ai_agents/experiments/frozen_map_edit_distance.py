"""Minimum edits to consume a recipient window with one injective relabeling."""
import hashlib,heapq,itertools,json,random
from pathlib import Path
HERE=Path(__file__).resolve().parent

def distance(a,b,m):
    rev={v:k for k,v in m.items()};P=len(a);Q=len(b)
    # Admissible lower bound permits independently renaming new pairs.
    lb=[[0]*(Q+1) for _ in range(P+1)]
    for q in reversed(range(Q)):lb[P][q]=Q-q
    for p in reversed(range(P)):
        for q in reversed(range(Q)):
            x,y=a[p],b[q];bad=m.get(x,y)!=y or rev.get(y,x)!=x
            lb[p][q]=min(1+lb[p+1][q],1+lb[p][q+1],int(bad)+lb[p+1][q+1])
    todo=[];seen={};serial=itertools.count()
    def add(cost,p,q,ext,trail):
        state=(p,q,ext)
        if cost>=seen.get(state,1<<30):return
        seen[state]=cost
        heapq.heappush(todo,(cost+lb[p][q],-q,next(serial),cost,p,q,ext,trail))
    add(0,0,0,(),())
    while todo:
        _,_,_,cost,p,q,ext,trail=heapq.heappop(todo)
        if seen[p,q,ext]!=cost:continue
        if q==Q:return dict(cost=cost,consumed=p,edits=trail)
        add(cost+1,p,q+1,ext,trail+(('skip_recipient',p,q),))
        if p==P:continue
        add(cost+1,p+1,q,ext,trail+(('skip_donor',p,q),))
        x,y=a[p],b[q];f=dict(ext)
        compatible=m.get(x,y)==y and rev.get(y,x)==x and f.get(x,y)==y and all(v!=y or u==x for u,v in ext)
        if compatible:
            new=ext if x in m or x in f else tuple(sorted(ext+((x,y),)))
            add(cost,p+1,q+1,new,trail)
        # Discarding even a compatible fresh pair can avoid later conflicts.
        add(cost+1,p+1,q+1,ext,trail+(('mismatch',p,q),))

def main():
    source=HERE.parent/'data/corpus.json';prior=HERE/'forward_eye_prediction.json'
    obj=json.loads(source.read_bytes());rows=[obj['full'][s] for s in obj['names']]
    pr=json.loads(prior.read_bytes());rng=random.Random(1872)
    for _ in range(80):
        a=rng.choices(range(4),k=7);b=rng.choices(range(4),k=6);m={0:rng.randrange(4)}
        result=distance(a,b,m)['cost']
        def standard(x,y):
            col=list(range(len(y)+1));best=col[-1]
            for char in x:
                new=[col[0]+1]
                for i,v in enumerate(y,1):new.append(min(new[-1]+1,col[i]+1,col[i-1]+(v!=char)))
                col=new;best=min(best,new[-1])
            return best
        oracle=min(standard([perm[v] for v in a],b) for perm in itertools.permutations(range(4)) if perm[0]==m[0])
        assert oracle==result
    cases=[]
    for e in pr['frozen']:
        j,i,t,p=e['j'],e['i'],e['start'],e['source']
        n=next(v['length'] for v in pr['target'] if (v['j'],v['t'])==(j,t))
        m=dict(zip(rows[i][p-n:p],rows[j][t-n:t]))
        a,b=rows[i][p:p+32],rows[j][t:t+16]
        result=distance(a,b,m)
        controls=[distance(a[:1]+a[1+d:]+a[1:1+d],b,m)['cost'] for d in range(1,16)]
        cases.append(dict(i=i,j=j,start=t,source=p,actual=result,controls=controls))
    return dict(results=cases,oracle='80 four-symbol exhaustive permutation fixtures; seed 1872',
                frame='raw header-inclusive start/source; edit pairs are offsets; free donor endpoint, all 16 recipient cells consumed',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prior,Path(__file__))})

if __name__=='__main__':print(json.dumps(main()))
