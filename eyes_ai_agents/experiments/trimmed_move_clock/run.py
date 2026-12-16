import hashlib
import json
import math
import random
from collections import defaultdict,deque
from pathlib import Path

P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
WINDOWS=[('E2',40,'E2',75,31),('E4',58,'E5',59,32),('E4',69,'W4',72,33)]
def tokens(raw,u):
    own={x:x for x in range(83) if x!=u};top=u;out=[]
    for i,c in enumerate(raw):
        if i==0:
            if c!=u:own[u]=own.pop(c)
        else:
            x=own.pop(c);out.append(x);own[top]=x
        top=c
    return out
def constraints(c,u):
    streams={n:tokens(a,u) for n,a in c.items()};edges=[]
    for an,i,bn,j,length in WINDOWS:
        for k in range(length):edges.append([streams[an][i+k-1],streams[bn][j+k-1],j-i,an,i+k,bn,j+k])
    return edges
def analyze(edges,cap=82):
    adj=defaultdict(list)
    for i,e in enumerate(edges):
        x,y,w=e[:3];adj[x].append((y,w,i));adj[y].append((x,-w,i))
    seen=set();components=[]
    for start in sorted(adj):
        if start in seen:continue
        d={start:0};queue=deque([start]);seen.add(start)
        while queue:
            x=queue.popleft()
            for y,w,i in adj[x]:
                if y not in d:d[y]=d[x]+w;seen.add(y);queue.append(y)
        indices=[i for i,e in enumerate(edges) if e[0] in d]
        residuals=[d[edges[i][0]]+edges[i][2]-d[edges[i][1]] for i in indices]
        gcd=0
        for v in residuals:gcd=math.gcd(gcd,v)
        allowed=[L for L in range(1,cap+1) if (gcd==0 or gcd%L==0) and len({v%L for v in d.values()})==len(d)]
        components.append(dict(potentials=sorted(d.items()),edge_indices=indices,gcd=gcd,allowed_lengths=allowed))
    return dict(status='EXCLUDED' if any(not c['allowed_lengths'] for c in components) else 'UNKNOWN',components=components)
def all_heads(c):return [dict(u=u,edges=constraints(c,u),**analyze(constraints(c,u))) for u in range(83)]
def physical(C,R,h,word):
    d=C.copy();j=d.index(h);d[0],d[j]=d[j],d[0];out=[h]
    for s in word:
        out.append(d[1+s]);d[0],d[1+s]=d[1+s],d[0];old=d[1:]
        for x,y in enumerate(R):d[1+y]=old[x]
    return out
def main():
    assert analyze([[0,1,1],[1,0,1],[0,0,3]],82)['status']=='EXCLUDED'
    assert 3 in analyze([[0,1,1],[1,2,1],[2,0,1]],82)['components'][0]['allowed_lengths']
    cp=ROOT/'data/corpus.json';assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    c=json.loads(cp.read_text())['full'];assert sum(map(len,c.values()))==1036
    plants=[]
    for seed in range(237001,237033):
        rng=random.Random(seed);C=list(range(83));rng.shuffle(C);R=list(range(82));rng.shuffle(R);S=rng.sample(range(82),30)
        words={n:[rng.choice(S) for _ in range(len(a)-1)] for n,a in c.items()}
        for an,i,bn,j,length in WINDOWS:words[bn][j-1:j+length-1]=words[an][i-1:i+length-1]
        rows={n:physical(C,R,rng.randrange(83),words[n]) for n in c}
        u=C[0];edges=constraints(rows,u);result=analyze(edges);assert result['status']=='UNKNOWN'
        rinv=[R.index(x) for x in range(82)];H={C[1+x]:C[1+rinv[x]] for x in range(82)}
        for x,y,w,*_ in edges:
            z=x
            for _ in range(w):z=H[z]
            assert z==y
        for comp in result['components']:
            x=comp['potentials'][0][0];z=H[x];length=1
            while z!=x:z=H[z];length+=1
            assert length in comp['allowed_lengths']
        plants.append(dict(seed=seed,C=C,R=R,S=S,words=words,rows=rows,u=u,H=sorted(H.items()),analysis=result))
    actual=all_heads(c);renamed={n:[(17*x+9)%83 for x in a] for n,a in c.items()};control=all_heads(renamed)
    for item in actual:
        moved=control[(17*item['u']+9)%83];assert moved['status']==item['status']
        assert sorted((len(x['potentials']),x['gcd'],x['allowed_lengths']) for x in item['components'])==sorted((len(x['potentials']),x['gcd'],x['allowed_lengths']) for x in moved['components'])
    result=dict(input_sha256=sha(cp),code_sha256=sha(Path(__file__)),plan_sha256=sha(P/'PLAN.md'),
                actual=actual,affine_control=control,plants=plants,body_time='full position minus1',
                windows=WINDOWS,control_invariance='PASS')
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(statuses={s:sum(x['status']==s for x in actual) for s in ['EXCLUDED','UNKNOWN']},
                         unknown_heads=[x['u'] for x in actual if x['status']=='UNKNOWN'],plants=len(plants))))
if __name__=='__main__':main()
