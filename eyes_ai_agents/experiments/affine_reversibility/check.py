import hashlib,itertools,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()

def main():
    result=json.loads((P/'result.json').read_bytes());corpuspath=R/'data/corpus.json';corpus=json.loads(corpuspath.read_bytes())
    assert result['corpus_sha256']==sha(corpuspath.read_bytes()) and sum(map(len,corpus['full'].values()))==1036
    assert result['code_sha256']==sha((P/'run.py').read_bytes()) and result['plan_sha256']==sha((P/'PLAN.md').read_bytes())
    checked=0
    for record in result['small']:
        p=record['field'];operations=list(itertools.product(range(p),repeat=2));edges=set()
        # Build collision graph by grouping all code outputs, not decoder maps.
        for state in range(p):
            buckets={}
            for code,(a,b) in enumerate(operations):buckets.setdefault((a*state+b)%p,[]).append(code)
            for bucket in buckets.values():edges.update(itertools.combinations(bucket,2))
        # Every edge joins different slopes, and every such pair is an edge.
        expected={(i,j) for i in range(len(operations)) for j in range(i+1,len(operations)) if operations[i][0]!=operations[j][0]}
        assert edges==expected
        flags=(P/record['flags_file']).read_bytes();assert sha(flags)==record['flags_sha256'] and len(flags)==record['cases']==3**(p*p)
        valid_count=0
        for index,colors in enumerate(itertools.product(range(3),repeat=p*p)):
            admissible=all(not colors[i] or not colors[j] or colors[i]==colors[j] for i,j in edges)
            assert flags[index]==int(admissible)
            active_meanings={c for c in colors if c};active_slopes={a for (a,b),c in zip(operations,colors) if c}
            assert admissible==(len(active_meanings)<=1 or len(active_slopes)<=1)
            valid_count+=admissible;checked+=1
        assert valid_count==record['valid']
    assert len(result['intersections'])==6806
    seen=set()
    for da,db,root in result['intersections']:
        assert (da,db) not in seen and 1<=da<83 and 0<=db<83;seen.add((da,db))
        assert [x for x in range(83) if (da*x+db)%83==0]==[root]
    assert seen==set(itertools.product(range(1,83),range(83)))
    for db in range(1,83):assert all(db%83!=0 for x in range(83))
    witnesses=result['coverage']['witnesses'];states=set();edge_count=0
    for n in corpus['names']:
        row=corpus['full'][n]
        for raw in range(2,2*len(row)//3):states.add(row[raw-1]);edge_count+=1
    assert states==set(range(83)) and edge_count==result['coverage']['edge_count']==670 and {int(k) for k in witnesses}==states
    for key,w in witnesses.items():
        row=corpus['full'][w['panel']];raw=w['current_raw']
        assert 2<=raw<2*len(row)//3 and w['interval']==[raw-1,raw+1]
        assert int(key)==w['previous']==row[raw-1] and w['current']==row[raw]
    pi=result['global_invariance']['permutation'];assert sorted(pi)==list(range(83));transport=result['global_invariance']['witnesses']
    assert {int(k) for k in transport}==states
    for k,w in witnesses.items():
        t=transport[str(pi[int(k)])]
        assert t=={**w,'previous':pi[w['previous']],'current':pi[w['current']]}
    transitions=0
    assert len(result['fixtures'])==8
    for index,fixture in enumerate(result['fixtures']):
        assert fixture['seed']==356001+index
        key=fixture['key'];assert sha(canonical(key))==fixture['key_sha256'];I=key['I'];O=key['O'];a=key['a'];meanings=key['meanings']
        assert sorted(I)==sorted(O)==list(range(83)) and 0<=a<83 and len(meanings)==83 and all(0<=c<37 for c in meanings)
        if index<4:assert I==O
        rows=fixture['transitions'];assert len(rows)==6889;seen_pairs=set()
        for previous in range(83):
            by_output={}
            for b in range(83):
                target=(a*I[previous]+b)%83;current=next(y for y in range(83) if O[y]==target)
                assert current not in by_output;by_output[current]=(b,meanings[b])
            assert len(by_output)==83
            for p,b,current,meaning in rows[83*previous:83*(previous+1)]:
                assert p==previous and (p,b) not in seen_pairs;seen_pairs.add((p,b))
                assert by_output[current]==(b,meaning);transitions+=1
        collision=fixture['mixed_slope_collision'];previous=collision['previous'];current=collision['current'];codes=collision['codes']
        assert codes[0][0]!=codes[1][0] and codes[0][2]!=codes[1][2]
        assert all(O[current]==(a*I[previous]+b)%83 for a,b,meaning in codes)
        assert str(previous) in witnesses
    # Explicit boundaries: state-dependent availability can remove intersections.
    assert len(result['boundaries']['availability'])==5
    for entry in result['boundaries']['availability']:
        x=entry['state'];expected=[['A',x]]+([['B',2*x%5]] if x else [])
        assert entry['allowed']==expected and len({y for _,y in expected})==len(expected)
    # Verify reversible full-state updates and their later visible separation.
    universe=set(itertools.product(range(5),range(2)))
    A={s:s for s in universe};B={(x,h):(2*x%5,1-h) for x,h in universe};F={(x,h):((x+h+1)%5,h) for x,h in universe}
    assert set(A.values())==set(B.values())==set(F.values())==universe
    hidden=result['boundaries']['hidden'];left=A[(0,0)];right=B[(0,0)]
    assert hidden==dict(start=[0,0],after_A=list(left),after_B=list(right),flush_A=list(F[left]),flush_B=list(F[right]),all_maps_bijective=True)
    assert left[0]==right[0] and F[left][0]!=F[right][0]
    receipt=dict(status='PASS',small_assignments=checked,normalized_intersections=6806,known_key_transitions=transitions,reached_states=len(states),prefix_edges=edge_count,result_sha256=sha((P/'result.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()))
    (P/'check.json').write_bytes(json.dumps(receipt,indent=2).encode()+b'\n');print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
