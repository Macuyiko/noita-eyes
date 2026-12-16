"""Independent marked re-encoding and stage-projection pair-constraint audit."""
import functools,hashlib,itertools,json,random
from pathlib import Path
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def digest(x):return hashlib.sha256(canonical(x)).hexdigest()
def merge(row,a,b,new):
    selected=[];last=-1
    for i in range(len(row)-1):
        if i>last and row[i:i+2]==[a,b]:selected.append(i);last=i+1
    starts=set(selected);gone={i+1 for i in selected}
    return [new if i in starts else v for i,v in enumerate(row) if i not in gone]
def spellings(size,rules):
    out=[[v] for v in range(size)]
    for a,b,z in rules:assert z==len(out);out.append(out[a]+out[b])
    return out
def literal(seq,words,rules):
    row=[c for v in seq for c in words[v]]
    for a,b,z in rules:row=merge(row,a,b,z)
    return row==list(seq)
def projection_graph(size,rules):
    n=size+len(rules);out=[[True]*n for _ in range(n)]
    for a,b,z in rules:
        @functools.lru_cache(None)
        def project(v):
            if v<=z:return (v,)
            u,w,new=rules[v-size];assert new==v
            return project(u)+project(w)
        projections=[project(v) for v in range(n)];bad={(a,b)}
        if a==b:bad.add((a,z))
        assert all(not any(pair in bad for pair in zip(row,row[1:])) for row in projections)
        for p in range(n):
            for q in range(n):
                if (projections[p][-1],projections[q][0]) in bad:out[p][q]=False
    return out
def audit_case(case,sequences):
    size=case['base_size'];rules=case['rules'];g=projection_graph(size,rules);words=spellings(size,rules)
    assert case['graph']==[[int(x) for x in row] for row in g]
    observed=[]
    for seq in sequences:
        actual=literal(seq,words,rules);predicted=all(g[a][b] for a,b in zip(seq,seq[1:]));assert actual==predicted
        observed.append([list(seq),actual])
    assert len(observed)==case['cases'] and digest(observed)==case['decisions_sha256'];return len(observed)
def audit(result):
    proof=result['mechanics'];frontier=[[]];expected=[];generic_cases=0
    for depth in range(3):
        next_frontier=[]
        for rules in frontier:
            expected.append(rules);n=2+depth;words=spellings(2,rules)
            if depth<2:
                for a,b in itertools.product(range(n),repeat=2):
                    if literal([a,b],words,rules):next_frontier.append(rules+[[a,b,n]])
        frontier=next_frontier
    assert len(expected)==len(proof['exhaustive'])==35
    for rules,case in zip(expected,proof['exhaustive']):
        assert rules==case['rules'] and case['base_size']==2;n=2+len(rules)
        generic_cases+=audit_case(case,itertools.chain.from_iterable(itertools.product(range(n),repeat=k) for k in range(5)))
    assert len(proof['random'])==32
    for i,item in enumerate(proof['random']):
        assert item['seed']==383001+i;rng=random.Random(item['seed']);size=2+i%2;rules=[]
        for _ in range(3+i%3):
            n=size+len(rules);words=spellings(size,rules);pairs=[(a,b) for a,b in itertools.product(range(n),repeat=2) if literal([a,b],words,rules)];a,b=rng.choice(pairs);rules.append([a,b,n])
        assert rules==item['result']['rules'] and size==item['result']['base_size']
        sequences=[[rng.randrange(size+len(rules)) for _ in range(rng.randrange(8))] for _ in range(256)];generic_cases+=audit_case(item['result'],sequences)
    special=projection_graph(2,[[0,0,2]]);assert not special[0][0] and not special[0][2] and special[2][0] and special[2][2] and proof['self_merge_negative_caught']
    model=result['model'];g=projection_graph(27,model['rules']);words=spellings(27,model['rules']);assert proof['full_graph']==[[int(x) for x in row] for row in g]
    for a,b in itertools.product(range(83),repeat=2):assert g[a][b]==literal([a,b],words,model['rules'])
    assert proof['natural_pairs_checked']==6889 and proof['forbidden_pairs']==sum(not x for row in g for x in row)
    root=Path(__file__).resolve().parents[2];old=json.loads((root/'experiments/natural_bpe/result.json').read_bytes());corpus=json.loads((root/'data/corpus.json').read_bytes());checked=0
    for index,profile in enumerate(old['profiles']):
        raw=old['plants'][index]['raw'];rows=[raw[n][1:2*len(raw[n])//3] for n in corpus['names']]
        for c in profile['fit']['frozen']['candidates']:
            key=c['key'];decoded=[[key[v] for v in row] for row in rows]
            predicted=all(g[a][b] for row in decoded for a,b in zip(row,row[1:]));actual=all(literal(row,words,model['rules']) for row in decoded)
            assert predicted==actual==c['canonical'];checked+=1
    assert checked==proof['exposed_prior_maps_checked']==448
    return g,dict(generic_cases=generic_cases,generic_grammars=67,natural_pair_checks=6889,exposed_prior_maps=checked,forbidden_pairs=proof['forbidden_pairs'])
