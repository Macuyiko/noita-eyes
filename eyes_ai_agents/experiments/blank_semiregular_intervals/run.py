import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
WORDS=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33)]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')
def traces(rows):
    out=[]
    for row in rows:
        where=list(range(1,84));blank=0;history=[]
        for c in row:
            target=where[c];history.append([blank,target]);where[c]=blank;blank=target
        out.append(history)
    return out

def defect(edges,n):
    m={};back={}
    for a,b in edges:
        if a in m and m[a]!=b:return dict(kind='NONFUNCTION',edges=[[a,m[a]],[a,b]])
        if b in back and back[b]!=a:return dict(kind='NONINJECTIVE',edges=[[back[b],b],[a,b]])
        m[a]=b;back[b]=a
    nodes=set(m)|set(back);cycles=[];paths=[];done=set()
    for root in sorted(nodes-set(back)):
        path=[root]
        while path[-1]in m:path.append(m[path[-1]])
        paths.append(path);done.update(path)
    for root in sorted(nodes-done):
        if root in done:continue
        cycle=[root];x=m[root]
        while x!=root:cycle.append(x);x=m[x]
        done.update(cycle);cycles.append(cycle)
    if not cycles:return None
    sizes={len(c)for c in cycles}
    if len(sizes)>1:
        first=cycles[0];second=next(c for c in cycles if len(c)!=len(first))
        return dict(kind='MIXED_PERIODS',cycles=[first,second])
    k=len(cycles[0])
    if n%k:return dict(kind='PERIOD_NOT_DIVISOR',cycle=cycles[0],ambient=n)
    path=next((p for p in paths if len(p)>k),None)
    if path:return dict(kind='PERIOD_PATH',cycle=cycles[0],path=path[:k+1])
    return None

def records(trace,h,word,start,end):
    a,u,b,v,n=WORDS[word];edges=[];occ={}
    for j in range(start,end):
        for phase,(x,y)in enumerate(zip(trace[a][u-h+j],trace[b][v-h+j])):
            edges.append((x,y));occ.setdefault((x,y),[u+j,v+j,phase])
    return edges,occ

def proof_edges(proof):
    if proof['kind']in ['NONFUNCTION','NONINJECTIVE']:return list(map(tuple,proof['edges']))
    cycles=proof.get('cycles',[proof['cycle']]if'cycle'in proof else[]);edges=[]
    for c in cycles:edges.extend(zip(c,c[1:]+c[:1]))
    if 'path'in proof:edges.extend(zip(proof['path'],proof['path'][1:]))
    return list(edges)

def hit(intervals):
    points=[];packing=[]
    for s,e in sorted(intervals,key=lambda x:(x[1],x[0])):
        if not any(s<=p<e for p in points):points.append(e-1);packing.append([s,e])
    assert all(any(s<=p<e for p in points)for s,e in intervals)
    assert all(a[1]<=b[0]for a,b in zip(packing,packing[1:]))
    return dict(points=points,disjoint_bad_intervals=packing,minimum_for_recorded_clauses=len(points))

def preflight():
    positives=partials=bad=0
    for n in range(3,7):
        regular=[]
        for perm in itertools.permutations(range(n)):
            seen=set();sizes=[]
            for i in range(n):
                if i in seen:continue
                x=i;length=0
                while x not in seen:seen.add(x);length+=1;x=perm[x]
                sizes.append(length)
            if len(set(sizes))==1:
                regular.append(perm)
                for mask in range(1<<n):
                    assert defect([(i,perm[i])for i in range(n)if mask>>i&1],n)is None;positives+=1
        if n<=4:
            for k in range(n+1):
                for domain in itertools.combinations(range(n),k):
                    for image in itertools.permutations(range(n),k):
                        edges=list(zip(domain,image));proof=defect(edges,n);partials+=1
                        if proof:
                            assert not any(all(perm[a]==b for a,b in edges)for perm in regular);bad+=1
    return dict(uniform_permutation_restrictions=positives,partial_maps=partials,certified_negatives=bad)

def main():
    cp=ROOT/'data/corpus.json';assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    c=json.loads(cp.read_bytes());raw=[c['full'][n]for n in c['names']];assert sum(map(len,raw))==1036
    allcases=[];summary=[]
    for h in range(3):
        trace=traces([r[h:]for r in raw])
        for wi,(_,u,_,v,n)in enumerate(WORDS):
            bad=[];single=[];shortest=None
            for s in range(n):
                for e in range(s+1,n+1):
                    edges,occ=records(trace,h,wi,s,e);proof=defect(edges,84)
                    row=dict(offset=h,word=wi,start=s,end=e,proof=proof)
                    if proof:
                        row['edge_occurrences']=[dict(edge=list(edge),raw=occ[edge])for edge in proof_edges(proof)]
                        bad.append([s,e])
                        if e-s==1:single.append(s)
                        if shortest is None or(e-s,s)<(shortest['end']-shortest['start'],shortest['start']):shortest=row
                    allcases.append(row)
            summary.append(dict(offset=h,word=wi,intervals=n*(n+1)//2,bad_intervals=len(bad),single_bad_equalities=single,
                shortest_certificate=shortest,hitting=hit(bad)))
    sourcespath=ROOT/'experiments/blank_policy_one_error/sources.json';sources=json.loads(sourcespath.read_bytes());controls=[]
    for source in sources:
        h=source['offset'];trace=traces(source['rows']);q=[0]+[source['initial'].index(c)for c in range(83)];checked=0
        for wi,(a,u,b,v,n)in enumerate(WORDS):
            for s in range(n):
                for e in range(s+1,n+1):
                    edges,_=records(trace,h,wi,s,e);assert defect(edges,84)is None
                    x,y=edges[0];delta=(q[y]-q[x])%84
                    assert all((q[dst]-q[src])%84==delta for src,dst in edges);checked+=1
        controls.append(dict(offset=h,intervals=checked,no_defects=True))
    assert len(allcases)==4755
    (HERE/'cases.json.gz').write_bytes(gzip.compress(json.dumps(allcases,separators=(',',':')).encode(),mtime=0))
    result=dict(words_raw=WORDS,summary=summary,preflight=preflight(),controls=controls,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in [cp,sourcespath,HERE/'PLAN.md',HERE/'run.py',HERE/'cases.json.gz']})
    save('result.json',result)
    for x in summary:print('FRAME',x['offset'],'WORD',x['word'],'BAD',x['bad_intervals'],'SINGLE',x['single_bad_equalities'],'LOWER',x['hitting']['minimum_for_recorded_clauses'],flush=True)

if __name__=='__main__':main()
