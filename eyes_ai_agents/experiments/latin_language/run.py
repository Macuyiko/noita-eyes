"""N06 static-map optimizer, new Latin resource and stronger conditional null."""
import json
import math
import random
import sys
from collections import Counter,defaultdict
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.latin_language.language import MODES,TRAIN,CALIBRATION,build_model
sys.path.insert(0,str(ROOT/'experiments/homophonic_language'))
from experiments.homophonic_language import run as old

NAMES=old.NAMES
SEED=2026102717
MASK_REPORT_HASH='45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b'


def fixed_mask(corpus):
    path=ROOT/'results/conditional_gap.json'
    assert old.file_hash(path)==MASK_REPORT_HASH
    report=json.loads(path.read_text())
    assert report['hashes']['data/corpus.json']==old.file_hash(ROOT/'data/corpus.json')
    result={name:set(report['mask_fixed_indices'][name]) for name in NAMES}
    assert sum(map(len,result.values()))==534
    assert all(0<=index<len(corpus[name]) for name in NAMES for index in result[name])
    return result


def control(corpus,pinned,seed):
    rng=random.Random(seed)
    output,permutations={},{}
    for name in NAMES:
        row=corpus[name]
        cut=2*len(row)//3
        train,suffix=Counter(row[:cut]),Counter(row[cut:])
        fixed={row[index] for index in pinned[name]}
        buckets=defaultdict(list)
        for symbol in range(83):
            if symbol not in fixed:
                buckets[(train[symbol],suffix[symbol])].append(symbol)
        mapping=list(range(83))
        for counts,labels in sorted(buckets.items()):
            for original,new in zip(labels,rng.sample(labels,len(labels))):
                mapping[original]=new
        output[name]=[mapping[value] for value in row]
        permutations[name]=mapping
    return output,permutations


def control_invariants(raw,corpus,pinned):
    changed=0
    images=defaultdict(set)
    for name in NAMES:
        row,original=raw[name],corpus[name]
        assert len(row)==len(original)
        cut=2*len(row)//3
        assert Counter(row[:cut])==Counter(original[:cut]) and Counter(row[cut:])==Counter(original[cut:])
        assert all(row[index]==original[index] for index in pinned[name])
        assert all(a!=b for a,b in zip(row,row[1:]))
        local={}
        for a,b in zip(original,row):
            assert a not in local or local[a]==b
            local[a]=b
            images[a].add(b)
            changed+=a!=b
        assert len(set(local.values()))==len(local)
    assert set(sum(raw.values(),[]))==set(range(83))
    inconsistent=sum(len(values)>1 for values in images.values())
    globally_equivalent=not inconsistent and len({next(iter(values)) for values in images.values()})==83
    return {'changed_cells':changed,'globally_inconsistent_labels':inconsistent,'global_renaming_equivalent':globally_equivalent}


def plain_passage(model,lengths,index):
    values=model['calibration_values'][index]
    offset=(3000,6000)[index]
    assert len(values[offset:offset+1036])==1036,'UNEVALUATED_FROZEN_RESOURCE_UNAVAILABLE'
    return old.chunks(values[offset:offset+1036],lengths),offset


def plant(model,lengths,index,seed):
    plain,offset=plain_passage(model,lengths,index)
    frequencies=Counter(value for row in plain.values() for value in row)
    groups=[int(frequencies[letter]>0) for letter in range(model['size'])]
    for row in plain.values():
        for a,b in zip(row,row[1:]):
            if a==b:
                groups[a]=2
    while sum(groups)<83:
        choices=[i for i in range(model['size']) if groups[i]<frequencies[i]]
        assert choices
        selected=max(choices,key=lambda i:(frequencies[i]/(groups[i]+1),-i))
        groups[selected]+=1
    rng=random.Random(seed)
    labels=list(range(83))
    rng.shuffle(labels)
    mapping,pools,start=[-1]*83,[],0
    for letter,count in enumerate(groups):
        pool=labels[start:start+count]
        pools.append(pool)
        for symbol in pool:
            mapping[symbol]=letter
        start+=count
    assert start==83 and min(mapping)>=0
    for attempt in range(1,101):
        raw={}
        for name in NAMES:
            row=[]
            for letter in plain[name]:
                row.append(rng.choice([symbol for symbol in pools[letter] if not row or symbol!=row[-1]]))
            raw[name]=row
        if set(sum(raw.values(),[]))==set(range(83)):
            return raw,plain,mapping,attempt,offset
    raise RuntimeError('100carrier full-alphabet limit; no target fitting admitted')


def sanity(model,plain,lengths,seed):
    true=old.score_segments([np.array(plain[name]) for name in NAMES],model)
    constants=[old.score_segments([np.full(lengths[name],letter) for name in NAMES],model)['total'] for letter in range(model['size'])]
    rng=random.Random(seed)
    iid=[np.array(rng.choices(range(model['size']),weights=model['unigrams'].tolist(),k=lengths[name])) for name in NAMES]
    random_score=old.score_segments(iid,model)
    return {'passed':true['total']>max(max(constants),random_score['total']),
            'true_text_score':true,'constant_scores':constants,'iid_unigram_score':random_score}


def main():
    corpus=old.load_corpus()
    lengths={name:len(corpus[name]) for name in NAMES}
    assert sum(lengths.values())==1036
    pinned=fixed_mask(corpus)
    receipt=json.loads((HERE/'resources/receipt.json').read_text())
    for name,record in receipt['sources'].items():
        assert old.file_hash(HERE/'resources'/name)==record['sha256']
    models={mode:build_model(mode) for mode in MODES}
    for model in models.values():
        for index in range(2):
            plain_passage(model,lengths,index)
    controls=[]
    control_records=[]
    for index in range(16):
        raw,permutations=control(corpus,pinned,SEED+400+index)
        info=control_invariants(raw,corpus,pinned)
        controls.append(raw)
        control_records.append(dict(info,index=index,raw_sha256=old.digest(raw),permutation_sha256=old.digest(permutations)))
    nondegenerate=all(record['changed_cells']>0 and not record['global_renaming_equivalent'] for record in control_records)
    resources=[HERE/'resources'/name for name in receipt['sources']]
    report={'schema':'eyes-latin-static-map-v1','seed':SEED,'coordinates':'zero-based,header-inclusive,half-open',
        'lengths':lengths,'budget':{'restarts':8,'proposals_per_restart':250000,'seconds_per_fit':600},
        'hashes':{str(path.relative_to(ROOT)).replace('\\','/'):old.file_hash(path) for path in (
            ROOT/'data/corpus.json',ROOT/'eyes.py',Path(__file__),HERE/'language.py',HERE/'prepare.py',HERE/'PROTOCOL.md',
            HERE/'test_engine.py',HERE/'resources/receipt.json',ROOT/'experiments/homophonic_language/run.py',
            ROOT/'experiments/homophonic_language/language.py',ROOT/'results/conditional_gap.json',*resources)},
        'control_metadata':control_records,'control_structure_gate_passed':nondegenerate,'modes':{},
        'limitations':['Latin is a hypothesis; no new state layer or Noita source identity established.',
            'Cross-author plants test recovery transfer, not historical correctness.',
            'Controls preserve all known motif/copy values and exact labeled split histograms; monogram invariance is imposed.',
            'All target data/context constraints previously exposed; conditional retrospective comparisons,notpvalues.',
            'No score/calibration alone recovers a meaningful historical key or completes the goal.'],
        'run_status':'running'}
    output=ROOT/'results/latin_language.json'

    def save():
        output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')

    if not nondegenerate:
        report['run_status']='UNKNOWN_CONTROL_DEGENERACY;no target fits'
        save()
        return
    # Fixed random F tests null invariance/noninvariance without fitting it.
    for mode_index,mode in enumerate(MODES):
        model=models[mode]
        fixed_key=[random.Random(SEED+50+mode_index+i*83).randrange(model['size']) for i in range(83)]
        key=np.array(fixed_key)
        target_segments=old.split(corpus)
        target_scores=[old.score_segments([key[row] for row in segments],model) for segments in target_segments]
        diagnostics=[]
        for raw in controls:
            segments=old.split(raw)
            scores=[old.score_segments([key[row] for row in parts],model) for parts in segments]
            assert all(math.isclose(a['monogram_prior'],b['monogram_prior'],abs_tol=1e-9) for a,b in zip(target_scores,scores))
            diagnostics.append([scores[i]['markov']-target_scores[i]['markov'] for i in range(2)])
        markov_noninvariant=any(any(abs(value)>1e-6 for value in row) for row in diagnostics)
        info={'alphabet':model['alphabet'],'model_sha256':model['model_sha256'],
            'source_normalized_hashes':model['source_normalized_hashes'],'source_character_counts':model['source_character_counts'],
            'train_chars':model['train_chars'],'fixed_probe_key':fixed_key,'fixed_probe_key_sha256':old.digest(fixed_key),
            'fixed_key_control_markov_differences':diagnostics,'markov_nondegeneracy_gate':markov_noninvariant,
            'recovery':[],'admitted':False}
        report['modes'][mode]=info
        save()
        if not markov_noninvariant:
            info['gate_failure']='UNKNOWN_CONTROL_SCORE_DEGENERACY'
            save()
            continue
        seed=SEED+10000*mode_index
        for index in range(2):
            raw,plain,mapping,attempt,offset=plant(model,lengths,index,seed+100+index)
            objective_check=sanity(model,plain,lengths,seed+200+index)
            if not objective_check['passed']:
                info['recovery'].append({'passed':False,'status':'UNKNOWN_LANGUAGE_SANITY','sanity':objective_check})
                save()
                continue
            fitted=old.evaluate(old.fit(raw,model,seed+100+index),raw,model)
            accuracy=old.accuracies(fitted,raw,plain)
            passed=(fitted['status']=='HEURISTIC_CANDIDATE' and min(accuracy.values())>=.9 and
                    fitted['training_score']['total']>fitted['constant_baselines']['training_best'] and
                    fitted['suffix_score']['total']>fitted['constant_baselines']['suffix_best'])
            info['recovery'].append({'seed':seed+100+index,'calibration_source':CALIBRATION[index],'offset':offset,
                'raw_sha256':old.digest(raw),'plaintext_sha256':old.digest(plain),'planted_mapping':mapping,
                'planted_key_sha256':old.digest(mapping),'carrier_attempts':attempt,'sanity':objective_check,
                'fit':fitted,'accuracy':accuracy,'passed':passed})
            save()
            print(mode,'Ovid plant',index,accuracy,'passed=',passed,flush=True)
        if not all(item['passed'] for item in info['recovery']):
            info['gate_failure']='cross-author recovery below frozen threshold;no target/control fitting'
            save()
            continue
        info['admitted']=True
        info['real']=old.evaluate(old.fit(corpus,model,seed+300),corpus,model)
        info['controls']=[]
        save()
        for index,raw in enumerate(controls):
            info['controls'].append(dict(old.evaluate(old.fit(raw,model,seed+500+index),raw,model),
                                         index=index,raw_sha256=old.digest(raw)))
            save()
        info['real_strictly_beats_controls']=sum(item['suffix_score']['total']<info['real']['suffix_score']['total'] for item in info['controls'])
        save()
        print(mode,'target frozen suffix control rank:',info['real_strictly_beats_controls'],'/16',flush=True)
    report['run_status']='finished;independent audit pending'
    save()
    print('Report SHA256:',old.file_hash(output),flush=True)


if __name__=='__main__':
    main()
