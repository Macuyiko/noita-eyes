import functools
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import random
import time
from matching import maximum_matching,components

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
spec=importlib.util.spec_from_file_location('n101_group',ROOT/'experiments/factoradic_walk/kernel.py');K=importlib.util.module_from_spec(spec);spec.loader.exec_module(K)
def adjacent(n,edges):
    adj=[[] for _ in range(n)]
    for a,b in edges:adj[a].append(b);adj[b].append(a)
    return [sorted(row) for row in adj]
def brute(adj):
    @functools.lru_cache(None)
    def rec(mask):
        if not mask:return 0
        v=(mask&-mask).bit_length()-1;rest=mask^(1<<v);best=rec(rest)
        for u in adj[v]:
            if rest>>u&1:best=max(best,1+rec(rest^(1<<u)))
        return best
    return rec((1<<len(adj))-1)
def calibrate():
    cases=[]
    for n in range(6):
        possible=list(itertools.combinations(range(n),2))
        for bits in range(1<<len(possible)):
            edges=[edge for i,edge in enumerate(possible) if bits>>i&1];adj=adjacent(n,edges);m=maximum_matching(adj);b=brute(adj);assert len(m)==b
            cases.append(dict(kind='exhaustive',n=n,bits=bits,edges=edges,matching=m,maximum=b))
    rng=random.Random(10120261103)
    for i in range(100):
        n=6+i%7;p=.05+.9*rng.random();edges=[edge for edge in itertools.combinations(range(n),2) if rng.random()<p];adj=adjacent(n,edges);m=maximum_matching(adj);b=brute(adj);assert len(m)==b
        cases.append(dict(kind='random',case=i,n=n,edges=edges,matching=m,maximum=b))
    return cases
def main():
    started=time.monotonic();OUT.mkdir();calibration=calibrate()
    prior=ROOT/'experiments/total_factoradic/results/report.json';r=read(prior);ALL=(1<<83)-1
    available=[sum(1<<g for g in range(83) if any(x and K.MUL[g][x]<83 for x in c)) for c in K.COSETS]
    assert [str(v) for v in available]==r['available_state_masks']
    universal=[i for i,v in enumerate(available) if v==ALL];vertices=[i for i in range(60) if i not in universal];index={v:i for i,v in enumerate(vertices)}
    edges=[(a,b) for a,b in itertools.combinations(vertices,2) if available[a]|available[b]==ALL];adj=adjacent(len(vertices),[(index[a],index[b]) for a,b in edges]);matching=maximum_matching(adj);nu=len(matching)
    exposed=[];deleted=[]
    for v in range(len(vertices)):
        reduced=[[u for u in row if u!=v] if i!=v else [] for i,row in enumerate(adj)];m=maximum_matching(reduced);deleted.append(dict(removed=vertices[v],matching=[[vertices[a],vertices[b]] for a,b in m]))
        if len(m)==nu:exposed.append(v)
    aset=sorted({u for v in exposed for u in adj[v]}-set(exposed));comps=components(adj,aset);odd=sum(len(c)%2 for c in comps)
    upper=(len(vertices)+len(aset)-odd)//2;certified=upper==nu
    assert certified, 'UNKNOWN: certificate did not prove maximum'
    pairs=sorted([sorted([vertices[a],vertices[b]]) for a,b in matching]);constructions=[]
    for size in [26,27,29,30]:
        need=size-len(universal)
        if need>nu:
            constructions.append(dict(alphabet_size=size,status='PAIR_SCHEME_INFEASIBLE',scope='All universal singleton groups reserved; remaining groups exactly disjoint covering pairs. Larger covers not excluded.'));continue
        groups=[[c] for c in universal]+pairs[:need];mapping=[0]*60
        for color,group in enumerate(groups):
            for c in group:mapping[c]=color
        coverage=[0]*size
        for c,color in enumerate(mapping):coverage[color]|=available[c]
        assert all(v==ALL for v in coverage) and set(mapping)==set(range(size))
        channels=0
        for g in range(83):
            for color in range(size):
                ops=[x for c,v in enumerate(mapping) if v==color for x in K.COSETS[c] if x and K.MUL[g][x]<83];assert ops
                for x in ops:
                    target=K.MUL[g][x];assert target!=g and mapping[K.CLASS[K.MUL[K.INV[g]][target]]]==color;channels+=1
        streams=[]
        for i in range(4):
            seed=int.from_bytes(hashlib.sha256(f'N101|{size}|stream|{i}'.encode()).digest()[:8],'big');rng=random.Random(seed);word=[rng.randrange(size) for _ in range(1000)];raw=[0];ops=[]
            for color in word:
                choices=[x for c,v in enumerate(mapping) if v==color for x in K.COSETS[c] if x and K.MUL[raw[-1]][x]<83];x=rng.choice(choices);ops.append(x);raw.append(K.MUL[raw[-1]][x])
            streams.append(dict(seed=seed,plaintext_colors=word,raw_states=raw,operators=ops))
        constructions.append(dict(alphabet_size=size,status='CONSTRUCTED_COMPATIBILITY_ONLY',mapping=mapping,key_sha256=digest(mapping),groups=groups,valid_channels=channels,streams=streams))
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';assert sum(map(len,read(corpus)['full'].values()))==1036
    assert time.monotonic()-started<120
    result=dict(experiment='N101',corpus_sha256=sha(corpus),N100_report_sha256=sha(prior),kernel_sha256=sha(ROOT/'experiments/factoradic_walk/kernel.py'),hashes={f:sha(HERE/f) for f in ['PROTOCOL.md','matching.py','run.py']},
        available_state_masks=[str(v) for v in available],distinct_masks=len(set(available)),universal_classes=universal,vertices=vertices,edges=edges,matching=pairs,maximum_matching_size=nu,
        exposed_vertices=[vertices[v] for v in exposed],vertex_deleted_matchings=deleted,upper_certificate=dict(removed=[vertices[v] for v in aset],components=[[vertices[v] for v in c] for c in comps],odd_components=odd,matching_upper_bound=upper),
        trivial_any_cover_color_upper=len(universal)+(60-len(universal))//2,constructions=constructions,calibration=calibration,elapsed_seconds=time.monotonic()-started,language_fits=0,solution_claim=False)
    with (OUT/'report.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
    print(json.dumps(dict(maximum_pairs=nu,upper=upper,universal=universal,distinct_masks=len(set(available)),nonuniversal_edges=len(edges),constructions=[(c['alphabet_size'],c['status']) for c in constructions],seconds=result['elapsed_seconds'],report_sha256=sha(OUT/'report.json'))))
if __name__=='__main__':main()
