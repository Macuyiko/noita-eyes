import hashlib,itertools,json,random
from collections import defaultdict
from pathlib import Path
H=Path(__file__).resolve().parent; ROOT=H.parents[1]
OLD=Path('C:/Users/Seppe/Desktop/eyes/petri/results')
FILES=[
 ('full139','noita_cubic_two_register_gate_20261016_v1.json','43fa918cc3b4b6109d1a7866c15c11958bcf4daa6cf12ef14ca12ef745aa6152'),
 ('P4','noita_policy_ablate_group114_20261017_v1.json','4488fa7edb008b8ce7b6935c25c4336e12f75adb848fb8df9ba6e9500e43e553'),
 ('P4_data','noita_policy_p4_split6768_20261018_v1.json','493f2c0ec74ba7050810465826e9983add85d8f03556490bb51628fba854d812')]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def close(rows,groups,n):
    states=[(name,t) for name,row in rows.items() for t in range(len(row)+1)]
    si={s:i*n for i,s in enumerate(states)}
    cells=[(name,t) for name,row in rows.items() for t in range(len(row))]
    head=lambda s:si[s]+rows[s[0]][s[1]]
    parents=list(range(len(states)*n)); trace=[]
    def find(x):
        while parents[x]!=x:parents[x]=parents[parents[x]];x=parents[x]
        return x
    def union(x,y,why):
        a,b=find(x),find(y)
        if a!=b:parents[max(a,b)]=min(a,b);trace.append(why+[x,y])
    for gi,g in enumerate(groups):
        for s in g[1:]:union(head(tuple(g[0])),head(tuple(s)),['anchor',gi])
    original=len({find(head(s)) for s in cells})
    for sweep in range(128):
        before=len(trace);heads=defaultdict(list)
        for s in cells:heads[find(head(s))].append(s)
        for group in heads.values():
            for a,b in itertools.combinations(group,2):
                aa=si[a];an=aa+n
                bb=si[b];bn=bb+n
                for xbase,ybase,xto,yto in [(aa,bb,an,bn),(an,bn,aa,bb)]:
                    by={find(ybase+y):y for y in range(n)}
                    for x in range(n):
                        y=by.get(find(xbase+x))
                        if y is not None:union(xto+x,yto+y,['transport',head(a),head(b),xbase+x,ybase+y])
        for s in states:
            seen={}
            for x in range(n):
                r=find(si[s]+x)
                if r in seen:return dict(status='COLLISION',state=s,cards=[seen[r],x],original_classes=original,trace=trace,sweeps=sweep+1)
                seen[r]=x
        if len(trace)==before:break
    else:return dict(status='UNKNOWN_CAP',trace=trace)
    hr={find(head(s)) for s in cells}; adj={r:set() for r in hr}
    for s in states:
        active=sorted({find(si[s]+x) for x in range(n)}&hr)
        for r in active:adj[r].update(set(active)-{r})
    order=sorted(hr,key=lambda r:(-len(adj[r]),r));best=[]
    for r in order:
        clique=[r]
        for q in order:
            if all(q in adj[p] for p in clique):clique.append(q)
        if len(clique)>len(best):best=clique
    representative={find(head(s)):s for s in cells}
    return dict(status='NO_COLLISION',original_classes=original,closed_classes=len(hr),incompatibilities=sum(map(len,adj.values()))//2,clique=[representative[r] for r in best],trace=trace,sweeps=sweep+1)
def fixture(seed):
    rng=random.Random(seed);n=13; heads=rng.sample(range(n),7);ps=[rng.sample(range(n),n) for _ in heads];rows={};by=defaultdict(list)
    for name in ['A','B','C']:
        deck=rng.sample(range(n),n);rows[name]=[]
        for t in range(18):
            l=rng.randrange(7);rows[name].append(deck[heads[l]]);by[l].append((name,t));deck=[deck[x] for x in ps[l]]
    return rows,list(by.values())
def main():
    c=json.loads((ROOT/'data/corpus.json').read_bytes());rows={n:c['full'][n][1:] for n in c['names']};assert sum(map(len,rows.values()))==1027
    examples=[]
    for i in range(3):
        row,g=fixture(384001+i);r=close(row,g,13);assert r['status']=='NO_COLLISION' and len(r['clique'])<=7
        examples.append(dict(rows=row,groups=g,result=r,n=13))
    negative=close({'A':[0,0],'B':[1,2]},[[('A',0),('B',0)],[('A',1),('B',1)]],3);assert negative['status']=='COLLISION'
    policies=[]
    for name,file,hashval in FILES:
        p=OLD/file;assert sha(p)==hashval
        d=json.loads(p.read_bytes());g=d.get('policy',d)['groups']
        assert len(g)==(139 if name=='full139' else 138)
        groups=[[(n,t-1) for n,t in group] for group in g]
        assert all(0<=t<len(rows[n]) for group in groups for n,t in group)
        r=close(rows,groups,83);policies.append(dict(name=name,source=str(p),sha256=hashval,groups=groups,result=r))
        print(name,{k:v for k,v in r.items() if k!='trace'},'unions',len(r['trace']),flush=True)
    joined=[ [('E4',t-1),('E5',t)] for t in range(58,98)]
    diagnostic=close(rows,joined,83);assert diagnostic['status']=='COLLISION'
    out=dict(policies=policies,examples=examples,negative=negative,joined=dict(groups=joined,result=diagnostic),corpus_sha256=sha(ROOT/'data/corpus.json'),plan_sha256=sha(H/'PLAN.md'),code_sha256=sha(H/'run.py'))
    (H/'result.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
if __name__=='__main__':main()
