import functools
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
DECODER=ROOT/'experiments/pivot_unknown_chart/audit.py'
spec=importlib.util.spec_from_file_location('independent_decoder',DECODER)
A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)
PAIRS=list(itertools.combinations(range(13),2));HEADS=list(itertools.combinations(range(1,13),2))


def extensions(n,edges):
    successors=[0]*n
    for a,b in edges:
        successors[a-1]|=1<<(b-1)
    @functools.lru_cache(None)
    def last(mask):
        if not mask:
            return 1
        return sum(last(mask^(1<<v)) for v in range(n) if mask&(1<<v) and not successors[v]&mask)
    return last((1<<n)-1)


def move(n,i,j):
    p=list(range(n));p[0]=j;p[i]=0;p[j]=i;return p


def conjugate(sigma,i,j):
    old=move(len(sigma),i,j);out=[None]*len(sigma)
    for x,y in enumerate(old):
        out[sigma[x]]=sigma[y]
    return out


def tiny():
    subsets=identities=0
    for n in range(3,7):
        heads=list(itertools.combinations(range(1,n),2));preserved=[]
        for tail in itertools.permutations(range(1,n)):
            sigma=(0,)+tail;bits=0
            for k,(a,b) in enumerate(heads):
                got=conjugate(sigma,a,b);lo,hi=sorted((sigma[a],sigma[b]));expected=move(n,lo,hi)
                if sigma[a]<sigma[b]:
                    assert got==expected;bits|=1<<k
                else:
                    inverse=[expected.index(x) for x in range(n)];assert got==inverse and got!=expected
                identities+=1
            preserved.append(bits)
        for mask in range(1<<len(heads)):
            edges=[e for k,e in enumerate(heads) if mask&(1<<k)]
            assert extensions(n-1,edges)==sum(bits&mask==mask for bits in preserved)
            subsets+=1
    return subsets,identities


def main():
    d=json.loads((HERE/'result.json').read_bytes())
    for name,h in d['hashes'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];lengths=[len(full[n]) for n in A.NAMES]
    src=A.regenerate(650000,13,5,37,lengths)
    assert src==json.loads((ROOT/'experiments/pivot_unknown_chart/source.json').read_bytes())
    edges=[HEADS[c] for c in src['palette'] if c<66]
    assert [list(e) for e in edges]==d['edges']
    count=extensions(12,edges);assert count==d['dp_count']==216 and not d['capped']
    sigmas=set();charts=set();words=set();identities=0
    for r in d['records']:
        sigma=r['sigma'];assert sorted(sigma)==list(range(13)) and sigma[0]==0
        assert all(sigma[a]<sigma[b] for a,b in edges)
        sigmas.add(tuple(sigma));charts.add(tuple(r['chart']))
        assert sorted(r['chart'])==list(range(83))
        for c,value in enumerate(src['canonical_chart']):
            if value>=78:
                assert r['chart'][c]==value
            else:
                a,b=PAIRS[value]
                assert set(PAIRS[r['chart'][c]])=={sigma[a],sigma[b]}
        for a,b in edges:
            assert conjugate(sigma,a,b)==move(13,sigma[a],sigma[b]);identities+=1
        mapping=[]
        for a,b in HEADS:
            mapping.append(HEADS.index(tuple(sorted((sigma[a],sigma[b])))))
        mapping+=list(range(66,71));assert mapping==r['code_map'] and len(set(mapping))==71
        decoded=A.decode(src['rows'],r['chart'],13,5,37)
        expected=[[mapping[c] for c in row] for row in src['canonical_inputs']]
        assert decoded==expected and decoded is not None
        assert A.digest(decoded)==r['decoded_sha256'] and A.digest(r['chart'])==r['chart_sha256']
        words.add(r['decoded_sha256'])
    assert len(sigmas)==len(charts)==len(d['records'])==count
    one=json.loads((ROOT/'experiments/pivot_unknown_chart/result.json').read_bytes())
    parallel=json.loads((ROOT/'experiments/pivot_unknown_chart/parallel_result.json').read_bytes())
    assert one['result']['key_cap']==parallel['key_cap']==d['raw_chart_cap']==128<count
    assert d['cap_smaller_than_constructed_gauge_orbit']
    subsets,small_identities=tiny()
    report=dict(status='PASS',exact_order_compatible_gauge_keys=count,distinct_numeric_input_words=len(words),
                source_cell_replays=count*1036,large_generator_conjugacies=identities,
                tiny_palette_subsets=subsets,tiny_generator_conjugacies=small_identities,
                raw_cap=128,raw_completeness_gate_unattainable=True,
                scope='Source650000 gauge orbit; not all compatible keys and not an actual Eyes fit',
                independent_decoder_sha256=hashlib.sha256(DECODER.read_bytes()).hexdigest(),
                receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
                audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report),flush=True)


if __name__=='__main__':
    main()
