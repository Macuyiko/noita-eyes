"""Independent literal codec, scalar Counter LM and frozen-selection audit."""
import ast
from collections import Counter
import copy
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import random
import numpy as np

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results';MODES=['en_space','en_letters','fi_space','fi_letters'];NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
spec=importlib.util.spec_from_file_location('n99_independent_scalar',ROOT/'experiments/homophonic_language/check.py');S=importlib.util.module_from_spec(spec);spec.loader.exec_module(S)
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def seed(s):return int.from_bytes(hashlib.sha256(('N102|'+s).encode()).digest()[:8],'big')
PERMS=list(itertools.permutations(range(6)))[:120];RANK={p:i for i,p in enumerate(PERMS)}
def mul(a,b):return tuple(a[v] for v in b)
def inv(p):return tuple(p.index(i) for i in range(6))
COS=sorted({tuple(sorted((i,RANK[mul(PERMS[80],p)]))) for i,p in enumerate(PERMS)});CLASS={v:i for i,c in enumerate(COS) for v in c}
def codec(rows):return [[CLASS[RANK[mul(inv(PERMS[a]),PERMS[b])]] for a,b in zip(row,row[1:])] for row in rows]
def chunks(values,lengths):
    result=[];at=0
    for n in lengths:result.append(list(values[at:at+n]));at+=n
    assert at==len(values);return result
def render(values,alphabet):return [''.join(alphabet[v] for v in row) for row in values]
def matches(a,b):
    for key in ['total','markov','monogram_prior','per_character']:assert math.isclose(a[key],b[key],abs_tol=1e-7),(key,a[key],b[key])
    assert a['chars']==b['chars'] and a['windows']==b['windows']

AVAILABLE=[{g for g in range(83) if any(x and RANK[mul(PERMS[g],PERMS[x])]<83 for x in pair)} for pair in COS]
def total_literal(key):
    assert len(key)==60
    for char in set(key):assert set().union(*(AVAILABLE[c] for c,v in enumerate(key) if v==char))==set(range(83))

def reproduce_plant(model,lengths,headers,mode,i):
    source=read(OUT/mode/f'plant{i}'/'source.json');key=source['mapping'];total_literal(key)
    assert set(key)==set(range(len(model.alphabet))) and digest(key)==source['key_sha256']
    assert source['key_seed']==seed(f'{mode}|key|plant{i}') and source['carrier_seed']==seed(f'{mode}|carrier|plant{i}')
    offset=[6000,9000][i];text=model.text[8*len(model.text)//10+offset:8*len(model.text)//10+offset+sum(lengths)];lookup={c:j for j,c in enumerate(model.alphabet)};plain=chunks([lookup[c] for c in text],lengths)
    assert source['plain']==plain and len(text)==1027 and source['prose_offset']==offset
    rng=random.Random(source['carrier_seed']);rows=[];operators=[];classes=[]
    for h,word in zip(headers,plain):
        row=[h];ops=[];cs=[]
        for char in word:
            choices=[x for c,pair in enumerate(COS) if key[c]==char for x in pair if x and RANK[mul(PERMS[row[-1]],PERMS[x])]<83];assert choices
            x=rng.choice(choices);row.append(RANK[mul(PERMS[row[-1]],PERMS[x])]);ops.append(x);cs.append(CLASS[x])
        rows.append(row);operators.append(ops);classes.append(cs)
    assert source['raw_rows']==rows and source['operators']==operators and source['classes']==classes==codec(rows)
    assert source['observed_states']==len({v for r in rows for v in r}) and source['observed_classes']==len({v for r in classes for v in r})
    assert source['potential_state_count']==83 and not source['coverage_conditioning'] and all(a!=b and 0<=b<83 for row in rows for a,b in zip(row,row[1:]))
    # The known source key was frozen before fitting; verify its complete law
    # and carrier from that given key, not reproduce the key-initializer search.
    previous=read(ROOT/'experiments/factoradic_language/results'/mode/f'plant{i}'/'source.json');assert source['key_sha256']!=previous['key_sha256']
    return source

def payload(data,source,mode,name,cuts):
    assert set(data)=={'prefixes','model_npz','model_json','seed','mode'} and data['mode']==mode
    assert data['seed']==seed(f'{mode}|fit|{name}')&0x7fffffff
    assert data['prefixes']==[row[:c] for row,c in zip(source['classes'],cuts)] and sum(map(len,data['prefixes']))==679
    assert Path(data['model_npz'])==OUT/'models'/f'{mode}.npz' and Path(data['model_json'])==OUT/'models'/f'{mode}.json'

def main():
    index=read(OUT/'index.json');binding=read(OUT/'bindings.json');prep=read(OUT/'preparation.json');pre=read(OUT/'preflight.json')
    assert sha(OUT/'bindings.json')==index['bindings_sha256'] and sha(OUT/'preparation.json')==binding['preparation_sha256']==pre['preparation_sha256']
    assert sha(OUT/'preflight.json')==binding['preflight_sha256'] and pre['status']=='PASS'
    for f,h in binding['code'].items():assert sha(HERE/f)==h
    for f,h in prep['hashes'].items():assert sha(HERE/f)==h
    for f,h in pre['hashes'].items():assert sha(HERE/f)==h
    for f,h in binding['models'].items():assert sha(OUT/'models'/f)==h
    derivation=read(HERE/'derivation.json');old=ROOT/'experiments/factoradic_language'
    for f,h in derivation['source_hashes'].items():assert sha(old/f)==h
    for f,h in derivation['outputs'].items():assert sha(HERE/f)==h
    assert sha(HERE/'bootstrap.py')==derivation['bootstrap_sha256']
    source=(old/'numerical.py').read_text();tree=ast.parse(source);names=['digest','layout','monogram','score'];nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
    expected='import hashlib\nimport json\nimport numpy as np\n\n'+'\n\n'.join(ast.get_source_segment(source,n) for n in nodes)+'\n';assert expected==(HERE/'common.py').read_text()
    ds=read(HERE/'check_derivation.json');assert sha(HERE/'derive_check.py')==ds['deriver_sha256'] and sha(old/'check.py')==ds['source_sha256'] and sha(HERE/'check.py')==ds['output_sha256']
    # Recreate every preflight input and compare actual saved JIT deltas with
    # literal full rescoring, never importing the numerical fitter.
    rng=np.random.default_rng(20261103102)
    def array_score(rows,key,quad,p):
        a=[[int(key[v]) for v in row] for row in rows];counts=Counter(v for row in a for v in row);size=len(p);N=sum(map(len,a));terms=[]
        for row in a:
            for j in range(len(row)-3):
                code=0
                for v in row[j:j+4]:code=code*size+v
                terms.append(float(quad[code]))
        return math.fsum(terms)-math.fsum(n*math.log(n/(N*p[v])) for v,n in counts.items())
    assert len(pre['cases'])==128
    for i,r in enumerate(pre['cases']):
        size=int(rng.integers(3,8));p=rng.random(size)+.1;p/=sum(p);w=rng.random((size**3,size))+.1;w/=w.sum(axis=1)[:,None];quad=np.log(w).ravel();rows=[rng.integers(0,60,size=n,dtype=np.int64) for n in [12,15,17]];key=rng.integers(0,size,size=60,dtype=np.int64)
        new=key.copy()
        if i%4==0:new[int(rng.integers(60))]=int(rng.integers(size))
        elif i%4==1:
            a,b=rng.integers(60,size=2);new[a]=key[b];new[b]=key[a]
        elif i%4==2:
            a,b=rng.integers(size,size=2);new[key==a]=b;new[key==b]=a
        else:
            a,b=rng.integers(60,size=2);v=int(rng.integers(size));new[a]=v;new[b]=v
        assert r['input_sha256']==digest(dict(segments=[row.tolist() for row in rows],key=key.tolist(),new=new.tolist(),quad=quad.tolist(),p=p.tolist())) and r['kind']==i%4
        before=array_score(rows,key,quad,p);after=array_score(rows,new,quad,p)
        assert math.isclose(r['before'],before,abs_tol=1e-7) and math.isclose(r['after'],after,abs_tol=1e-7) and math.isclose(r['delta'],after-before,abs_tol=1e-7) and math.isclose(r['cached'],after,abs_tol=1e-7)
        valid=all(set().union(*(AVAILABLE[c] for c,v in enumerate(new) if v==char))==set(range(83)) for char in set(new.tolist()));assert r['total']==valid
    corpus=ROOT/'data/corpus.json';assert sha(corpus)==prep['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';raw=[read(corpus)['full'][n] for n in NAMES];lengths=[len(row)-1 for row in raw];cuts=[2*len(row)//3-1 for row in raw]
    assert lengths==prep['lengths'] and cuts==prep['training_body_cuts'] and sum(lengths)==1027 and sum(cuts)==679
    n98path=ROOT/'experiments/factoradic_walk/results/report.json';assert sha(n98path)==prep['N98_report_sha256'];n98=read(n98path)
    assert sha(ROOT/'experiments/homophonic_language/language.py')==prep['normalizer_sha256'] and sha(ROOT/'experiments/factoradic_matching/matching.py')==prep['matching_sha256']
    assert sha(ROOT/'experiments/factoradic_language/results/preparation.json')==prep['N99_preparation_sha256']
    receipt=read(ROOT/'experiments/homophonic_language/resources/receipt.json')
    for language,h in prep['resource_sha256'].items():assert sha(ROOT/f'experiments/homophonic_language/resources/{language}.txt')==h==receipt['resources'][language]['sha256']
    scalar_models={};sources={};baseline={};keychecks=0;records=[];model_hash_matches={};timings=[]
    for mode in MODES:
        model=S.ScalarModel(mode);scalar_models[mode]=model;meta=read(OUT/'models'/f'{mode}.json');assert model.alphabet==meta['alphabet'] and model.normalized_sha256==meta['normalized_sha256']==receipt['modes'][mode]['normalized_sha256']
        values=np.load(OUT/'models'/f'{mode}.npz',allow_pickle=False);assert sha(OUT/'models'/f'{mode}.npz')==meta['npz_sha256']
        assert np.allclose(values['unigrams'],[model.p1[c] for c in model.alphabet],atol=1e-15,rtol=0)
        model_hash_matches[mode]=meta['model_sha256']==meta['previous_model_sha256']
        baseline[mode]={part:max(model.score([char*n for n in sizes])['total'] for char in model.alphabet) for part,sizes in [('training',cuts),('suffix',[n-c for n,c in zip(lengths,cuts)])]}
        for i in range(2):
            s=read(OUT/mode/f'plant{i}'/'source.json');assert reproduce_plant(model,lengths,[row[0] for row in raw],mode,i)==s;sources[mode,f'plant{i}']=s
        sources[mode,'actual']=read(OUT/mode/'actual/source.json');assert sources[mode,'actual']['classes']==codec(raw)
        for i,c in enumerate(n98['controls']):
            mapping=c['mapping'];assert sorted(mapping)==list(range(83)) and c['rows']==[[mapping[v] for v in row] for row in raw]
            s=read(OUT/mode/f'control{i}'/'source.json');assert s['classes']==codec(c['rows']) and s['raw_sha256']==digest(c['rows']);sources[mode,f'control{i}']=s
    for path,h in index['result_hashes'].items():
        mode,name=path.split('/');folder=OUT/path;assert sha(folder/'result.json')==h;r=read(folder/'result.json');fit=r['fit'];e=r['evaluation'];source=sources[mode,name];data=read(folder/'input.json');payload(data,source,mode,name,cuts)
        assert sha(folder/'input.json')==binding['inputs'][path] and sha(folder/'source.json')==binding['sources'][path]
        assert all(sha(folder/f)==v for f,v in r['hashes'].items()) and fit==json.loads((folder/'stdout.txt').read_text()) and fit['input_sha256']==sha(folder/'input.json')
        assert fit['model_npz_sha256']==sha(data['model_npz']) and fit['model_json_sha256']==sha(data['model_json']) and all(sha(HERE/f)==v for f,v in fit['code_sha256'].items())
        assert fit['runtime']['numpy']=='2.2.6' and fit['runtime']['numba']=='0.61.2' and r['exitcode']==0 and r['reaped'] and not r['kill_requested'] and r['parent_deadline']==660
        assert fit['status']=='HEURISTIC_CANDIDATE' and len(fit['restarts'])==8 and not fit['global_optimum']
        stages=[json.loads(x)['stage'] for x in (folder/'events.jsonl').read_text().splitlines()];assert stages==['FIT_ENTER','WARMUP_EXIT']+[f'RESTART_{i}_EXIT' for i in range(8)]+['FIT_EXIT']
        model=scalar_models[mode];scores=[]
        for i,restart in enumerate(fit['restarts']):
            key=restart['mapping'];total_literal(key);assert len(key)==60 and all(0<=v<len(model.alphabet) for v in key) and restart['key_sha256']==digest(key)
            assert (restart['index'],restart['seed'],restart['proposals'])==(i,data['seed']+i,500000) and 0<=restart['accepted']<=500000 and 0<=restart['invalid_totality']<=500000-restart['accepted']
            text=render([[key[v] for v in row] for row in data['prefixes']],model.alphabet);expected=model.score(text);matches(expected,restart['score']);scores.append(expected['total']);keychecks+=1
        selected=max(range(8),key=lambda i:fit['restarts'][i]['score']['total']);assert selected==fit['selected_restart'] and fit['mapping']==fit['restarts'][selected]['mapping'] and fit['key_sha256']==digest(fit['mapping'])
        key=fit['mapping'];decoded=render([[key[v] for v in row] for row in source['classes']],model.alphabet);prefix=[row[:c] for row,c in zip(decoded,cuts)];suffix=[row[c:] for row,c in zip(decoded,cuts)]
        matches(model.score(prefix),fit['training_score']);matches(model.score(prefix),e['training_score']);matches(model.score(suffix),e['suffix_score'])
        assert e['constant_baselines']==baseline[mode] or all(math.isclose(e['constant_baselines'][part],baseline[mode][part],abs_tol=1e-7) for part in baseline[mode])
        assert e['frozen_body_text']==dict(zip(NAMES,decoded)) and e['training_text']==dict(zip(NAMES,prefix)) and e['suffix_text']==dict(zip(NAMES,suffix))
        if name.startswith('plant'):
            want=render(source['plain'],model.alphabet);correct=[sum(a==b for row,truth,c in zip(decoded,want,cuts) for a,b in zip(row[:c],truth[:c])),sum(a==b for row,truth,c in zip(decoded,want,cuts) for a,b in zip(row[c:],truth[c:]))]
            gate=correct[0]>=.9*679 and correct[1]>=.9*348 and e['suffix_score']['total']>baseline[mode]['suffix'];assert correct==e['correct'] and e['totals']==[679,348] and gate==e['recovery_gate']
        records.append(dict(mode=mode,case=name,suffix_score=e['suffix_score']['per_character'],key_sha256=fit['key_sha256'],correct=e.get('correct'),recovery_gate=e.get('recovery_gate'),seconds=r['elapsed']));timings.append(r['elapsed'])
    assert len(records)==index['performed_fits']==76 and keychecks==608
    for mode,info in index['modes'].items():
        plants=[r for r in records if r['mode']==mode and r['case'].startswith('plant')];assert len(plants)==2 and info['admitted']==all(r['recovery_gate'] for r in plants)
        actual=next(r for r in records if r['mode']==mode and r['case']=='actual');controls=[r['suffix_score'] for r in records if r['mode']==mode and r['case'].startswith('control')]
        assert info['controls_at_least_actual']==sum(v>=actual['suffix_score'] for v in controls) and info['actual_suffix']==actual['suffix_score']
        assert np.allclose(info['control_suffix_range'],[min(controls),max(controls)],atol=1e-12) and math.isclose(info['best_constant_suffix'],baseline[mode]['suffix']/348,abs_tol=1e-12)
    for name,value in index['max_suffix_margin_over_admitted_modes'].items():
        expected=max(r['suffix_score']-baseline[r['mode']]['suffix']/348 for r in records if r['case']==name and index['modes'][r['mode']]['admitted']);assert math.isclose(value,expected,abs_tol=1e-12)
    # Reinspect actual two failed worker inputs, not hypothetical validator tests.
    for n in pre['negatives']:
        folder=OUT/'preflight_negatives'/n['kind'];assert sha(folder/'input.json')==n['input_sha256'] and sha(folder/'stderr.txt')==n['stderr_sha256'] and n['exitcode']!=0 and not (folder/'events.jsonl').exists()
    source=sources['en_space','actual'];data=read(OUT/'en_space/actual/input.json')
    for kind in ['suffix','key']:
        bad=copy.deepcopy(data)
        if kind=='suffix':bad['prefixes'][0].append(source['classes'][0][len(bad['prefixes'][0])])
        else:bad['known_mapping']=[0]*60
        try:payload(bad,source,'en_space','actual',cuts)
        except AssertionError:pass
        else:raise AssertionError('damaged payload accepted')
    actualfit=read(OUT/'en_space/actual/result.json')['fit'];badscore=dict(actualfit['training_score'],total=actualfit['training_score']['total']+1)
    try:matches(actualfit['training_score'],badscore)
    except AssertionError:pass
    else:raise AssertionError('damaged score accepted')
    audit=dict(status='PASS',checker_sha256=sha(__file__),scalar_checker_sha256=sha(ROOT/'experiments/homophonic_language/check.py'),index_sha256=sha(OUT/'index.json'),
        fitted_keys_checked=keychecks,delta_cases=128,plant_cipher_roundtrips=8*1027,fit_count=76,all_fitted_keys_total=True,proposals=76*8*500000,records=records,numerical_models_match_N06=model_hash_matches,
        process_seconds_range=[min(timings),max(timings)],sum_process_seconds=sum(timings),damaged_artifacts_rejected=3,
        limitation='Same-agent independent literal-codec/complete-totality/given-source-key carrier/scalar-LM/key/selection/artifact audit; key initializer search not independently reproduced;not all rejected proposals/global optimality/authorship or proved plaintext. Actual complete-message meaning assessed separately.')
    with (OUT/'audit.json').open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2)
    print(json.dumps({k:v for k,v in audit.items() if k!='records'}))
if __name__=='__main__':main()
