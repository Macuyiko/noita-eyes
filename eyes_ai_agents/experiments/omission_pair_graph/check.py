"""No producer imports. BFS/degrees and exhaustive vertex-word signatures."""
import collections,hashlib,itertools,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
r=json.loads((P/'result.json').read_bytes())
assert r['corpus_sha256']==sha((ROOT/'data/corpus.json').read_bytes())
assert r['code_sha256']==sha((P/'run.py').read_bytes()) and r['plan_sha256']==sha((P/'PLAN.md').read_bytes())
corpus=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];lengths=list(map(len,corpus.values()));assert sum(lengths)==1036
sources={}
for name,h in r['source_hashes'].items():
    raw=(ROOT/name).read_bytes();assert sha(raw)==h
    sources['N299' if 'polyphonic_viterbi/' in name.replace('\\','/') else 'N300']=json.loads(raw)

def graph(pairs):
    vertices=sorted(set(v for pair in pairs for v in pair))
    degree={v:sum(int(a==v)+int(b==v) for a,b in pairs) for v in vertices}
    adjacency={v:set() for v in vertices}
    for a,b in pairs:adjacency[a].add(b);adjacency[b].add(a)
    unseen=set(vertices);components=[]
    while unseen:
        frontier={min(unseen)};seen=set()
        while frontier:
            seen.update(frontier);frontier=set.union(*(adjacency[v] for v in frontier))-seen
        components.append(sorted(seen));unseen-=seen
    components.sort();odd=[v for v in vertices if degree[v]%2]
    return dict(degrees={str(v):degree[v] for v in vertices},components=components,odd=odd,compatible=len(components)==1 and len(odd) in (0,2))

def signature(edges):return tuple(sorted(collections.Counter(tuple(sorted(pair)) for pair in edges).items()))
tinycounts=collections.Counter();total=0;vertex_words=0
types=list(itertools.combinations_with_replacement(range(3),2))
for n in range(1,5):
    traversable=set()
    for word in itertools.product(range(3),repeat=n+1):
        traversable.add(signature(zip(word,word[1:])));vertex_words+=1
    for pairs in itertools.product(types,repeat=n):
        compatible=graph(pairs)['compatible'];assert compatible==(signature(pairs) in traversable)
        tinycounts['compatible' if compatible else 'incompatible']+=1;total+=1
assert total==r['fixtures']['total']==1554 and dict(tinycounts)==r['fixtures']['counts']
for pairs,expected in r['fixtures']['special']:assert graph(pairs)['compatible']==expected

expected={}
for family,source in sources.items():
    keylist='restarts' if family=='N299' else 'sweeps'
    for lang in ('en','fi'):
        for i,(fit,plant) in enumerate(zip(source['fits'][lang],source['plants'][lang])):
            for j,key in enumerate(fit[keylist]):expected[f'{family}/{lang}/{i}/{keylist}/{j}']=(key['key'],key['key_sha256'],j==fit['selected'],'fitted',plant,lang,i)
            expected[f'{family}/{lang}/{i}/true']=(plant['pairs'],plant['reading_sha256'],False,'true',plant,lang,i)
assert len(r['records'])==len(expected)==104 and len({rec['id'] for rec in r['records']})==104
counts=collections.Counter();selected=0;odd_fitted=[];positive_keys=0;within=0
for rec in r['records']:
    flat,h,is_selected,kind,plant,lang,case=expected[rec['id']]
    assert rec['kind']==kind and rec['selected']==is_selected and rec['lang']==lang and rec['case']==case
    assert rec['input_map_sha256']==h==sha(dump(flat)) and rec['pairs']==[flat[t:t+2] for t in range(0,166,2)]
    info=graph(rec['pairs']);assert info==rec['graph']
    counts[kind+'_compatible' if info['compatible'] else kind+'_incompatible']+=1
    if kind=='fitted':odd_fitted.append(len(info['odd']))
    if is_selected:selected+=1;assert not info['compatible']
    renamed=[None]*83
    for c,(a,b) in enumerate(rec['pairs']):renamed[(17*c+7)%83]=[rec['alphabet_size']-1-a,rec['alphabet_size']-1-b]
    other=graph(renamed)
    assert info['compatible']==other['compatible'] and len(info['odd'])==len(other['odd'])
    assert sorted(info['degrees'].values())==sorted(other['degrees'].values())
    assert sorted(map(len,info['components']))==sorted(map(len,other['components']))
    assert rec['renamed_input_sha256']==sha(dump([v for pair in renamed for v in pair]))
    w=rec['witness'];assert (w is not None)==info['compatible']
    if w is not None:
        C=w['C'];F=w['F'];assert sorted(C)==list(range(83)) and len(F)==83
        assert w['key_sha256']==sha(dump([C,F,w['first_lower']]))
        q={c:i for i,c in enumerate(C)}
        for c,pair in enumerate(rec['pairs']):
            j=q[c];nominal=[F[j],F[j-1] if j else w['first_lower']]
            assert sorted(nominal)==sorted(pair)
        positive_keys+=1
        if kind=='true':
            assert rec['plant_input_sha256']==plant['input_sha256']==sha(dump(plant['rows']))
            decoded=[[F[q[c]-int(t>0 and q[row[t-1]]<q[c])] for t,c in enumerate(row)] for row in plant['rows']]
            assert list(map(len,decoded))==lengths
            assert all(ch in rec['pairs'][c] for row,out in zip(plant['rows'],decoded) for c,ch in zip(row,out))
            assert rec['witness_full_decode_sha256']==sha(dump(decoded));within+=1036
assert counts==dict(fitted_incompatible=96,true_compatible=8) and selected==8 and positive_keys==8 and within==8288
out=dict(result_sha256=sha((P/'result.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()),tiny_graphs=total,exhaustive_vertex_words=vertex_words,counts=dict(counts),selected_incompatible=selected,positive_pair_keys=positive_keys,fullshape_reading_membership_cells=within,fitted_odd_range=[min(odd_fitted),max(odd_fitted)],scope='Exactnominalpairmapcompatibilityonly/not actualplaintext or originalkeyrecovery')
(P/'check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
