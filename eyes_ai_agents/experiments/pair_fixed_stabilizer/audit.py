"""Independent domain-matching enumeration; no producer import."""
import hashlib
import itertools
import json
import math
from pathlib import Path
import time

HERE=Path(__file__).resolve().parent;ROOT=HERE.parent.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def matchings(n,edges):
    domains=[set(range(n)) for _ in range(n)]
    for a,b in edges:domains[a]&={a,b};domains[b]&={a,b}
    p=[-1]*n;order=0;noninv=0
    def visit(used,remaining):
        nonlocal order,noninv
        if not remaining:
            assert all({p[a],p[b]}=={a,b} for a,b in edges)
            covered={x for edge in edges for x in edge}
            for a,b in itertools.combinations(range(n),2):
                if {p[p[a]],p[p[b]]}!={a,b}:
                    orbit=[(a,b),(p[a],p[b]),(p[p[a]],p[p[b]])]
                    counts=[sum(x not in covered for x in pair) for pair in orbit]
                    assert min(counts)>0 and len(set(counts))==1
            order+=1;noninv+=int(any(p[p[x]]!=x for x in range(n)));return
        a=min(remaining,key=lambda x:len(domains[x]-used))
        for b in sorted(domains[a]-used):
            p[a]=b;visit(used|{b},remaining-{a})
        p[a]=-1
    visit(set(),set(range(n)));return order,noninv

def structure(n,edges):
    neighbors=[set() for _ in range(n)]
    for a,b in edges:neighbors[a].add(b);neighbors[b].add(a)
    unseen=set(range(n));components=[]
    while unseen:
        component={min(unseen)};todo=list(component)
        while todo:
            for x in neighbors[todo.pop()]-component:component.add(x);todo.append(x)
        unseen-=component;components.append(component)
    z=sum(len(c)==1 for c in components);t=sum(len(c)==2 for c in components)
    # Independent involution count: choose and pair each set of2k moved vertices.
    inv=sum(math.factorial(z)//(math.factorial(z-2*k)*(2**k)*math.factorial(k)) for k in range(z//2+1))
    return z,t,(2**t)*math.factorial(z),(2**t)*(math.factorial(z)-inv)

def choose(n,k):return math.comb(n,k) if 0<=k<=n else 0
def counts(n,r):
    # Decompose by the EXACT support recursively, not alternating inclusion-exclusion.
    nonisolated=[]
    for v in range(n+1):
        total=choose(v*(v-1)//2,r)
        nonisolated.append(total-sum(choose(v,u)*nonisolated[u] for u in range(v)))
    return {str(v):choose(n,v)*nonisolated[v] for v in range(n+1)}

def diagnosis(positions,direct):
    pairs=list(itertools.combinations(range(13),2));labels=sorted(x for x,y in direct[3].items() if x==y and positions[x]>=0)
    edges=[list(pairs[positions[x]]) for x in labels];z,t,order,noninv=structure(13,edges)
    chains=[]
    for x,y in direct[3].items():
        if y in direct[3] and direct[3][y] not in {x,y}:chains.append([x,y,direct[3][y]])
    assert len(chains)==1
    covered=set().union(*map(set,edges));counts=[sum(x not in covered for x in pairs[positions[label]]) for label in chains[0]]
    return dict(fixed_labels=labels,edges=edges,uncovered=z,isolated_edges=t,order=order,noninvolutions=noninv,support=13-z,violates_noninvolution_necessity=z<3,
                chain=chains[0],chain_uncovered_endpoints=counts,violates_chain_necessity=not(counts[0]>0 and counts[0]==counts[1]==counts[2]))

def actual_check(record):
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes());rows=corpus['full'];assert sum(map(len,rows.values()))==1036
    direct=[]
    for a,start,end,b,other in [('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]:
        pairs=[(rows[a][i],rows[b][other+i-start]) for i in range(start,end)];m=dict(pairs)
        assert all(m[x]==y for x,y in pairs) and len(set(m.values()))==len(m);direct.append(m)
    assert direct==[{int(k):v for k,v in m.items()} for m in record['direct']]
    component={13}
    while True:
        new=component|{y for m in direct for x,y in m.items() if x in component}|{x for m in direct for x,y in m.items() if y in component}
        if new==component:break
        component=new
    fixed=sorted(x for x,y in direct[3].items() if x==y and x in component)
    assert sorted(component)==record['core'] and len(component)==68 and len(fixed)==8
    assert fixed==record['fixed'] and record['distinct_chain']==[51,26,20]
    assert direct[3][51]==26 and direct[3][26]==20 and len({51,26,20})==3
    assert {51,26,20}<=component

def main():
    start=time.perf_counter();result=json.loads((HERE/'result.json').read_bytes())
    for name,h in result['hashes'].items():assert sha(ROOT/name)==h
    total=0
    for case in result['small']:
        n=case['cards'];edges=list(itertools.combinations(range(n),2));hist={}
        assert case['graphs']==1<<len(edges)
        for mask in range(1<<len(edges)):
            fixed=[edge for j,edge in enumerate(edges) if mask>>j&1]
            order,noninv=matchings(n,fixed);z,t,formula,formula_noninv=structure(n,fixed)
            assert (order,noninv)==(formula,formula_noninv)==(case['orders'][mask],case['noninvolutions'][mask])
            assert bool(noninv)==(z>=3)
            key=f'{len(fixed)},{n-z}';hist[key]=hist.get(key,0)+1;total+=1
        assert hist==case['support_histogram']
        for r in range(len(edges)+1):assert counts(n,r)=={str(v):hist.get(f'{r},{v}',0) for v in range(n+1)}
    assert total==result['graphs']==33866
    for case in result['volumes']:
        n,r=case['cards'],case['fixed_edges'];hist=counts(n,r);allowed=sum(v for k,v in hist.items() if int(k)<=n-3)
        assert hist==case['by_support'] and allowed==case['allowed']
        assert sum(hist.values())==case['total']==math.comb(78,r)
        assert allowed/case['total']==case['fraction']
    b=result['boundary'];p=b['positive_permutation']
    assert sorted(p)==list(range(13)) and any(p[p[x]]!=x for x in range(13))
    assert all({p[a],p[c]}=={a,c} for a,c in b['positive_edges'])
    assert structure(13,b['positive_edges'])==(3,0,6,2)
    # Direct allowable matching enumeration remains tiny for these13-card examples.
    for key in ['positive','negative']:
        edges=b[key+'_edges'];order,noninv=matchings(13,edges)
        assert (order,noninv)==(b[key+'_statistics']['order'],b[key+'_statistics']['noninvolutions'])
    assert b['negative_statistics']['uncovered']==2 and b['negative_statistics']['noninvolutions']==0
    actual_check(result['actual'])
    source=json.loads((ROOT/'experiments/pair_matching_search/source.json').read_bytes())
    fit=json.loads((ROOT/'experiments/pair_matching_search/source_fit.json').read_bytes())
    direct=[{int(k):v for k,v in m.items()} for m in source['direct']]
    assert diagnosis(source['positions'],direct)==result['known_source']
    assert not result['known_source']['violates_noninvolution_necessity']
    assert not result['known_source']['violates_chain_necessity']
    assert fit['status']=='UNKNOWN' and len(fit['workers_result'])==len(result['failed_search_diagnostics'])==16
    for worker,diag in zip(fit['workers_result'],result['failed_search_diagnostics']):
        assert diag==dict(worker=worker['worker'],error=worker['error'],**diagnosis(worker['positions'],direct))
    rejected=sum(c['violates_noninvolution_necessity'] for c in result['failed_search_diagnostics'])
    assert rejected==result['failed_charts_rejected_by_new_necessity']
    chain_rejected=sum(c['violates_chain_necessity'] for c in result['failed_search_diagnostics'])
    assert chain_rejected==result['failed_charts_rejected_by_chain_necessity']
    output=dict(status='PASS',seconds=time.perf_counter()-start,graphs=total,method='direct domain-perfect-matching enumeration',
                rejected_failed_charts=rejected,chain_rejected_failed_charts=chain_rejected,known_source_retained=True,result_sha256=sha(HERE/'result.json'),audit_code_sha256=sha(HERE/'audit.py'))
    (HERE/'audit.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8');print(json.dumps(output),flush=True)

if __name__=='__main__':main()
