"""Independent physical-order oracle/artifact audit; imports no producer."""
import copy
import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))

def decode(deck,k,rows):
    answer=[]
    for row in rows:
        # Different motion representation: inverse positions, not pop/insert.
        position={v:i for i,v in enumerate(deck)};out=[]
        for c in row:
            p=position[c];out.append(p)
            position={v:(k if v==c else q-1 if p<q<=k else q+1 if k<=q<p else q) for v,q in position.items()}
        answer.append(out)
    return answer

def compatible(deck,k,p):
    q=decode(deck,k,p['rows']);used={x for row in q for x in row}
    return len(used)<=p['cap'] and (p['allow_center'] or k not in used) and all(q[a][s:s+l]==q[b][t:t+l] for a,s,b,t,l in p['alignments'])

def validate(key,p):
    d=key['deck'];k=key['depth'];S=key['active']
    assert sorted(d)==list(range(p['n'])) and k==len(p['left']) and d[k]==p['H'] and set(d[:k])==set(p['left'])
    q=decode(d,k,p['rows']);assert q==key['prefix_slots']
    assert sorted({x for row in q for x in row})==sorted(S) and len(S)==len(set(S))
    assert compatible(d,k,p)

def oracle(p):
    k=len(p['left']);right=sorted(set(range(p['n']))-{p['H']}-set(p['left']))
    return any(compatible(list(a)+[p['H']]+list(b),k,p) for a in itertools.permutations(p['left']) for b in itertools.permutations(right))

def main():
    bindings=read(OUT/'bindings.json');index=read(OUT/'index.json');pre=read(OUT/'preflight.json')
    assert sha(OUT/'bindings.json')==index['bindings_sha256'] and sha(OUT/'preflight.json')==bindings['preflight_sha256']
    for f,h in bindings['code'].items():assert sha(HERE/f)==h
    assert sha(ROOT/'experiments/bank_completion/inputs.py')==bindings['input_binder_sha256']
    assert sha(ROOT/'experiments/bank_tokens/tokens.py')==bindings['token_kernel_sha256']
    assert sha(ROOT/'data/corpus.json')==bindings['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    assert sum(map(len,read(ROOT/'data/corpus.json')['full'].values()))==1036
    for f,h in pre['hashes'].items():assert sha(HERE/f)==h
    assert len(pre['tiny_cases'])==64
    for case in pre['tiny_cases']:
        p=case['input'];expected=oracle(p);r=case['result']
        assert expected==case['expected'] and r['status']==('SAT' if expected else 'UNSAT') and r['tests']<=100000
        if expected:validate(r['key'],p)
    assert [(c['budget'],c['result']['status'],c['result']['tests']) for c in pre['boundaries']]==[(0,'UNKNOWN',0),(1,'UNKNOWN',1),(2,'UNKNOWN',2),(3,'SAT',3),(7,'SAT',3)]
    assert pre['forced_center']['status']=='UNSAT'
    records=[];witnesses=[]
    for name,h in index['result_hashes'].items():
        folder=OUT/name;assert sha(folder/'result.json')==h
        r=read(folder/'result.json');p=read(folder/'input.json');fit=r['fit']
        assert set(p)=={'rows','n','H','left','cap','alignments','allow_center','budget','wall'}
        assert p['budget']==2000000 and p['wall']==120 and p['n']==83 and p['cap']==26 and not p['allow_center']
        assert fit==json.loads((folder/'stdout.txt').read_text()) and fit['input_sha256']==sha(folder/'input.json')
        assert all(sha(folder/f)==v for f,v in r['hashes'].items())
        assert all(sha(HERE/f)==v for f,v in fit['code_sha256'].items())
        assert r['exitcode']==0 and r['reaped'] and not r['kill_requested'] and r['parent_deadline']==180
        assert fit['tests']<=2000000 and fit['failed_cache_entries']<=50000 and fit['native_calls']==0
        sources=bindings['case_sources'][name]
        for f,v in sources.items():assert sha(ROOT/f)==v
        paths=list(sources);truth=read(ROOT/paths[0]);old=read(ROOT/paths[1]);key=truth['key']
        d=key['deck'][::-1] if key['depth']>41 else key['deck'];k=82-key['depth'] if key['depth']>41 else key['depth']
        assert p['rows']==old['rows'] and p['alignments']==old.get('alignments',[]) and p['H']==d[k] and p['left']==sorted(d[:k])
        assert [row[:len(part)] for row,part in zip(truth['rows'],p['rows'])]==p['rows']
        if fit['status']=='SAT':
            validate(fit['key'],p);witnesses.append((fit['key'],p))
            q=decode(fit['key']['deck'],fit['key']['depth'],truth['rows']);correct=[0,0];suffixcorrect=[0,0];membership=0;count=0
            for row,want,part in zip(q,truth['slots'],p['rows']):
                cut=len(part);membership+=sum(x in fit['key']['active'] for x in row[cut:]);count+=len(row)-cut
                for gauge in [0,1]:
                    target=[82-x if gauge else x for x in want]
                    correct[gauge]+=sum(x==y for x,y in zip(row[:cut],target[:cut]))
                    suffixcorrect[gauge]+=sum(x==y for x,y in zip(row[cut:],target[cut:]))
            exact=(fit['key']['deck']==key['deck'] and fit['key']['depth']==key['depth']) or (fit['key']['deck']==key['deck'][::-1] and fit['key']['depth']==82-key['depth'])
            e=r['evaluation'];assert e['primitive_gate'] and e['exact_order_mod_reflection']==exact and e['prefix_correct_by_gauge']==correct and e['suffix_correct_by_gauge']==suffixcorrect and e['suffix_membership']==membership and e['suffix_total']==count
        else:
            assert fit['status']=='UNKNOWN' and fit['key'] is None and not r['evaluation']['primitive_gate']
            assert fit['reason']=='CANDIDATE_BUDGET' and fit['tests']==2000000
        records.append(dict(case=name,status=fit['status'],tests=fit['tests'],process_seconds=r['elapsed']))
    assert len(records)==4 and len(witnesses)==3 and not index['all4_primitive_gate'] and index['actual_fits']==0 and not index['solution_claim']
    # Real returned payloads are actually damaged and rejected by this validator.
    key,p=witnesses[0]
    for damage in ['deck','active','prefix']:
        bad=copy.deepcopy(key)
        if damage=='deck':bad['deck'][0]=bad['deck'][1]
        elif damage=='active':bad['active']=[]
        else:bad['prefix_slots'][0][0]=-1
        try:validate(bad,p)
        except AssertionError:pass
        else:raise AssertionError('damaged witness accepted')
    report=dict(status='PASS',checker_sha256=sha(__file__),index_sha256=sha(OUT/'index.json'),tiny_oracles=64,
                budget_boundaries=5,damaged_witnesses_rejected=3,records=records,all4_gate=False,
                limitations='Same-agent separately implemented inverse-position and exhaustive tiny audit; not full search-tree proof, blind recovery, or actual Noita inference.')
    target=OUT/'audit.json'
    if target.exists():assert read(target)==report
    else:
        with target.open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
    print(json.dumps(report))

if __name__=='__main__':main()
