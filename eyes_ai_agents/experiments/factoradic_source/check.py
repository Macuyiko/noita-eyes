"""Independent lexicographic enumeration, literal subgroup and null audit."""
import copy
from functools import lru_cache
import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
I=tuple(range(6));perms=list(itertools.permutations(range(6)));rank={p:i for i,p in enumerate(perms)}
def product(a,b):return tuple(a[i] for i in b)
def inverse(p):return tuple(p.index(j) for j in range(6))
def order(p):
    q=I
    for t in range(1,721):
        q=product(q,p)
        if q==I:return t
    raise AssertionError('no finite order')
@lru_cache(None)
def closure(gens):
    values={I}
    while True:
        more=values|{product(a,b) for a in values for b in gens}
        if values==more:return frozenset(values)
        values=more
def group(gens):return closure(tuple(sorted(set(gens))))
def fixed(p):return {j for j,v in enumerate(p) if j==v}
def coset(p,G):return frozenset(product(h,p) for h in G)
def p_event(ps):
    r,s,t=ps
    return order(r)==4 and order(s)==2 and inverse(r)==t and product(s,product(r,s))==t and set.intersection(*(fixed(p) for p in ps))=={0,5} and len(group(ps))==8
def signature(ids):
    ps=[perms[i] for i in ids];G=group(ps[:3]);Q=group(ps[3:])
    return dict(ranks=ids,permutations=[list(p) for p in ps],orders=[order(p) for p in ps],fixed=[sorted(fixed(p)) for p in ps],newline_preimages=[p.index(5) for p in ps],
        P_group=sorted(rank[p] for p in G),P_order=len(G),Q_order=len(Q),east_cosets=len({coset(ps[i],G) for i in [4,6,8]}),west_cosets=len({coset(ps[i],G) for i in [3,5,7]}),P_named_D4=p_event(ps[:3]))

def main():
    r=read(OUT/'report.json');pre=read(OUT/'preflight.json')
    for f,h in r['hashes'].items():assert sha(HERE/f)==h
    assert sha(OUT/'preflight.json')==r['preflight_sha256'] and pre==dict(status='PASS',rank_roundtrips=720,S4_associativity_triples=13824,direction_conjugations=24,known_group_orders=[4,8,120])
    source_report=read(HERE/'source/report_tool.json');source_definition=read(HERE/'source/definition_tool.json')
    assert isinstance(source_report,str) and isinstance(source_definition,str) and '12,096' in source_report and 'TARGET_NEWLINE_PREIMAGES' in source_definition
    # All pure algebra controls repeated through the literal implementation.
    for p in perms:assert product(p,inverse(p))==I and product(inverse(p),p)==I
    small=list(itertools.permutations(range(4)))
    for a,b,c in itertools.product(small,repeat=3):assert tuple(a[b[c[i]]] for i in range(4))==tuple(product(a,b)[c[i]] for i in range(4))
    R=(0,2,3,4,1,5);M=(0,1,4,3,2,5);C=(0,2,3,4,5,1);T=(0,2,3,1,5,4)
    assert [len(group((R,))),len(group((R,M))),len(group((C,T)))]==[4,8,120]
    for mid in itertools.permutations(range(1,5)):
        c=(0,)+mid+(5,);back=inverse(c);a=product(c,product(R,back));b=product(c,product(M,back));assert p_event((a,b,inverse(a)))
    corpus=ROOT/'data/corpus.json';assert sha(corpus)==r['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    full=read(corpus)['full'];assert sum(map(len,full.values()))==1036;names=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];headers=[full[name][0] for name in names]
    assert r['panel_order']==names and r['selected_intervals']=={name:[0,1] for name in names} and (r['full_cells'],r['selected_header_cells'],r['unused_body_cells'])==(1036,9,1027)
    observed=signature(headers);coords=[[v//25,v//5%5] for v in headers];base=[a*25+b*5 for a,b in coords];labels=[v%5 for v in headers];target=[5,5,5,3,4,3,4,3,4]
    assert r['graph_coordinates']==coords and r['third_multiset']==sorted(labels) and r['target_newline_word']==target
    counts=dict(all=0,in_range=0,distinct=0,typed=0,p_d4=0,q_s5=0,p_d4_and_q_s5=0,full=0);survivors=[];stream=hashlib.sha256();admissible=hashlib.sha256()
    # A different enumeration: form the full9!orbit and deduplicate, then sort.
    for values in sorted(set(itertools.permutations(labels))):
        counts['all']+=1;stream.update(bytes(values));ids=[a+b for a,b in zip(base,values)]
        if any(v>82 for v in ids):continue
        counts['in_range']+=1
        if len(set(ids))<9:continue
        counts['distinct']+=1;admissible.update(bytes(ids));ps=[perms[v] for v in ids]
        typed=[p.index(5) for p in ps]==target;pd4=p_event(ps[:3]);qs5=all(fixed(p)=={0} for p in ps[3:]) and len(group(ps[3:]))==120
        counts['typed']+=typed;counts['p_d4']+=pd4;counts['q_s5']+=qs5;counts['p_d4_and_q_s5']+=bool(pd4 and qs5)
        if typed and pd4 and qs5:
            sig=signature(ids)
            if sig['east_cosets']==3 and sig['west_cosets']==1:counts['full']+=1;survivors.append(dict(third=list(values),signature=sig))
    def validate(report):
        assert report['counts']==counts and report['observed']==observed and report['survivors']==survivors
        assert report['assignment_stream_sha256']==stream.hexdigest() and report['admissible_stream_sha256']==admissible.hexdigest()
    validate(r)
    assert counts==dict(all=22680,in_range=15120,distinct=12096,typed=6,p_d4=136,q_s5=80,p_d4_and_q_s5=4,full=2)
    actual=tuple(labels);swapped=list(labels);swapped[3],swapped[7]=swapped[7],swapped[3]
    assert {tuple(s['third']) for s in survivors}=={actual,tuple(swapped)} and coords[3]==coords[7] and r['classes_under_W2_W4_swap']==1
    G=group([perms[v] for v in headers[:3]]);geom=group((R,M));geocheck=dict(P_group=sorted(rank[p] for p in G),literal_geometric_D4=sorted(rank[p] for p in geom),equal=G==geom,intersection=sorted(rank[p] for p in G&geom))
    assert r['geometric_check']==geocheck and not geocheck['equal'] and len(geocheck['intersection'])==4
    assert r['source_selected_statistic'] and not r['out_of_sample_prediction'] and not r['body_decoder'] and not r['creator_authentication'] and not r['solution_claim']
    for damage in ['count','permutation','survivor']:
        bad=copy.deepcopy(r)
        if damage=='count':bad['counts']['full']+=1
        elif damage=='permutation':bad['observed']['permutations'][0][1]=0
        else:bad['survivors'][0]['third'][0]=4
        try:validate(bad)
        except AssertionError:pass
        else:raise AssertionError('damaged real report accepted')
    audit=dict(status='PASS',checker_sha256=sha(__file__),report_sha256=sha(OUT/'report.json'),counts=counts,conditional_fraction_reduced='1/6048',
        survivor_classes_under_named_swap=1,literal_geometric_group_equal=False,geometric_intersection_size=4,damaged_artifacts_rejected=3,
        limitation='Exact reproduction of SOURCE-SELECTED exposed9header conditional event only, not a globalp-value/heldoutprediction/authentic metadata/bodydecoder/Noitasolution; same-agent independent implementation.')
    with (OUT/'audit.json').open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2)
    print(json.dumps(audit))
if __name__=='__main__':main()
