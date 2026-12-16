"""Independent literal witness/certificate audit, never imports the matching solver."""
import copy
import functools
import hashlib
import itertools
import json
from pathlib import Path
import random

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
P=list(itertools.permutations(range(6)))[:120];RANK={p:i for i,p in enumerate(P)}
def compose(a,b):return tuple(a[j] for j in b)
COS=sorted({tuple(sorted((x,RANK[compose(P[80],p)]))) for x,p in enumerate(P)})
CLASS={x:c for c,pair in enumerate(COS) for x in pair}
AVAILABLE=[{g for g in range(83) if any(x!=0 and RANK[compose(P[g],P[x])]<83 for x in pair)} for pair in COS];UNIVERSE=set(range(83))
def valid_matching(vertices,edges,matching):
    known={tuple(sorted(e)) for e in edges};used=[]
    for a,b in matching:
        assert a!=b and a in vertices and b in vertices and tuple(sorted((a,b))) in known;used.extend([a,b])
    assert len(used)==len(set(used))
def brute(n,edges):
    neighbor=[set() for _ in range(n)]
    for a,b in edges:neighbor[a].add(b);neighbor[b].add(a)
    @functools.lru_cache(None)
    def recurse(nodes):
        if not nodes:return 0
        a=nodes[0];remaining=nodes[1:];answer=recurse(remaining)
        for b in remaining:
            if b in neighbor[a]:answer=max(answer,1+recurse(tuple(v for v in remaining if v!=b)))
        return answer
    return recurse(tuple(range(n)))
def certificate(vertices,edges,c,matching_size):
    removed=set(c['removed']);assert len(removed)==len(c['removed']) and removed<=set(vertices)
    comps=c['components'];flatten=[v for comp in comps for v in comp]
    assert all(comp for comp in comps) and len(flatten)==len(set(flatten)) and set(flatten)==set(vertices)-removed
    membership={v:i for i,comp in enumerate(comps) for v in comp}
    for a,b in edges:
        if a not in removed and b not in removed:assert membership[a]==membership[b]
    # Connectivity is not needed for this upper bound; no edges between odd
    # blocks suffices. Check it anyway to establish the reported components.
    adjacency={v:set() for v in vertices}
    for a,b in edges:adjacency[a].add(b);adjacency[b].add(a)
    for comp in comps:
        seen={comp[0]};todo=[comp[0]]
        while todo:
            v=todo.pop()
            for u in adjacency[v]-removed-seen:seen.add(u);todo.append(u)
        assert seen==set(comp)
    odd=sum(len(comp)%2 for comp in comps);bound=len(removed)+sum(len(comp)//2 for comp in comps)
    assert odd==c['odd_components'] and bound==c['matching_upper_bound']==matching_size
def key_total(key,size):
    assert len(key)==60 and set(key)==set(range(size))
    for color in range(size):
        assert set().union(*(AVAILABLE[c] for c,v in enumerate(key) if v==color))==UNIVERSE
def stream_valid(key,stream):
    word=stream['plaintext_colors'];ops=stream['operators'];states=stream['raw_states']
    assert len(word)==len(ops)==1000 and len(states)==1001 and states[0]==0
    for color,x,g,h in zip(word,ops,states,states[1:]):
        assert x!=0 and 0<=g<83 and 0<=h<83 and g!=h and key[CLASS[x]]==color
        assert compose(P[g],P[x])==P[h]
        # Decode independently from the pair of states, not stored operator.
        inv=tuple(P[g].index(j) for j in range(6));delta=RANK[compose(inv,P[h])];assert key[CLASS[delta]]==color
def reject(fn):
    try:fn()
    except (AssertionError,IndexError,KeyError,ValueError):return
    raise AssertionError('Damaged witness was accepted')
def main():
    r=read(OUT/'report.json')
    for f,h in r['hashes'].items():assert sha(HERE/f)==h
    assert sha(ROOT/'experiments/total_factoradic/results/report.json')==r['N100_report_sha256']
    assert sha(ROOT/'experiments/factoradic_walk/kernel.py')==r['kernel_sha256']
    assert [str(sum(1<<g for g in a)) for a in AVAILABLE]==r['available_state_masks'];assert len({frozenset(a) for a in AVAILABLE})==r['distinct_masks']==30
    universal=[c for c,a in enumerate(AVAILABLE) if a==UNIVERSE];assert universal==r['universal_classes']==[1,4,5]
    vertices=[c for c in range(60) if c not in universal];edges=[list(e) for e in itertools.combinations(vertices,2) if AVAILABLE[e[0]]|AVAILABLE[e[1]]==UNIVERSE]
    assert vertices==r['vertices'] and edges==r['edges'] and len(edges)==833
    valid_matching(vertices,edges,r['matching']);assert len(r['matching'])==r['maximum_matching_size']==28
    certificate(vertices,edges,r['upper_certificate'],28)
    for item in r['vertex_deleted_matchings']:
        assert item['removed'] in vertices;valid_matching(set(vertices)-{item['removed']},edges,item['matching']);assert len(item['matching'])<=28
    assert {v['removed'] for v in r['vertex_deleted_matchings']}==set(vertices)
    assert r['exposed_vertices']==[v['removed'] for v in r['vertex_deleted_matchings'] if len(v['matching'])==28]
    cases=r['calibration'];assert len(cases)==1200
    seen={}
    for case in cases:
        n=case['n'];valid_matching(range(n),case['edges'],case['matching']);assert len(case['matching'])==case['maximum']==brute(n,case['edges'])
        if case['kind']=='exhaustive':
            possible=list(itertools.combinations(range(n),2));assert case['edges']==[list(e) for i,e in enumerate(possible) if case['bits']>>i&1];seen.setdefault(n,set()).add(case['bits'])
    assert all(seen[n]==set(range(1<<(n*(n-1)//2))) for n in range(6))
    assert [c['alphabet_size'] for c in r['constructions']]==[26,27,29,30]
    channels=0
    for c in r['constructions']:
        assert c['status']=='CONSTRUCTED_COMPATIBILITY_ONLY';key=c['mapping'];size=c['alphabet_size'];assert digest(key)==c['key_sha256'];key_total(key,size);expected=[0]*60
        groups=[[u] for u in universal]+r['matching'][:size-3];assert groups==c['groups']
        for color,pool in enumerate(groups):
            for v in pool:expected[v]=color
        assert key==expected;count=0
        for g in range(83):
            for color in range(size):
                ops=[x for v,pair in enumerate(COS) if key[v]==color for x in pair if x and RANK[compose(P[g],P[x])]<83];assert ops
                for x in ops:assert key[CLASS[x]]==color and RANK[compose(P[g],P[x])]!=g;count+=1
        assert count==c['valid_channels'];channels+=count
        for i,s in enumerate(c['streams']):
            seed=int.from_bytes(hashlib.sha256(f'N101|{size}|stream|{i}'.encode()).digest()[:8],'big');assert seed==s['seed'];rng=random.Random(seed);assert s['plaintext_colors']==[rng.randrange(size) for _ in range(1000)];stream_valid(key,s)
    # Consequence of the already-frozen matching, no extra solver trial:
    # 3 singleton covers +28 disjoint pair covers can yield31 colors;
    # with only3 universal singletons any partition has at most floor(63/2)=31.
    groups=[[u] for u in universal]+r['matching'];key=[0]*60
    for color,pool in enumerate(groups):
        for v in pool:key[v]=color
    key_total(key,31);assert r['trivial_any_cover_color_upper']==31
    bad=copy.deepcopy(r['matching']);bad[0][1]=bad[0][0];reject(lambda:valid_matching(vertices,edges,bad))
    cert=copy.deepcopy(r['upper_certificate']);cert['matching_upper_bound']+=1;reject(lambda:certificate(vertices,edges,cert,28))
    first=r['constructions'][0];badkey=[0]*60;badkey[next(c for c in range(60) if c not in universal)]=1;reject(lambda:key_total(badkey,2))
    s=copy.deepcopy(first['streams'][0]);s['raw_states'][1]=s['raw_states'][0];reject(lambda:stream_valid(first['mapping'],s))
    corpus=ROOT/'data/corpus.json';assert sha(corpus)==r['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';assert sum(map(len,read(corpus)['full'].values()))==1036
    assert r['language_fits']==0 and not r['solution_claim']
    audit=dict(status='PASS',report_sha256=sha(OUT/'report.json'),checker_sha256=sha(__file__),maximum_pairs=28,maximum_total_colors=31,calibration_graphs=len(cases),constructed_sizes=[26,27,29,30],checked_stream_symbols=16000,valid_channels=channels,damaged_artifacts_rejected=4,limitation='Design-model compatibility only; not Noita key, language, plaintext, authorship, or recovery of unknown meaningful text.')
    with (OUT/'audit.json').open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2)
    print(json.dumps(audit))
if __name__=='__main__':main()
