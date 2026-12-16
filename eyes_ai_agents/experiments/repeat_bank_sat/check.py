"""Independent physical, inverse-ownership, tiny-oracle and frozen-artifact audit."""
import copy
import hashlib
import itertools
import json
from pathlib import Path
import random
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results';NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def seed(s):return int.from_bytes(hashlib.sha256(('N104|20261103|'+s).encode()).digest()[:8],'big')
def trace(rows,n,H,order,bits):
    assert len(bits)==n-1 and set(bits)<={0,1} and bits[0]==0
    left=[v for v,b in zip(order,bits) if b];right=[v for v,b in zip(order,bits) if not b];initial=left[::-1]+[H]+right;k=len(left);records=[]
    for i,row in enumerate(rows):
        d=list(initial);owners={t:t for t in order};top=H;last={}
        for j,c in enumerate(row):
            assert c!=top;token=next(t for t,v in owners.items() if v==c);p=d.index(c);z=p-k;d.pop(p);d.insert(k,c)
            if token in last:
                between={t for t,when in last.items() if when>last[token]};side=bits[order.index(token)];same=sum(bits[order.index(v)]==side for v in between);assert z==(-1 if side else 1)*(1+same)
                records.append(dict(row=i,pos=j,token=order.index(token),between=sorted(order.index(v) for v in between),rank=z))
            owners[token]=top;top=c;last[token]=j
    return records
def oracle(data):
    best=data['n'];solutions=[]
    for tail in itertools.product([0,1],repeat=data['n']-2):
        bits=[0]+list(tail);support={e['rank'] for e in trace(data['rows'],data['n'],data['H'],data['label_order'],bits)};best=min(best,len(support))
        if len(support)<=data['cap']:solutions.append(bits)
    return best,solutions
def witness(data,w):
    records=trace(data['rows'],data['n'],data['H'],data['label_order'],w['bank']);ranks=[e['rank'] for e in records];support=sorted(set(ranks));assert ranks==w['ranks'] and support==w['prefix_rank_support'] and len(support)<=data['cap']
    enabled=w['enabled_ranks'];assert len(enabled)==len(set(enabled))<=data['cap'] and all(0<abs(v)<data['n'] for v in enabled) and set(support)<=set(enabled)
    return records
def candidate(j,lengths):
    s=seed(f'candidate|{j}');rng=random.Random(s);deck=list(range(83));rng.shuffle(deck);k=rng.randrange(20,42);S=sorted([0,82]+rng.sample([v for v in range(1,82) if v!=k],24));rows=[];words=[]
    for length in lengths:
        d=list(deck);row=[];word=[]
        for _ in range(length):p=rng.choice(S);c=d.pop(p);d.insert(k,c);row.append(c);word.append(p)
        rows.append(row);words.append(word)
    return dict(candidate=j,generation_seed=s,deck=deck,k=k,S=S,H=deck[k],rows=rows,selectors=words,key_sha256=digest(dict(deck=deck,k=k,S=S)))
def payload(data,source,i,kind,base):
    assert set(data)=={'n','cap','H','label_order','rows','seed','wall'} and data['n']==83 and data['cap']==26 and data['H']==source['H'] and data['wall']==180
    assert sum(map(len,data['rows']))==946 and data['rows']==[r[:-10] for r in source['rows']] and data['seed']==seed(f'search|{i}')&0x7fffffff
    order=[v for v in range(83) if v!=base['H']]
    if kind=='conjugate':order=[source['renaming'][v] for v in order]
    assert data['label_order']==order
def evaluation(result,source,data):
    if not result or not result['witness']:return dict(gate=False,reason='NO_BANK_WITNESS',first_events_forecast=False)
    w=result['witness'];witness(data,w);bits=w['bank'];records=trace(source['rows'],83,data['H'],data['label_order'],bits);prefix=[e for e in records if e['pos']<len(source['rows'][e['row']])-10];suffix=[e for e in records if e['pos']>=len(source['rows'][e['row']])-10]
    def correct(part,sign):return sum(sign*e['rank']==source['selectors'][e['row']][e['pos']]-source['k'] for e in part)
    sign=max([1,-1],key=lambda v:correct(prefix,v));a=correct(prefix,sign);b=correct(suffix,sign);support={e['rank'] for e in prefix};inside=sum(e['rank'] in support for e in suffix);left=set(source['deck'][:source['k']]);bankagreement=sum((bit if sign==1 else 1-bit)==int(v in left) for v,bit in zip(data['label_order'],bits))
    return dict(gate=a>=.95*len(prefix) and b>=.9*len(suffix) and inside>=.9*len(suffix),prefix_correct=a,prefix_total=len(prefix),suffix_correct=b,suffix_total=len(suffix),suffix_support=inside,reflection=sign,bank_agreement=bankagreement,bank_total=82,first_events_forecast=False,scope='Given-H repeated signed-distance channel only; suffix raw already supplied to evaluator after bank frozen, no raw ciphertext/first-slot/plaintext forecast.')
def reject(fn):
    try:fn()
    except (AssertionError,KeyError,IndexError,ValueError,StopIteration):return
    raise AssertionError('Actual corrupted artifact was accepted')
def main():
    prep=read(OUT/'preparation.json');pre=read(OUT/'preflight.json');index=read(OUT/'index.json');binding=read(OUT/'bindings.json')
    assert sha(OUT/'bindings.json')==index['bindings_sha256'] and sha(OUT/'preparation.json')==pre['preparation_sha256']==binding['preparation_sha256'] and sha(OUT/'preflight.json')==binding['preflight_sha256']
    for source,key in [(prep,'hashes'),(pre,'hashes'),(binding,'code')]:
        for f,h in source[key].items():assert sha(HERE/f)==h
    assert sha(ROOT/'experiments/bank_tokens/tokens.py')==prep['tokens_sha256']
    corpus=ROOT/'data/corpus.json';assert sha(corpus)==prep['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';lengths=[len(read(corpus)['full'][n]) for n in NAMES];assert sum(lengths)==1036 and lengths==prep['lengths']
    regenerated=[candidate(i,lengths) for i in range(64)];eligibility=[]
    for s in regenerated:
        coverage=len({v for row in s['rows'] for v in row[:-10]});eligibility.append(dict(candidate=s['candidate'],generation_seed=s['generation_seed'],coverage=coverage,eligible=coverage==83,key_sha256=s['key_sha256'],rows_sha256=digest(s['rows'])))
    assert eligibility==prep['eligibility'];selected=[s for s,e in zip(regenerated,eligibility) if e['eligible']][:4];assert [s['candidate'] for s in selected]==prep['selected']==[0,2,3,4]
    sources={};inputs={};physical_cells=0
    for i,s in enumerate(selected):
        permutation=list(range(83));random.Random(seed(f'rename|{i}')).shuffle(permutation)
        for kind in ['original','conjugate']:
            name=f'plant{i}_{kind}';folder=OUT/name;source=read(folder/'source.json');data=read(folder/'input.json');expected=dict(s)
            if kind=='conjugate':expected.update(deck=[permutation[v] for v in s['deck']],H=permutation[s['H']],rows=[[permutation[v] for v in row] for row in s['rows']]);expected['key_sha256']=digest(dict(deck=expected['deck'],k=expected['k'],S=expected['S']))
            expected.update(kind=kind,selected_index=i,renaming=permutation if kind=='conjugate' else list(range(83)));assert source==expected and sha(folder/'input.json')==binding['inputs'][name] and sha(folder/'source.json')==binding['sources'][name];payload(data,source,i,kind,s)
            left=set(source['deck'][:source['k']]);truthbits=[int(v in left) for v in data['label_order']];flip=-1 if truthbits[0] else 1
            if flip==-1:truthbits=[1-v for v in truthbits]
            records=trace(source['rows'],83,source['H'],data['label_order'],truthbits)
            for e in records:assert flip*e['rank']==source['selectors'][e['row']][e['pos']]-source['k']
            for row,word in zip(source['rows'],source['selectors']):
                d=list(source['deck'])
                for c,p in zip(row,word):assert d[p]==c and p in source['S'] and p!=source['k'];d.pop(p);d.insert(source['k'],c);physical_cells+=1
            sources[name]=source;inputs[name]=data
    assert len(pre['cases'])==64
    for case in pre['cases']:
        best,solutions=oracle(case['input']);assert best==case['oracle_best'] and solutions==case['oracle_solutions'];r=case['result'];assert (r['witness'] is not None)==bool(solutions)
        if r['witness']:witness(case['input'],r['witness']);assert r['witness']['bank'] in solutions
        else:assert r['status']=='INFEASIBLE'
    assert len(pre['fixed'])==4
    for f in pre['fixed']:
        name=f['case'];assert sha(OUT/name/'input.json')==f['input_sha256'] and sha(OUT/name/'source.json')==f['source_sha256'];r=f['result'];assert r['fixed_bank'] and r['witness']['bank']==f['fixed_bank'];witness(inputs[name],r['witness'])
    summaries=[]
    for name,h in index['result_hashes'].items():
        folder=OUT/name;assert sha(folder/'result.json')==h;r=read(folder/'result.json');assert all(sha(folder/f)==v for f,v in r['hashes'].items());result=r['result'];assert result==json.loads((folder/'stdout.txt').read_text(encoding='utf-8')) and result['input_sha256']==sha(folder/'input.json')
        assert r['exitcode']==0 and r['reaped'] and not r['kill_requested'] and r['parent_deadline']==240 and result['runtime']['ortools']=='9.15.6755'
        assert all(sha(HERE/f)==v for f,v in result['code_sha256'].items()) and result['tokens_sha256']==prep['tokens_sha256']
        assert result['status'] in ['OPTIMAL','FEASIBLE','UNKNOWN','INFEASIBLE'] and not result['fixed_bank']
        assert 'max_time_in_seconds: 180' in result['native_parameters'] and 'num_search_workers: 1' in result['native_parameters'] and 'max_deterministic_time: inf' in result['native_parameters']
        assert [json.loads(line)['stage'] for line in (folder/'events.jsonl').read_text().splitlines()]==['SOLVE_ENTER','SOLVE_EXIT']
        if result['witness']:assert result['bank_key_sha256']==digest(result['witness']['bank']);witness(inputs[name],result['witness'])
        assert evaluation(result,sources[name],inputs[name])==r['evaluation'];summaries.append(dict(case=name,status=result['status'],gate=r['evaluation']['gate'],evaluation=r['evaluation'],wall=result['wall_time'],deterministic=result['deterministic_time'],variables=result['variables'],constraints=result['constraints'],branches=result['branches'],conflicts=result['conflicts'],elapsed=r['elapsed_seconds'],proto_sha256=result['proto_sha256']))
    performed=index['performed'];assert set(performed)==set(index['result_hashes']) and performed[:2]==['plant0_original','plant0_conjugate'];first=all(r['gate'] for r in summaries[:2]);assert first==index['first_stage_passed']
    assert set(index['unrun'])==set(prep['jobs'])-set(performed) and len(performed)==(8 if first else 2);assert index['all_sources_repeat_gate']==(len(performed)==8 and all(r['gate'] for r in summaries)) and index['actual_fits']==0 and not index['solution_claim']
    for i in range(4):
        names=[f'plant{i}_{k}' for k in ['original','conjugate']]
        if all(n in performed for n in names):assert next(r['proto_sha256'] for r in summaries if r['case']==names[0])==next(r['proto_sha256'] for r in summaries if r['case']==names[1])
    for n in binding['negatives']:
        folder=OUT/'negatives'/n['kind'];assert n['exitcode']!=0 and not (folder/'events.jsonl').exists() and sha(folder/'input.json')==n['input_sha256'] and sha(folder/'stderr.txt')==n['stderr_sha256']
    tiny=next(c for c in pre['cases'] if c['result']['witness']);bad=copy.deepcopy(tiny['result']['witness']);bad['bank'][0]=1;reject(lambda:witness(tiny['input'],bad))
    bad=copy.deepcopy(tiny['result']['witness']);bad['prefix_rank_support'].append(0);reject(lambda:witness(tiny['input'],bad))
    data=copy.deepcopy(inputs['plant0_original']);data['known_bank']=[0]*82;reject(lambda:payload(data,sources['plant0_original'],0,'original',selected[0]))
    audit=dict(status='PASS',checker_sha256=sha(__file__),index_sha256=sha(OUT/'index.json'),candidate_regenerations=64,tiny_complete_oracles=64,known_key_physical_cells=physical_cells,fixed_true_bank_checks=4,damaged_artifacts_rejected=3,summaries=summaries,
        limitation='Given-H repeat-only relaxation/capability audit, not full key or plaintext. Tiny UNSAT grounded exhaustively; no independent proof of full-size native search history/UNSAT. Same-agent separate implementation; no cipher exclusion.')
    with (OUT/'audit.json').open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2)
    print(json.dumps(audit))
if __name__=='__main__':main()
