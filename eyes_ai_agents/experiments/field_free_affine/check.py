from itertools import combinations,permutations,product
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
r=json.loads((HERE/'result.json').read_bytes());t=json.loads((HERE/'tuple_result.json').read_bytes())
for p,h in r['hashes'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
for p,h in t['hashes'].items():assert hashlib.sha256((HERE/p).read_bytes()).hexdigest()==h,p
rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
maps=[{int(x):y for x,y in m.items()} for m in r['maps']]
assert maps==[dict(zip(rows['E4'][68:102],rows['W4'][71:105])),dict(zip(rows['W1'][29:57],rows['E2'][34:62])),dict(zip(rows['E2'][39:71],rows['E2'][74:106]))]
def expanded(ms):
    out={i+1:m for i,m in enumerate(ms)};out.update({-i:{y:x for x,y in m.items()} for i,m in list(out.items())});return out
def follow(w,x,ms):
    for g in w:
        if x not in ms[g]:return None
        x=ms[g][x]
    return x
def cert(c,ms):
    ms=expanded(ms)
    if 'left_word' in c:
        points=c['points'];assert len({x['start'] for x in points})==3
        for i,p in enumerate(points):
            a=follow(c['left_word'],p['start'],ms);b=follow(c['right_word'],p['start'],ms)
            assert (a,b)==(p['left'],p['right']) and (a==b)==(i<2)
    else:
        start,end=c['start'],c['end'];assert len(set(start))==len(set(end))==3
        assert start[:2]==end[:2] and start[2]!=end[2]
        assert [follow(c['word'],x,ms) for x in start]==end
def graph_audit(ms,N):
    parent={};size={};edges=cycles=0
    def find(x):
        if x not in parent:parent[x]=x;size[x]=1
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    for m in ms:
        for triple in permutations(m,3):
            target=tuple(m[x] for x in triple);a=find(triple);b=find(target);edges+=1
            if a==b:cycles+=1
            else:
                if size[a]<size[b]:a,b=b,a
                parent[b]=a;size[a]+=size[b]
    projections={};components=set();largest=0
    for vertex in parent:
        root=find(vertex);components.add(root);key=(root,vertex[0],vertex[1])
        assert key not in projections or projections[key]==vertex[2]
        projections[key]=vertex[2];largest=max(largest,size[root])
    return dict(vertices=len(parent),directed_generator_edges=edges,components=len(components),largest_component=largest,cycles=cycles)
actual_graph=graph_audit(maps,83);pair_graph=graph_audit(maps[:2],83)
for expected,got in [(t['actual'],actual_graph),(t['pair'],pair_graph)]:
    assert expected['certificate'] is None
    for k in ['vertices','directed_generator_edges','components','largest_component']:assert expected[k]==got[k]
assert actual_graph['cycles']==0
# Independent exhaustive bounded-word comparison, without agreement indexing.
signed=expanded(maps);alpha=list(signed);unique={};words=0
for length in range(7):
    for word in product(alpha,repeat=length):
        if any(a==-b for a,b in zip(word,word[1:])):continue
        words+=1;partial={}
        for x in range(83):
            y=follow(word,x,signed)
            if y is not None:partial[x]=y
        if len(partial)>=3:unique.setdefault(tuple(sorted(partial.items())),partial)
assert words==r['actual']['words']==23437 and len(unique)==r['actual']['kept_maps']
for a,b in combinations(unique.values(),2):
    shared=a.keys()&b.keys()
    same=sum(a[x]==b[x] for x in shared)
    assert not(same>=2 and any(a[x]!=b[x] for x in shared))
for c,ct in zip(r['controls'],t['controls']):
    ms=[{int(x):y for x,y in m.items()} for m in c['maps']];q=c['q'];assert sorted(q)==list(range(c['p']))
    assert all((q[y]-a*q[x]-b)%c['p']==0 for m,(a,b) in zip(ms,c['parameters']) for x,y in m.items())
    assert c['result']['certificate'] is None and ct['positive']['certificate'] is None
    if 'negative_maps' in c:
        negative=[{int(x):y for x,y in m.items()} for m in c['negative_maps']];cert(c['negative_result']['certificate'],negative);cert(ct['negative']['certificate'],negative)
out=dict(status='PASS',bounded_words=words,bounded_maps=len(unique),actual_triple_graph=actual_graph,pair_triple_graph=pair_graph,
         no_observed_path_affine_falsifier_of_any_length=True,affine_extension_decided=False,
         result_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),tuple_result_sha256=hashlib.sha256((HERE/'tuple_result.json').read_bytes()).hexdigest(),checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
(HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
