import hashlib
import itertools
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parent.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def choose(n,k):return math.comb(n,k) if 0<=k<=n else 0
def involutions(n):
    a=[1,1]
    for k in range(2,n+1):a.append(a[-1]+(k-1)*a[-2])
    return a[n]
def statistics(n,edges):
    degree=[0]*n
    for a,b in edges:degree[a]+=1;degree[b]+=1
    z=degree.count(0);t=sum(degree[a]==degree[b]==1 for a,b in edges)
    order=(2**t)*math.factorial(z);noninvol=(2**t)*(math.factorial(z)-involutions(z))
    return dict(uncovered=z,isolated_edges=t,order=order,noninvolutions=noninvol,support=n-z)

def finite(n):
    edges=list(itertools.combinations(range(n),2));edgeidx={p:i for i,p in enumerate(edges)};m=len(edges)
    counts=[0]*(1<<m);noninv=[0]*(1<<m);chain_checks=0
    for p in itertools.permutations(range(n)):
        fixed=0
        for j,(a,b) in enumerate(edges):
            if tuple(sorted((p[a],p[b])))==(a,b):fixed|=1<<j
        not_involution=any(p[p[x]]!=x for x in range(n))
        subset=fixed
        while True:
            counts[subset]+=1;noninv[subset]+=int(not_involution)
            if not_involution:
                covered={x for j,e in enumerate(edges) if subset>>j&1 for x in e}
                for a,b in edges:
                    if {p[p[a]],p[p[b]]}!={a,b}:
                        first=int(a not in covered)+int(b not in covered)
                        second=int(p[a] not in covered)+int(p[b] not in covered)
                        third=int(p[p[a]] not in covered)+int(p[p[b]] not in covered)
                        assert first==second==third and first>=1;chain_checks+=1
            if subset==0:break
            subset=(subset-1)&fixed
    support_hist={}
    for mask in range(1<<m):
        fixed=[e for j,e in enumerate(edges) if mask>>j&1];s=statistics(n,fixed)
        assert (counts[mask],noninv[mask])==(s['order'],s['noninvolutions'])
        assert bool(noninv[mask])==(s['uncovered']>=3)
        key=f'{len(fixed)},{s["support"]}';support_hist[key]=support_hist.get(key,0)+1
    return dict(cards=n,graphs=1<<m,orders=counts,noninvolutions=noninv,support_histogram=support_hist,chain_checks=chain_checks)

def no_isolates(v,r):
    return sum((-1)**j*choose(v,j)*choose((v-j)*(v-j-1)//2,r) for j in range(v+1))
def volume(n,r):
    by_support={str(v):choose(n,v)*no_isolates(v,r) for v in range(n+1)}
    total=choose(n*(n-1)//2,r);allowed=sum(value for v,value in by_support.items() if int(v)<=n-3)
    assert sum(by_support.values())==total and all(v>=0 for v in by_support.values())
    return dict(cards=n,fixed_edges=r,by_support=by_support,allowed=allowed,total=total,fraction=allowed/total)

def actual():
    data=json.loads((ROOT/'data/corpus.json').read_bytes());rows=data['full'];assert sum(map(len,rows.values()))==1036
    direct=[]
    for a,s,b,t,l in [('E2',39,'E2',74,32),('E4',57,'E5',58,33),('E4',68,'W4',71,34),('E1',33,'W1',33,17)]:
        pairs=list(zip(rows[a][s+1:s+l],rows[b][t+1:t+l]));m=dict(pairs)
        assert all(m[x]==y for x,y in pairs) and len(m)==len(set(m.values()));direct.append(m)
    graph=[set() for _ in range(83)]
    for m in direct:
        for x,y in m.items():graph[x].add(y);graph[y].add(x)
    core={13};todo=[13]
    while todo:
        for x in graph[todo.pop()]-core:core.add(x);todo.append(x)
    fixed=sorted(x for x,y in direct[3].items() if x==y and x in core)
    assert len(core)==68 and fixed==[13,19,21,42,44,47,49,70]
    assert [direct[3][51],direct[3][26]]==[26,20]
    assert {51,26,20}<=core
    return dict(direct=direct,core=sorted(core),fixed=fixed,distinct_chain=[51,26,20])

def diagnose(positions,direct):
    pairs=list(itertools.combinations(range(13),2))
    labels=sorted(x for x,y in direct[3].items() if x==y and positions[x]>=0)
    fixed=[pairs[positions[x]] for x in labels];s=statistics(13,fixed)
    chains=[[x,direct[3][x],direct[3][direct[3][x]]] for x in sorted(direct[3]) if direct[3][x] in direct[3] and len({x,direct[3][x],direct[3][direct[3][x]]})==3]
    assert len(chains)==1
    covered={x for edge in fixed for x in edge};counts=[sum(x not in covered for x in pairs[positions[label]]) for label in chains[0]]
    assert all(positions[x]>=0 for x in chains[0])
    return dict(fixed_labels=labels,edges=fixed,**s,violates_noninvolution_necessity=s['uncovered']<3,
                chain=chains[0],chain_uncovered_endpoints=counts,violates_chain_necessity=min(counts)==0 or len(set(counts))!=1)

def main():
    small=[finite(n) for n in range(2,7)]
    for case in small:
        n=case['cards']
        for r in range(n*(n-1)//2+1):
            hist=volume(n,r)
            assert hist['by_support']=={str(v):case['support_histogram'].get(f'{r},{v}',0) for v in range(n+1)}
    positive=list(itertools.combinations(range(10),2));negative=[(0,1),(2,3),(4,5),(6,7),(8,9),(0,10),(0,2),(4,6)]
    p=list(range(13));p[10],p[11],p[12]=11,12,10
    assert all({p[a],p[b]}=={a,b} for a,b in positive) and p[p[10]]!=10
    assert statistics(13,negative)['noninvolutions']==0
    source_path=ROOT/'experiments/pair_matching_search/source.json';fit_path=ROOT/'experiments/pair_matching_search/source_fit.json'
    source=json.loads(source_path.read_bytes());fit=json.loads(fit_path.read_bytes())
    direct=[{int(k):v for k,v in m.items()} for m in source['direct']]
    diagnostics=[dict(worker=w['worker'],error=w['error'],**diagnose(w['positions'],direct)) for w in fit['workers_result']]
    known=diagnose(source['positions'],direct);assert not known['violates_noninvolution_necessity'] and not known['violates_chain_necessity']
    raw=actual();volumes=[volume(13,r) for r in (8,9,10)]
    result=dict(status='PASS',small=small,graphs=sum(c['graphs'] for c in small),volumes=volumes,
                actual=raw,known_source=known,failed_search_diagnostics=diagnostics,
                failed_charts_rejected_by_new_necessity=sum(c['violates_noninvolution_necessity'] for c in diagnostics),
                failed_charts_rejected_by_chain_necessity=sum(c['violates_chain_necessity'] for c in diagnostics),
                boundary=dict(positive_edges=positive,positive_permutation=p,positive_statistics=statistics(13,positive),negative_edges=negative,negative_statistics=statistics(13,negative)),
                coordinates='zero-based, header-inclusive, half-open')
    files=[ROOT/'data/corpus.json',source_path,fit_path,HERE/'PLAN.md',HERE/'run.py']
    result['hashes']={p.relative_to(ROOT).as_posix():sha(p) for p in files}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(status='PASS',graphs=result['graphs'],volumes=[{k:v for k,v in c.items() if k!='by_support'} for c in volumes],failed_charts_rejected=result['failed_charts_rejected_by_new_necessity'],known_source=known)),flush=True)

if __name__=='__main__':main()
