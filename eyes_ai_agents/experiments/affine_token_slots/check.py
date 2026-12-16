"""Exact derivative, independent scalar/physical and preserved-input audit."""
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results';PRIOR=ROOT/'experiments/joint_token_order/results'
spec=importlib.util.spec_from_file_location('n94_separate_physical_audit',ROOT/'experiments/joint_token_order/check.py');B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))

def affine(deck,k,row):
    n=len(deck);H=deck[k];pos={b:i for i,b in enumerate(deck)};owners={b:b for b in deck if b!=H};top=H;history=[];answer=[]
    for raw in row:
        assert raw!=top
        token=next(b for b,v in owners.items() if v==raw);owners[token]=top;top=raw;side=int(pos[token]<k)
        if token in history:
            prev=max(i for i,b in enumerate(history) if b==token);D=set(history[prev+1:]);count=sum(pos[b]<k for b in D);d=len(D)
            new=k+1+d-count-(d+2)*side;old=k-1-count if side else k+1+d-count
        else:
            P=set(history);h=len(P);less=sum(pos[b]<pos[token] for b in P)
            new=pos[token]+h*(1-side)-less;old=pos[token]-less if side else pos[token]+sum(pos[b]>pos[token] for b in P)
        assert new==old;answer.append(new);history.append(token)
    assert answer==B.physical(deck,k,[row])[0]

def main():
    index=read(OUT/'index.json');binding=read(OUT/'bindings.json');pre=read(OUT/'preflight.json');oldpre=read(PRIOR/'preflight.json')
    assert sha(OUT/'bindings.json')==index['bindings_sha256'] and sha(OUT/'preflight.json')==binding['preflight_sha256']
    assert sha(PRIOR/'index.json')==binding['prior_index_sha256'] and sha(PRIOR/'preflight.json')==pre['prior_preflight_sha256']
    for f,h in binding['code'].items():assert sha(HERE/f)==h
    for f,h in pre['hashes'].items():assert sha(HERE/f)==h
    oldmodel=ROOT/'experiments/joint_token_order/model.py';assert sha(oldmodel)==binding['prior_model_sha256']=='e86ae142ebbe348112d2148b820bc566f4f1b4a445ea7d3a7438d8ef54e2bfa2'
    old=oldmodel.read_text();changes=[('                    m.Add(slot==p[b]-sum(before(u,b) for u in members)).OnlyEnforceIf(left[b])\n                    m.Add(slot==p[b]+sum(before(b,u) for u in members)).OnlyEnforceIf(left[b].Not())','                    m.Add(slot==p[b]+len(members)*(1-left[b])-sum(before(u,b) for u in members))'),
        ('                    m.Add(slot==k-1-count).OnlyEnforceIf(left[b]);m.Add(slot==k+1+len(members)-count).OnlyEnforceIf(left[b].Not())','                    m.Add(slot==k+1+len(members)-count-(len(members)+2)*left[b])')]
    for a,b in changes:assert old.count(a)==1;old=old.replace(a,b)
    assert old==(HERE/'model.py').read_text() and sha(HERE/'worker.py')==sha(ROOT/'experiments/joint_token_order/worker.py')
    assert sha(ROOT/'experiments/bank_tokens/tokens.py')==binding['token_kernel_sha256']
    traces=0
    for deck in itertools.permutations(range(4)):
        for k in range(4):
            for row in itertools.product(range(4),repeat=4):
                if row[0]==deck[k] or any(a==b for a,b in zip(row,row[1:])):continue
                affine(deck,k,row);traces+=1
    assert traces==pre['identity_traces']==7776 and pre['identity_cells']==31104
    for case,current in zip(oldpre['tiny'],pre['tiny']):
        expected=False
        for deck in itertools.permutations(range(4)):
            k=deck.index(case['H']);q=B.physical(deck,k,case['rows']);S={p for row in q for p in row}
            if k not in S and len(S)<=case['cap'] and min(S|{k})==0 and max(S|{k})==3:expected=True
        assert current['status']==case['status']==('OPTIMAL' if expected else 'INFEASIBLE')
    truthcells=0
    for i,record in enumerate(pre['fixed_truth']):
        p=PRIOR/f'plant{i}_original/source.json';source=read(p);key=source['key'];assert record['source_sha256']==sha(p) and record['status']=='OPTIMAL'
        for row in source['rows']:affine(key['deck'],key['depth'],row);truthcells+=len(row)
    records=[];keys={}
    for name,h in index['result_hashes'].items():
        folder=OUT/name;assert sha(folder/'result.json')==h;result=read(folder/'result.json');data=read(folder/'input.json');source=read(folder/'source.json');fit=result['fit']
        assert (folder/'input.json').read_bytes()==(PRIOR/name/'input.json').read_bytes() and sha(folder/'input.json')==binding['inputs'][name]
        assert (folder/'source.json').read_bytes()==(PRIOR/name/'source.json').read_bytes() and sha(folder/'source.json')==binding['sources'][name]
        B.validate_input(data,source,0);assert all(sha(folder/f)==v for f,v in result['hashes'].items())
        assert fit==json.loads((folder/'stdout.txt').read_text()) and fit['input_sha256']==sha(folder/'input.json')
        assert result['exitcode']==0 and result['reaped'] and not result['kill_requested'] and result['parent_deadline']==240
        assert (fit['workers'],fit['wall_limit'],fit['deterministic_limit'],fit['ortools_version'])==(1,180,None,'9.15.6755') and fit['seed']==data['seed']
        assert all(sha(HERE/f)==v for f,v in fit['code_sha256'].items()) and all(sha(p)==v for p,v in fit['runtime_files'].items())
        prior=read(PRIOR/name/'result.json');assert fit['model_counts']==prior['fit']['model_counts'] and fit['model_proto_text_sha256']!=prior['fit']['model_proto_text_sha256']
        assert [json.loads(s)['stage'] for s in (folder/'events.jsonl').read_text().splitlines()]==['WORKER_ENTER','BUILD_ENTER','BUILD_EXIT','SOLVE_ENTER','SOLVE_EXIT']
        keys[name]=dict(truth=source['key_sha256'],candidate=None)
        if fit['key']:
            cand=fit['key'];B.validate_key(cand,data);q=B.physical(cand['deck'],cand['depth'],source['rows']);correct=[[0,0],[0,0]];member=0
            for row,want,part in zip(q,source['slots'],data['rows']):
                cut=len(part);member+=sum(v in cand['active'] for v in row[cut:])
                for g in [0,1]:
                    target=[82-v if g else v for v in want];correct[g][0]+=sum(a==b for a,b in zip(row[:cut],target[:cut]));correct[g][1]+=sum(a==b for a,b in zip(row[cut:],target[cut:]))
            key=source['key'];left=set(cand['deck'][:cand['depth']]);want=set(key['deck'][:key['depth']]);banks=[left==want,left==set(range(83))-{data['H']}-want]
            gate=any(banks[g] and correct[g][0]>=.95*946 and correct[g][1]>=81 for g in [0,1]) and member>=81
            assert result['evaluation']['correct_slots_by_gauge']==correct and result['evaluation']['banks_match_by_gauge']==banks and result['evaluation']['comparability_gate']==gate
            keys[name]['candidate']=hashlib.sha256(json.dumps(cand,sort_keys=True,separators=(',',':')).encode()).hexdigest()
        else:assert fit['status']=='UNKNOWN' and not result['evaluation']['comparability_gate']
        records.append(dict(case=name,status=fit['status'],wall_seconds=fit['wall_seconds'],deterministic_time=fit['deterministic_time'],branches=fit['branches'],conflicts=fit['conflicts'],process_seconds=result['elapsed'],comparability_gate=result['evaluation']['comparability_gate']))
    assert set(index['result_hashes'])=={'plant0_original','plant0_renamed'} and index['conjugate_models_identical'] and index['actual_fits']==0 and not index['actual_admission'] and not index['solution_claim']
    assert read(OUT/'plant0_original/result.json')['fit']['model_proto_text_sha256']==read(OUT/'plant0_renamed/result.json')['fit']['model_proto_text_sha256']
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sum(map(len,read(corpus)['full'].values()))==1036
    audit=dict(status='PASS',checker_sha256=sha(__file__),independent_physical_checker_sha256=sha(ROOT/'experiments/joint_token_order/check.py'),index_sha256=sha(OUT/'index.json'),
        identity_traces=7776,identity_cells=31104,tiny_oracles=64,fixed_truth_cells=truthcells,records=records,key_hashes=keys,
        limitation='Exposed first-pair encoding probe only, not fresh/all4/unknown-H/actual admission; same-agent independent exact algebra/source/physical audit, not native encoding/search proof or causal speed measurement.')
    with (OUT/'audit.json').open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2)
    print(json.dumps(audit))
if __name__=='__main__':main()
