"""Independent inverse-ownership/position/formula/source and result audit."""
import copy
import hashlib
import itertools
import json
from pathlib import Path
import random

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def seed(kind,i,short=False):return int.from_bytes(hashlib.sha256(f'N93|20261103|{kind}|{i}'.encode()).digest()[:4 if short else 8],'big') & (0x7fffffff if short else (1<<64)-1)

def physical(deck,k,rows):
    allslots=[]
    for row in rows:
        pos={b:i for i,b in enumerate(deck)};slots=[]
        for c in row:
            p=pos[c];slots.append(p)
            pos={b:(k if b==c else q-1 if p<q<=k else q+1 if k<=q<p else q) for b,q in pos.items()}
        allslots.append(slots)
    return allslots

def formula(deck,k,rows):
    initial={b:i for i,b in enumerate(deck)};H=deck[k];left=set(deck[:k]);answer=[]
    for row in rows:
        owners={b:b for b in deck if b!=H};center=H;history=[];out=[]
        for raw in row:
            assert raw!=center
            token=next(b for b,v in owners.items() if v==raw);owners[token]=center;center=raw
            isleft=token in left
            if token in history:
                prev=max(i for i,b in enumerate(history) if b==token);D=set(history[prev+1:]);count=len(D&left)
                slot=k-1-count if isleft else k+1+len(D)-count
            else:
                P=set(history);p=initial[token]
                slot=p-sum(initial[b]<p for b in P) if isleft else p+sum(initial[b]>p for b in P)
            out.append(slot);history.append(token)
        answer.append(out)
    return answer

def validate_input(data,source,i):
    assert set(data)=={'rows','n','cap','H','label_order','seed','wall'}
    assert (data['n'],data['cap'],data['wall'])==(83,26,180) and data['seed']==seed('search',i,True)
    assert data['seed']!=source['plant_seed'] and sorted(data['label_order'])==list(range(83))
    assert data['H']==source['key']['deck'][source['key']['depth']] and data['rows']==[r[:-10] for r in source['rows']]
    assert sum(map(len,data['rows']))==946

def validate_key(key,data):
    d=key['deck'];k=key['depth'];S=key['active']
    assert sorted(d)==list(range(83)) and d[k]==data['H'] and len(S)==len(set(S))<=26 and k not in S
    assert min(S+[k])==0 and max(S+[k])==82
    q=physical(d,k,data['rows']);assert q==key['prefix_slots'] and all(p in S for row in q for p in row)
    assert formula(d,k,data['rows'])==q

def main():
    index=read(OUT/'index.json');binding=read(OUT/'bindings.json');pre=read(OUT/'preflight.json')
    assert sha(OUT/'bindings.json')==index['bindings_sha256'] and sha(OUT/'preflight.json')==binding['preflight_sha256']
    for f,h in binding['code'].items():assert sha(HERE/f)==h
    for f,h in pre['hashes'].items():assert sha(HERE/f)==h
    assert sha(ROOT/'experiments/bank_tokens/tokens.py')==binding['token_kernel_sha256']
    assert sha(ROOT/'experiments/bank_completion/results/budget.json')==binding['watchdog_sha256']
    corpus=ROOT/'data/corpus.json';assert sha(corpus)==binding['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    full=read(corpus)['full'];lengths=[len(full[n]) for n in ['E1','W1','E2','W2','E3','W3','E4','W4','E5']];assert sum(lengths)==1036
    assert len(pre['tiny'])==64 and len(pre['fixed_truth'])==4
    for case in pre['tiny']:
        expected=False
        for d in itertools.permutations(range(4)):
            k=d.index(case['H']);q=physical(d,k,case['rows']);S={p for row in q for p in row}
            if k in S or len(S)>case['cap'] or min(S|{k})!=0 or max(S|{k})!=3:continue
            assert formula(d,k,case['rows'])==q;expected=True
        assert expected==case['expected'] and case['status']==('OPTIMAL' if expected else 'INFEASIBLE')
    originals={};records=[];truth_cells=0;native_candidate_cells=0;keyhashes={};timings=[];models={}
    for name,h in index['result_hashes'].items():
        i=int(name[5]);folder=OUT/name;assert sha(folder/'result.json')==h
        result=read(folder/'result.json');data=read(folder/'input.json');source=read(folder/'source.json');fit=result['fit'];validate_input(data,source,i)
        for f,v in result['hashes'].items():assert sha(folder/f)==v
        assert sha(folder/'input.json')==binding['inputs'][name] and sha(folder/'source.json')==binding['sources'][name]
        key=source['key'];deck=key['deck'];k=key['depth'];S=key['active']
        assert sorted(deck)==list(range(83)) and len(S)==len(set(S))==26 and k not in S and min(S+[k])==0 and max(S+[k])==82
        assert list(map(len,source['rows']))==lengths and physical(deck,k,source['rows'])==source['slots']==formula(deck,k,source['rows'])
        assert all(p in S for row in source['slots'] for p in row);truth_cells+=1036
        keyhash=hashlib.sha256(json.dumps(key,sort_keys=True,separators=(',',':')).encode()).hexdigest();assert keyhash==source['key_sha256'];keyhashes[name]=dict(truth=keyhash,candidate=None)
        coverage=len({c for row in data['rows'] for c in row});assert fit==json.loads((folder/'stdout.txt').read_text())
        assert result['exitcode']==0 and result['reaped'] and not result['kill_requested'] and result['parent_deadline']==240
        assert fit['input_sha256']==sha(folder/'input.json') and fit['ortools_version']=='9.15.6755' and (fit['workers'],fit['wall_limit'],fit['deterministic_limit'])==(1,180,None)
        assert fit['seed']==data['seed'] and all(sha(HERE/f)==v for f,v in fit['code_sha256'].items())
        assert all(sha(p)==v for p,v in fit['runtime_files'].items())
        stages=[json.loads(line)['stage'] for line in (folder/'events.jsonl').read_text().splitlines()]
        assert stages==['WORKER_ENTER','BUILD_ENTER','BUILD_EXIT','SOLVE_ENTER','SOLVE_EXIT']
        if fit['key']:
            cand=fit['key'];validate_key(cand,data);native_candidate_cells+=946;keyhashes[name]['candidate']=hashlib.sha256(json.dumps(cand,sort_keys=True,separators=(',',':')).encode()).hexdigest()
            q=physical(cand['deck'],cand['depth'],source['rows']);correct=[[0,0],[0,0]];membership=0
            for row,want,part in zip(q,source['slots'],data['rows']):
                cut=len(part);membership+=sum(p in cand['active'] for p in row[cut:])
                for gauge in [0,1]:
                    target=[82-p if gauge else p for p in want];correct[gauge][0]+=sum(a==b for a,b in zip(row[:cut],target[:cut]));correct[gauge][1]+=sum(a==b for a,b in zip(row[cut:],target[cut:]))
            trueleft=set(deck[:k]);left=set(cand['deck'][:cand['depth']]);banks=[left==trueleft,left==set(range(83))-{data['H']}-trueleft]
            e=result['evaluation'];assert e['correct_slots_by_gauge']==correct and e['banks_match_by_gauge']==banks and e['frozen_suffix_membership']==membership
            gate=coverage==83 and any(banks[g] and correct[g][0]>=.95*946 and correct[g][1]>=.9*90 for g in [0,1]) and membership>=81
            assert e['gate']==gate
        else:assert fit['status']=='UNKNOWN' and not result['evaluation']['gate']
        models[name]=fit['model_proto_text_sha256'];timings.append(fit['wall_seconds'])
        records.append(dict(case=name,status=fit['status'],gate=result['evaluation']['gate'],coverage=coverage,model_counts=fit['model_counts'],wall_seconds=fit['wall_seconds'],
                            process_seconds=result['elapsed'],branches=fit['branches'],conflicts=fit['conflicts']))
        if name.endswith('_original'):originals[i]=(source,data)
    for i in range(4):
        source,data=originals[i];other=read(OUT/f'plant{i}_renamed/source.json');control=read(OUT/f'plant{i}_renamed/input.json');trans=other['renaming']
        assert control['rows']==[[trans[c] for c in row] for row in data['rows']] and control['H']==trans[data['H']] and control['label_order']==trans
        assert models[f'plant{i}_original']==models[f'plant{i}_renamed']
        rng=random.Random(seed('plant',i));d=list(range(83));rng.shuffle(d);k=rng.randrange(83);forced={0,82}-{k};pool=sorted(set(range(83))-{k}-forced);S=sorted(forced|set(rng.sample(pool,26-len(forced))))
        assert source['key']==dict(deck=d,depth=k,active=S) and source['plant_seed']==seed('plant',i)
        for row in source['slots']:assert row==[rng.choice(S) for _ in row]
        fixed=pre['fixed_truth'][i];assert fixed['case']==f'plant{i}_original' and fixed['status']=='OPTIMAL' and fixed['source_sha256']==sha(OUT/f'plant{i}_original/source.json')
    assert len(records)==8 and index['conjugate_models_identical'] and index['actual_fits']==0 and not index['solution_claim']
    assert index['admission_gate']==all(r['gate'] for r in records) and index['all4_original_gate']==all(r['gate'] for r in records if r['case'].endswith('_original'))
    source,data=originals[0]
    for kind in ['suffix','key']:
        bad=copy.deepcopy(data)
        if kind=='suffix':bad['rows'][0].append(source['rows'][0][len(bad['rows'][0])])
        else:bad['initial_deck']=source['key']['deck']
        try:validate_input(bad,source,0)
        except AssertionError:pass
        else:raise AssertionError('damaged input accepted')
    # Validate one actual supplied full key as a witness, then corrupt it.
    key=copy.deepcopy(source['key']);key['prefix_slots']=physical(key['deck'],key['depth'],data['rows']);validate_key(key,data)
    key['prefix_slots'][0][0]=-1
    try:validate_key(key,data)
    except AssertionError:pass
    else:raise AssertionError('damaged witness accepted')
    audit=dict(status='PASS',checker_sha256=sha(__file__),index_sha256=sha(OUT/'index.json'),records=records,key_hashes=keyhashes,tiny_oracles=64,
        supplied_truth_cells=truth_cells,candidate_prefix_cells=native_candidate_cells,damaged_artifacts_rejected=3,gate=index['admission_gate'],
        requested_native_wall=180,observed_native_wall_range=[min(timings),max(timings)],
        limitation='Same-agent independent source/physical/formula/artifact audit; not complete native encoding/branch/UNSAT proof, full historical-key identity, unknown-H ability or Noita plaintext.')
    with (OUT/'audit.json').open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2)
    print(json.dumps({k:v for k,v in audit.items() if k!='key_hashes'}))
if __name__=='__main__':main()
