import hashlib,itertools,json,random
from pathlib import Path
from model import digest,graph,greedy
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def partitions(n):
    def visit(labels):
        if len(labels)==n:
            yield [[i for i,c in enumerate(labels) if c==j] for j in range(max(labels)+1)];return
        for value in range(max(labels)+2):yield from visit(labels+[value])
    yield from visit([0])
def encode(word,orders,phases):
    counts=[0]*len(orders);raw=[]
    for c in word:raw.append(orders[c][(phases[c]+counts[c])%len(orders[c])]);counts[c]+=1
    return raw
def main():
    small=0;truth_pairs=0;graphcases=0
    for n in range(1,6):
        for pools in partitions(n):
            k=len(pools)
            for orders in itertools.product(*(itertools.permutations(p) for p in pools)):
                for plain in itertools.product(range(k),repeat=5):
                    raw=encode(plain,orders,[0]*k);adj,_=graph([raw],['T0'],[0],n)
                    for pool in pools:
                        for a,b in itertools.combinations(pool,2):assert not (adj[a]&(1<<b));truth_pairs+=1
                    witness=greedy(adj,sorted(set(raw)),k+1);assert witness['lower_bound']<=k;small+=1
        edges=list(itertools.combinations(range(n),2))
        for bits in range(1<<len(edges)):
            adj=[0]*n
            for i,(a,b) in enumerate(edges):
                if bits&(1<<i):adj[a]|=1<<b;adj[b]|=1<<a
            found=greedy(adj,list(range(n)),n+1);w=found['witness'];assert all(adj[a]&(1<<b) for a,b in itertools.combinations(w,2))
            maximum=max(len(s) for size in range(n+1) for s in itertools.combinations(range(n),size) if all(adj[a]&(1<<b) for a,b in itertools.combinations(s,2)))
            assert len(w)<=maximum;graphcases+=1
    print('Tiny cyclic cases',small,'graph oracles',graphcases,flush=True)
    data=json.loads((ROOT/'data/corpus.json').read_text());names=data['names'];actual=[data['full'][name] for name in names];plants=[];rng=random.Random(119001)
    for policy in [0,1]:
        for index,k in enumerate([26,26,27,27,29,29,30,30]):
            cuts=[0]+sorted(rng.sample(range(1,83),k-1))+[83];sizes=[b-a for a,b in zip(cuts,cuts[1:])];labels=list(range(83));rng.shuffle(labels);pools=[];at=0
            for size in sizes:pools.append(labels[at:at+size]);at+=size
            inverse={c:j for j,pool in enumerate(pools) for c in pool};full=[];plain=[];panelorders=[];panelphases=[];rows=[]
            for old in actual:
                word=[rng.randrange(k) for _ in range(len(old)-policy)];orders=[rng.sample(pool,len(pool)) for pool in pools];phases=[rng.randrange(len(pool)) for pool in pools];row=encode(word,orders,phases);assert [inverse[c] for c in row]==word
                rows.append(row);plain.append(word);panelorders.append(orders);panelphases.append(phases);full.append(([old[0]] if policy else [])+row)
            adj,_=graph(rows,names,[policy]*9);known_pairs=0
            for pool in pools:
                for a,b in itertools.combinations(pool,2):assert not(adj[a]&(1<<b));known_pairs+=1
            search=greedy(adj,sorted(set(sum(rows,[]))));assert search['lower_bound']<=k and not search['found_target']
            plants.append(dict(policy=policy,index=index,k=k,pools=pools,panel_orders=panelorders,panel_phases=panelphases,plain=plain,full_rows=full,raw_rows=rows,known_pairs=known_pairs,raw_coverage=len(set(sum(rows,[]))),search=search,key_sha256=digest(dict(pools=pools,panel_orders=panelorders,panel_phases=panelphases))))
    result=dict(status='PASS_NECESSITY_ONLY',tiny_cyclic_cases=small,true_pool_pair_checks=truth_pairs,exhaustive_graph_cases=graphcases,plants=plants,plant_cells=sum(sum(map(len,p['raw_rows'])) for p in plants),code={f:sha(HERE/f) for f in ['PROTOCOL.md','model.py','preflight.py']},corpus_sha256=sha(ROOT/'data/corpus.json'),scope='Necessary pair condition plus bounded clique lower-bound search, not pool/key/language recovery.')
    (HERE/'preflight.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({key:value for key,value in result.items() if key!='plants'},indent=2))
if __name__=='__main__':main()
