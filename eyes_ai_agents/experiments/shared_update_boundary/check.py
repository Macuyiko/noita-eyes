import hashlib,itertools,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()

def columns(rows,h):
    events=set();comparisons=0;end=max(2*len(row)//3 for row in rows.values())
    for raw in range(h,end-1):
        left={n:row[raw] for n,row in rows.items() if raw<2*len(row)//3};right={n:row[raw+1] for n,row in rows.items() if raw+1<2*len(row)//3}
        comparisons+=len(left)*len(right)-len(set(left)&set(right))
        a={};b={}
        for n,value in left.items():a.setdefault(value,set()).add(n)
        for n,value in right.items():b.setdefault(value,set()).add(n)
        for value in set(a)&set(b):
            for early,later in itertools.product(a[value],b[value]):
                if early!=later:events.add((early,later,raw,raw+1,value))
    return events,comparisons

def checkcase(rows,case):
    expected,count=columns(rows,case['raw_start']);actual=set()
    for witness in case['matches']:
        a=witness['early_panel'];b=witness['later_panel'];i=witness['early_raw'];j=witness['later_raw'];value=witness['value']
        assert a!=b and j==i+1 and i>=case['raw_start'] and i<2*len(rows[a])//3 and j<2*len(rows[b])//3
        assert rows[a][i]==rows[b][j]==value and witness['early_span']==[i,i+1] and witness['later_span']==[j,j+1]
        actual.add((a,b,i,j,value))
    assert actual==expected and len(actual)==len(case['matches']) and case['comparisons']==count
    assert case['status']==('REFUTED_HARD_COMMON_PHASE_SHARED_UPDATE' if expected else 'UNKNOWN_NO_WITNESS')

def physical(C,perm,word):
    n=len(C);positions=[C.index(c) for c in range(n)];inverse=[None]*n
    for new,old in enumerate(perm):inverse[old]=new
    out=[]
    for head in word:out.append(positions.index(head));positions=[inverse[p] for p in positions]
    return out

def main():
    result=json.loads((P/'result.json').read_bytes());path=R/'data/corpus.json';corpus=json.loads(path.read_bytes());rows=corpus['full']
    assert result['corpus_sha256']==sha(path.read_bytes()) and sum(map(len,rows.values()))==1036
    assert result['source_receipt_sha256']==sha((R/'experiments/community_xgak_definition/receipt.json').read_bytes())
    assert result['code_sha256']==sha((P/'run.py').read_bytes()) and result['plan_sha256']==sha((P/'PLAN.md').read_bytes())
    total=0
    for record in result['tiny']:
        n=record['n'];cases=valid=0
        for perm in itertools.permutations(range(n)):
            inverse=[perm.index(x) for x in range(n)]
            for mask in range(1<<n):
                # For each possible earlier head, inspect the next head that
                # would repeat it. Independent inverse rather than P(H) union.
                clash=any(mask>>head&1 and mask>>inverse[head]&1 for head in range(n));cases+=1;valid+=not clash
        assert record['cases']==cases and record['valid']==valid;total+=cases
    assert total==50360
    cells=0;assert len(result['fixtures'])==6
    for index,fixture in enumerate(result['fixtures']):
        key=fixture['key'];C=key['C'];perm=key['P'];H=set(key['H'])
        assert fixture['seed']==359001+index and fixture['key_sha256']==sha(canonical(key))
        assert sorted(C)==sorted(perm)==list(range(83)) and len(H)==37
        assert all(perm.index(head) not in H for head in H)
        todo=set(range(83));lengths=[]
        while todo:
            size=0;p=min(todo)
            while p in todo:todo.remove(p);size+=1;p=perm[p]
            lengths.append(size)
        assert sorted(lengths)==sorted(fixture['cycle_lengths'])
        for name,row in fixture['rows'].items():
            word=fixture['words'][name];assert len(row)==len(rows[name]) and set(word)<=H
            assert row==physical(C,perm,word);cells+=len(row)
        for h in (0,1):assert not columns(fixture['rows'],h)[0]
    assert cells==6216 and len(result['cases'])==2
    for case in result['cases']:checkcase(rows,case)
    pi=result['global_invariance']['permutation'];assert sorted(pi)==list(range(83));renamed={n:[pi[c] for c in row] for n,row in rows.items()}
    for original,transport in zip(result['cases'],result['global_invariance']['cases']):
        checkcase(renamed,transport);assert original['raw_start']==transport['raw_start']
        assert [{**w,'value':pi[w['value']]} for w in original['matches']]==transport['matches']
    toy=result['outside_hard_guarantee'];assert set(toy['H'])&{toy['P'][h] for h in toy['H']}
    for name,word in toy['words'].items():
        row=physical(toy['C'],toy['P'],word);assert row==toy['rows'][name] and all(a!=b for a,b in zip(row,row[1:]))
    assert toy['rows']['B'][0]==toy['rows']['A'][1]==1
    receipt=dict(status='PASS',tiny_cases=total,physical_fixture_cells=cells,actual_matches={str(c['raw_start']):len(c['matches']) for c in result['cases']},result_sha256=sha((P/'result.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()))
    (P/'check.json').write_bytes(json.dumps(receipt,indent=2).encode()+b'\n');print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
