import itertools
import json
import time
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
PAIRS=list(itertools.combinations(range(13),2))
WINDOWS=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33),(0,34,1,34,16)]

def digest(p):return sha256(p.read_bytes()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')

def cycle_pivot(edges):
    if len(edges)<3:return None
    # Ordered edges must trace a simple card cycle; try both directions of
    # the first undirected edge. A closed trail with repeated vertices is not used.
    for first,second in (edges[0],tuple(reversed(edges[0]))):
        vertices=[first,second]
        for edge in edges[1:]:
            if vertices[-1] not in edge:break
            vertices.append(next(c for c in edge if c!=vertices[-1]))
        else:
            if vertices[-1]==vertices[0] and len(set(vertices[:-1]))==len(edges):
                return vertices[-2]
    return None

def boundaries(row,chart,cycles):
    normal=[(i,PAIRS[chart[c]]) for i,c in enumerate(row) if chart[c]<78]
    out=[];found_cycles=[]
    for t in range(len(row)+1):
        prev=[e for i,e in normal if i<t];following=next((set(e) for i,e in normal if i>=t),set())
        h=set(prev[-1]) if prev else {0}
        forced=[]
        if cycles:
            for k in range(3,min(13,len(prev))+1):
                pivot=cycle_pivot(prev[-k:])
                if pivot is not None:
                    h&={pivot};forced.append([k,pivot])
        out.append(sorted(h-following));found_cycles.append(forced)
    return out,found_cycles

def domains(chart,left,right,n=13):
    d=[set(range(n)) for _ in range(n)]
    for a,b in zip(left,right,strict=True):
        if (chart[a]<78)!=(chart[b]<78):return [set() for _ in range(n)]
        if chart[a]>=78:
            if a!=b:return [set() for _ in range(n)]
            continue
        for v in PAIRS[chart[a]]:d[v]&=set(PAIRS[chart[b]])
    return [sorted(s) for s in d]

def solve(d,conditions,cap=100000):
    n=len(d);count=0;solution=None;unknown=False
    order=sorted(range(n),key=lambda a:(len(d[a]),a));p=[-1]*n
    def visit(at,used):
        nonlocal count,solution,unknown
        if count>=cap:unknown=True;return False
        count+=1
        if any(not any((p[a] in b) if p[a]>=0 else any(v in b and v not in used for v in d[a]) for a in left)
               for left,b in conditions):return False
        if at==n:solution=p[:];return True
        a=order[at]
        for b in d[a]:
            if b not in used:
                p[a]=b
                if visit(at+1,used|{b}):return True
        p[a]=-1;return False
    visit(0,set())
    return dict(status='SAT' if solution else 'UNKNOWN' if unknown else 'UNSAT',nodes=count,permutation=solution)

def examine(rows,chart,cycles):
    hs=[boundaries(r,chart,cycles) for r in rows];maps=[]
    for a,s,b,t,length in WINDOWS:
        d=domains(chart,rows[a][s:s+length],rows[b][t:t+length])
        constraints=[(hs[a][0][s+i],set(hs[b][0][t+i])) for i in range(length+1)]
        answer=solve(d,constraints)
        if answer['permutation']:
            p=answer['permutation']
            assert sorted(p)==list(range(13))
            assert all(p[v] in d[v] for v in range(13))
            assert all(any(p[v] in y for v in x) for x,y in constraints)
        maps.append(dict(domains=d,conditions=[[x,sorted(y)] for x,y in constraints],**answer))
    return maps

def main():
    start=time.monotonic();root=ROOT/'experiments/pair_lazy_physics'
    corpus=ROOT/'data/corpus.json';actual=json.loads(corpus.read_bytes())['full']
    assert sum(map(len,actual.values()))==1036
    sources=json.loads((root/'sources.json').read_bytes())
    # All local domains must contain the physical source's actual pivot.
    checked=0;positive=[]
    for source in sources:
        chart=source['chart']
        for row in source['rows']:
            for cycles in (False,True):
                h=list(range(13));sets,_=boundaries(row,chart,cycles)
                for i,c in enumerate(row):
                    assert h[0] in sets[i];checked+=1
                    if chart[c]<78:
                        a,b=sorted(h.index(v) for v in PAIRS[chart[c]])
                        assert a>0;h[0],h[a],h[b]=h[a],h[b],h[0]
                assert h[0] in sets[-1]
        both=[examine(source['rows'],chart,c) for c in (False,True)]
        assert all(m['status']=='SAT' for maps in both for m in maps)
        positive.append(dict(seed=source['seed'],basic=both[0],cycles=both[1]))
    results=[]
    for line in (root/'source0.candidates.jsonl').open():
        assert time.monotonic()-start<300,'Budget exceeded; no aggregate claim'
        cand=json.loads(line);basic=examine(sources[0]['rows'],cand['chart'],False)
        cycles=examine(sources[0]['rows'],cand['chart'],True)
        results.append(dict(iteration=cand['iteration'],basic=basic,cycles=cycles))
    assert len(results)==670
    baseline=json.loads((ROOT/'experiments/pivot_local_order/result.json').read_bytes())
    old={r['iteration']:r['local_rejected'] for r in baseline['candidate_records']}
    summary={}
    for kind in ('basic','cycles'):
        rejected=[r['iteration'] for r in results if any(m['status']=='UNSAT' for m in r[kind])]
        summary[kind]=dict(rejected=len(rejected),additional_to_local5=sum(not old[i] for i in rejected),
                           unknown_maps=sum(m['status']=='UNKNOWN' for r in results for m in r[kind]),
                           rejected_ids=rejected)
    out=dict(status='PASS',seconds=time.monotonic()-start,summary=summary,positive=positive,
             source_pivot_domains_checked=checked,results=results,windows=WINDOWS,
             actual_fit=False,coordinates='zero-based/header-inclusive/half-open',
             hashes={str(p.relative_to(ROOT)):digest(p) for p in [corpus,root/'sources.json',root/'source0.candidates.jsonl',
                         ROOT/'experiments/pivot_local_order/result.json',HERE/'PLAN.md',Path(__file__)]})
    save('result.json',out)
    print(json.dumps(dict(status=out['status'],seconds=out['seconds'],summary={k:{a:b for a,b in v.items() if a!='rejected_ids'} for k,v in summary.items()})))

if __name__=='__main__':main()
