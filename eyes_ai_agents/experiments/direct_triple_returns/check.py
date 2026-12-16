"""Independent bit-position automaton and graph-component screen audit."""
import hashlib,itertools,json,time
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def mask(xs):return sum(1<<x for x in xs)
def positions(m,n):return [i for i in range(n)if m>>i&1]
def build(n,k):
    states=[mask(t)for t in itertools.combinations(range(n),k)];edges={}
    for marked in states:
        successors=set()
        for chosen in states[1:]:
            if chosen==marked:continue
            new=0
            for old in range(n):
                if not (marked>>old&1):continue
                lower=chosen&((1<<old)-1)
                dest=lower.bit_count()if chosen>>old&1 else k+old-lower.bit_count()
                new|=1<<dest
            successors.add(new)
        edges[marked]=successors
    reach=[{states[0]}]
    while True:
        nxt={y for x in reach[-1]for y in edges[x]}
        if nxt==reach[-1]:break
        assert nxt not in reach;reach.append(nxt)
    return states,edges,reach
def independent_screen(rows,external,reach):
    allheads=set(build(9,3)[0][1:]);domains={};returns=[];graph={};prefixes={}
    for panel,seq in rows.items():
        for i,c in enumerate(seq):
            cell=(panel,i);graph[cell]=set();domain=allheads.copy()
            previous=[j for j in range(i)if seq[j]==c]
            if previous:
                prior=previous[-1];gap=i-prior;domain&=reach[min(gap-1,len(reach)-1)]
                returns.append(dict(panel=panel,previous=prior,current=i,label=c,gap=gap,domain=sorted(tuple(positions(x,9))for x in domain)))
            domains[cell]=domain;prefix=tuple(seq[:i+1]);prefixes.setdefault(prefix,[]).append(cell)
    def connect(cells):
        for x,y in zip(cells,cells[1:]):graph[x].add(y);graph[y].add(x)
    for cells in prefixes.values():connect(cells)
    ties=[]
    for name,a,aa,bb,b,cc in [('H1','E2',40,71,'E2',75),('H3','E4',69,102,'W4',72),('H5','W1',30,57,'E2',35),('S','E1',34,50,'W1',34)]:
        for d in range(bb-aa):
            x=(a,aa+d-external);y=(b,cc+d-external);connect([x,y]);ties.append([name,list(x),list(y)])
    unseen=set(graph);components=[]
    while unseen:
        todo=[min(unseen)];component=set()
        while todo:
            x=todo.pop()
            if x in component:continue
            component.add(x);todo.extend(graph[x]-component)
        unseen-=component;components.append(component)
    results=[];sharpened=0
    for component in components:
        allowed=allheads.copy()
        for c in component:allowed&=domains[c]
        sharpened+=sum(len(allowed)<len(domains[c])for c in component)
        if len(component)>1 or len(allowed)<83:
            results.append(dict(cells=sorted(map(list,component)),domain=sorted(tuple(positions(x,9))for x in allowed)))
    return dict(cells=len(domains),classes=len(components),ties=ties,returns=returns,restricted_cells=sum(len(d)<83 for d in domains.values()),empty_cells=sorted(list(c)for c,d in domains.items()if not d),empty_classes=[r for r in results if not r['domain']],details=results,equalities_sharpened_cells=sharpened)
def canonical_screen(r):
    r=json.loads(json.dumps(r));r['details']=sorted([dict(cells=sorted(d['cells']),domain=d['domain'])for d in r['details']],key=lambda x:x['cells']);return r
def tiny():
    n,k=5,2;states,edges,reach=build(n,k);count=0;seen=[set()for _ in range(5)]
    for initial in itertools.permutations(range(n)):
        first=[x for x in initial if x<k]+[x for x in initial if x>=k]
        def walk(deck,depth):
            nonlocal count
            marked=mask(i for i,x in enumerate(deck)if x<k);seen[depth].add(marked);assert marked in reach[min(depth,len(reach)-1)]
            if depth==4:count+=1;return
            for chosen in states[1:]:
                indices=positions(chosen,n);cards=[deck[i]for i in indices]
                if set(cards)==set(range(k)):continue
                rest=list(deck)
                for i in reversed(indices):del rest[i]
                updated=cards+rest
                dest=mask(i for i,x in enumerate(updated)if x<k);assert dest in edges[marked]
                walk(updated,depth+1)
        walk(first,0)
    assert all(a==reach[min(i,len(reach)-1)]for i,a in enumerate(seen))
    return dict(initial_orders=120,complete_legal_four_step_words=count,reachable_sizes=list(map(len,reach)))
def main():
    start=time.monotonic();saved=json.loads((HERE/'result.json').read_text());states,edges,reach=build(9,3)
    assert saved['states']==[positions(s,9)for s in states]
    assert saved['transitions']=={str(states.index(x)):sorted(states.index(y)for y in dest)for x,dest in edges.items()}
    assert saved['reachable']==[sorted(positions(x,9)for x in r)for r in reach]
    assert saved['fixed_point_gap']==len(reach)
    assert saved['common_legal_return_heads']==sorted(positions(x,9)for x in set.intersection(*reach[1:]))
    assert not saved['disjoint_legal_return_domain_pairs'];assert saved['adjacent_double_negative']
    assert not (set(states[1:])&reach[0]);tinyrec=tiny()
    full=json.loads((ROOT/'data/corpus.json').read_text())['full']
    for e in [0,1]:assert canonical_screen(independent_screen({n:r[e:]for n,r in full.items()},e,reach))==canonical_screen(saved['actual'][str(e)])
    sources=json.loads((ROOT/'experiments/direct_triple_word_ties/sources.json').read_text());cells=0
    for src,record in zip(sources,saved['controls'],strict=True):
        assert src['seed']==record['seed'];assert src['key_sha256']==record['key_sha256']
        assert hashlib.sha256(json.dumps(src['key'],sort_keys=True).encode()).hexdigest()==src['key_sha256']
        chart={mask(cards):label for label,cards in enumerate(src['key'])};assert set(chart)==set(states)
        for panel,word in src['inputs'].items():
            deck=list(range(9));last={}
            for t,(h,c)in enumerate(zip(word,src['rows'][panel],strict=True)):
                indices=positions(states[1:][h],9);cards=[deck[i]for i in indices];assert chart[mask(cards)]==c
                if c in last:assert states[1:][h]in reach[min(t-last[c]-1,len(reach)-1)]
                last[c]=t;rest=list(deck)
                for i in reversed(indices):del rest[i]
                deck=cards+rest;cells+=1
        assert canonical_screen(independent_screen(src['rows'],int(src['external']),reach))==canonical_screen(record['screen'])
        for group in record['screen']['details']:
            values={src['inputs'][p][i]for p,i in group['cells']};assert len(values)==1
            assert positions(states[1:][next(iter(values))],9)in group['domain']
    for filename,wanted in saved['hashes'].items():assert sha(ROOT/filename)==wanted
    gaps=Counter(r['gap']for r in saved['actual']['0']['returns']if r['gap']<5)
    audit=dict(status='PASS',tiny=tinyrec,source_cells=cells,actual_short_gap_counts=dict(sorted(gaps.items())),elapsed_seconds=time.monotonic()-start,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'run.py',HERE/'PLAN.md',HERE/'result.json',HERE/'check.py',ROOT/'data/corpus.json',ROOT/'experiments/direct_triple_word_ties/sources.json']})
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit))
if __name__=='__main__':main()
