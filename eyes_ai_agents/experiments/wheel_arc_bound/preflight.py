import hashlib,itertools,json,random,re,time
from pathlib import Path
import model
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def seed(s):return int.from_bytes(hashlib.sha256(('N126|'+s).encode()).digest()[:8],'big')
def brute(adj):
    best=0
    for mask in range(1<<len(adj)):
        vertices=[v for v in range(len(adj)) if mask>>v&1]
        if len(vertices)<=best:continue
        if all(adj[a]>>b&1 for i,a in enumerate(vertices) for b in vertices[i+1:]):best=len(vertices)
    return best
def main():
    started=time.monotonic();cases=0;cells=0
    for L in range(1,7):
        for ring in itertools.product(range(2),repeat=L):
            chars=sorted(set(ring))
            for text in itertools.product(chars,repeat=3):
                for N in range(2,8):
                    rows,physical=model.encode(ring,[text],N)
                    if any(t[1]>N for t in physical[0]):continue
                    adj,_,trace=model.graph(rows,['tiny'],L,N);assert trace==physical
                    assert all(ring[a]!=ring[b] for a in range(L) for b in range(L) if adj[a]>>b&1)
                    s=model.clique(adj,len(chars)+1);assert s['lower_bound']<=len(chars);cases+=1;cells+=3
    rng=random.Random(seed('graphs'));oracles=[]
    for _ in range(128):
        n=rng.randrange(1,9);adj=[0]*n
        for a in range(n):
            for b in range(a+1,n):
                if rng.randrange(2):adj[a]|=1<<b;adj[b]|=1<<a
        s=model.clique(adj,38);truth=brute(adj);w=s['positions'];assert len(w)<=truth and all(adj[a]>>b&1 for i,a in enumerate(w) for b in w[i+1:]);oracles.append(dict(adj=adj,maximum=truth,search=s))
    corpus=json.loads((ROOT/'data/corpus.json').read_text());names=corpus['names'];lengths=[len(corpus['full'][n]) for n in names];plants=[]
    for K in [26,27,30,37]:
        for index in range(4):
            ks=seed(f'K{K}|key|{index}');rng=random.Random(ks);blocks=114//K;extra=114%K;ring=[]
            for b in range(blocks):
                block=list(range(K));rng.shuffle(block)
                for _ in range(extra//blocks+int(b<extra%blocks)):block.insert(rng.randrange(len(block)+1),rng.randrange(K))
                ring+=block
            assert len(ring)==114 and len(set(ring))==K
            gaps=[next(d for d in range(1,115) if ring[(j+d)%114]==ring[j]) for j in range(114)];assert max(gaps)<=83
            cs=seed(f'K{K}|text|{index}');rng=random.Random(cs);plain=[[rng.randrange(K) for _ in range(n)] for n in lengths];rows,trace=model.encode(ring,plain);adj,_,inferred=model.graph(rows,names);assert trace==inferred
            assert all(ring[a]!=ring[b] for a in range(114) for b in range(114) if adj[a]>>b&1);assert not model.clique(adj)['found_target']
            plants.append(dict(K=K,index=index,ring=list(ring),key_seed=ks,key_sha256=model.digest(ring),text_seed=cs,plain=plain,raw_rows=rows,traces=trace,max_next_gap=max(gaps)))
    source=ROOT/'experiments/herm_source/herm.lua.txt';active=next(line for line in source.read_text().splitlines() if 'bdmagick' in line and not line.strip().startswith('--'));ring=''.join(re.findall(r'"([^"\\]*)"',active));assert len(ring)==114
    gaps=[next(d for d in range(1,115) if ring[(j+d)%114]==ring[j]) for j in range(114)]
    result=dict(status='PASS_MECHANICAL_NECESSITY_NOT_KEY_RECOVERY',tiny_cases=cases,tiny_cells=cells,graph_oracles=oracles,plants=plants,plant_cells=sum(sum(map(len,p['raw_rows'])) for p in plants),source_ring_sha256=hashlib.sha256(ring.encode()).hexdigest(),source_file_sha256=sha(source),source_next_gaps=gaps,source_max_next_gap=max(gaps),source_has_no_moves_over83=max(gaps)<=83,code={f:sha(HERE/f) for f in ['PROTOCOL.md','model.py','preflight.py']},seconds=time.monotonic()-started)
    with (HERE/'preflight.json').open('x') as f:json.dump(result,f,indent=2)
    print(json.dumps({k:v for k,v in result.items() if k not in ['plants','graph_oracles','source_next_gaps']},indent=2))
if __name__=='__main__':main()
