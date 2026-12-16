"""Independent repeated-multiplication tables, Counter model and batched audit."""
import itertools
import json
import math
import random
import sys
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.homophonic_language.check import ScalarModel,MODES,NAMES,LENGTHS,digest,file_hash,same_scores


def parameters_and_tables(size):
    parameters,rows,roots=[],[],[]
    for root in range(1,83):
        value=1
        sequence=[]
        for _ in range(82):
            sequence.append(value)
            value=value*root%83
        if len(set(sequence))!=82:
            continue
        assert value==1 and set(sequence)==set(range(1,83))
        roots.append(root)
        for rotation in range(82):
            table=[-1]*83
            for exponent,difference in enumerate(sequence):
                table[difference]=((exponent+rotation)%82)%size
            parameters.append((root,rotation))
            rows.append(table)
    return roots,parameters,np.array(rows,dtype=np.int64)


def compute_deltas(raw,h):
    result={}
    for name in NAMES:
        previous=raw[name][0] if h else 0
        row=[]
        for card in raw[name][h:]:
            row.append((card+83-previous)%83)
            previous=card
        result[name]=row
    return result


def language_table(model):
    # Direct scalar Counter probabilities, not the fit's NumPy count tensors.
    probability=ScalarModel.conditional.__wrapped__
    return np.fromiter((probability(model,''.join(chars)) for chars in itertools.product(model.alphabet,repeat=4)),
                       dtype=np.float64,count=len(model.alphabet)**4)


def independently_score_all(coded,raw,h,tables,quad,model):
    segments=[coded[name][:2*len(raw[name])//3-h] for name in NAMES]
    flat=np.array(sum(segments,[]),dtype=np.int64)
    starts=[]
    position=0
    for segment in segments:
        starts.extend(range(position,position+len(segment)-3))
        position+=len(segment)
    starts=np.array(starts,dtype=np.int64)
    size=len(model.alphabet)
    probabilities=np.array([model.p1[letter] for letter in model.alphabet])
    result=[]
    for offset in range(0,len(tables),64):
        batch=tables[offset:offset+64]
        decoded=batch[:,flat]
        indices=((decoded[:,starts]*size+decoded[:,starts+1])*size+decoded[:,starts+2])*size+decoded[:,starts+3]
        markov=np.sum(quad[indices],axis=1)
        labels=decoded+np.arange(len(batch))[:,None]*size
        counts=np.bincount(labels.ravel(),minlength=len(batch)*size).reshape(len(batch),size)
        terms=counts*np.log(np.maximum(counts,1)/(len(flat)*probabilities[None,:]))
        result.extend((markov-np.sum(terms,axis=1)).tolist())
    return result


def verify_fit(stored,raw,model,h,parameters,tables,quad):
    coded=compute_deltas(raw,h)
    if any(0 in row for row in coded.values()):
        assert stored['status']=='STRUCTURALLY_INVALID_ZERO_DIFFERENCE' and stored['keys_evaluated']==0
        return {'status':stored['status']}
    assert stored['status']=='FROZEN_ENUMERATED_KEY' and stored['keys_evaluated']==3280
    assert stored['derived_deltas_sha256']==digest(coded)
    key=stored['key']
    assert key['h']==h and key['mode'] in MODES and digest(key)==stored['key_sha256']
    index=parameters.index((key['g'],key['k']))
    mapping=tables[index]
    assert digest(mapping.tolist())==stored['mapping_sha256']
    scores=independently_score_all(coded,raw,h,tables,quad,model)
    ordering=sorted(range(len(scores)),key=lambda i:(-scores[i],parameters[i]))
    assert ordering[0]==index
    assert digest(ordering)==stored['training_ranking_sha256'], 'independent complete key-ranking transcript mismatch'
    for position,entry in enumerate(stored['training_top_keys']):
        at=ordering[position]
        assert (entry['g'],entry['k'])==parameters[at]
        assert math.isclose(entry['score'],scores[at],abs_tol=1e-6)
    text={name:''.join(model.alphabet[mapping[difference]] for difference in coded[name]) for name in NAMES}
    assert text==stored['frozen_text']
    train=[text[name][:2*len(raw[name])//3-h] for name in NAMES]
    suffix=[text[name][2*len(raw[name])//3-h:] for name in NAMES]
    for label,segments in (('training',train),('suffix',suffix)):
        scalar=model.score(segments)
        same_scores(stored[label+'_score'],scalar)
        n=sum(map(len,segments))
        windows=sum(len(segment)-3 for segment in segments)
        baseline=max(windows*model.conditional(letter*4)+n*math.log(model.p1[letter]) for letter in model.alphabet)
        assert math.isclose(baseline,stored['best_constant_scores'][label],abs_tol=1e-6)
    return {'key_sha256':stored['key_sha256'],'all3280_key_scores_and_ranking_verified':True,
            'train_total':stored['training_score']['total'],'suffix_total':stored['suffix_score']['total']}


def regenerate(model,lengths,h,index,seed,roots,mode):
    band=model.text[7*len(model.text)//10:8*len(model.text)//10]
    offset=3000+3000*index
    n=sum(length-h for length in lengths.values())
    passage=band[offset:offset+n]
    assert len(passage)==n
    plain,at={},0
    for name in NAMES:
        plain[name]=[model.alphabet.index(c) for c in passage[at:at+lengths[name]-h]]
        at+=lengths[name]-h
    rng=random.Random(seed)
    root,rotation=rng.choice(roots),rng.randrange(82)
    pools=[]
    for letter in range(len(model.alphabet)):
        pools.append([e for e in range(82) if ((e+rotation)%82)%len(model.alphabet)==letter])
    for attempt in range(1,101):
        raw,carriers={},{}
        for name in NAMES:
            previous=rng.randrange(1,83) if h else 0
            row=[previous] if h else []
            exponents=[]
            for letter in plain[name]:
                e=rng.choice(pools[letter])
                # Repeated multiplication, independent of runner pow().
                power=1
                for _ in range(e):
                    power=power*root%83
                previous=(previous+power)%83
                row.append(previous)
                exponents.append(e)
            raw[name],carriers[name]=row,exponents
        if set(sum(raw.values(),[]))==set(range(83)):
            assert all(a!=b for row in raw.values() for a,b in zip(row,row[1:]))
            key={'g':root,'k':rotation,'mode':mode,'h':h}
            return raw,plain,key,carriers,attempt,offset,len(band)
    raise AssertionError('100synthetic carrier limit')


def renamed(corpus,seed):
    rng=random.Random(seed)
    images=rng.sample(list(range(1,83)),82)
    mapping={0:0,**dict(zip(range(1,83),images))}
    return {name:[mapping[value] for value in corpus[name]] for name in NAMES}


def main():
    path=ROOT/'results/primitive_difference.json'
    report=json.loads(path.read_text(encoding='utf-8'))
    assert report['seed']==2026102716 and report['keys_per_fit']==3280
    assert report['run_status']=='finished; independent audit pending'
    for relative,expected in report['hashes'].items():
        assert file_hash(ROOT/relative)==expected,relative
    assert file_hash(HERE/'resources/why83.txt')==report['source_receipt']['sha256']
    data=json.loads((ROOT/'data/corpus.json').read_text())
    assert data['schema']=='eyes-full-ciphertext-v1'
    corpus=data['full']
    lengths={name:len(corpus[name]) for name in NAMES}
    assert tuple(lengths.values())==LENGTHS and sum(LENGTHS)==1036
    assert set(report['hypotheses'])=={f'{mode}_h{h}' for mode in MODES for h in (0,1)}
    audit={'schema':'eyes-fixed-power-difference-independent-audit-v1',
        'report_sha256':file_hash(path),'checker_sha256':file_hash(Path(__file__)),
        'scalar_language_checker_sha256':file_hash(ROOT/'experiments/homophonic_language/check.py'),
        'hypotheses':{},'scope':'Finite-key recovery/score audit, not historical construction or plaintext identification.'}
    fits=0
    for mode_index,mode in enumerate(MODES):
        model=ScalarModel(mode)
        quad=language_table(model)
        roots,parameters,tables=parameters_and_tables(len(model.alphabet))
        assert roots==report['roots'] and len(parameters)==3280
        for h in (0,1):
            label=f'{mode}_h{h}'
            info=report['hypotheses'][label]
            assert info['mode']==mode and info['h']==h and info['alphabet']==model.alphabet
            verified={'admitted':info['admitted'],'recovery':[]}
            assert len(info['recovery'])==2
            for index,stored in enumerate(info['recovery']):
                seed=report['seed']+10000*mode_index+1000*h+100+index
                assert stored['seed']==seed
                raw,plain,key,carriers,attempt,offset,band=regenerate(model,lengths,h,index,seed,roots,mode)
                assert stored['offset_in_reserved_70_80_band']==offset and stored['band_characters']==band
                assert report['preflight'][f'{label}_{index}']=={'band_length':band,'offset':offset,'required':1036-9*h}
                assert digest(raw)==stored['raw_sha256'] and digest(plain)==stored['plain_sha256']
                assert digest(carriers)==stored['carrier_sha256'] and attempt==stored['carrier_attempts']
                assert key==stored['planted_key'] and digest(key)==stored['planted_key_sha256']
                item=verify_fit(stored['fit'],raw,model,h,parameters,tables,quad)
                accuracy={}
                for split in ('training','suffix'):
                    good=total=0
                    for name in NAMES:
                        cut=2*len(raw[name])//3-h
                        interval=range(cut) if split=='training' else range(cut,len(plain[name]))
                        for position in interval:
                            total+=1
                            good+=stored['fit']['frozen_text'][name][position]==model.alphabet[plain[name][position]]
                    accuracy[split]=good/total
                assert accuracy==stored['accuracy']
                fit=stored['fit']
                passed=(min(accuracy.values())>=.9 and all(fit[split+'_score']['total']>fit['best_constant_scores'][split]
                                                         for split in ('training','suffix')))
                assert passed==stored['passed']
                verified['recovery'].append(dict(item,accuracy=accuracy,passed=passed))
                fits+=1
            admitted=all(item['passed'] for item in verified['recovery'])
            assert admitted==info['admitted']
            if admitted:
                verified['real']=verify_fit(info['real'],corpus,model,h,parameters,tables,quad)
                fits+=1
                assert len(info['controls'])==32
                for index,stored in enumerate(info['controls']):
                    raw=renamed(corpus,report['seed']+400+index)
                    assert stored['index']==index and stored['raw_sha256']==digest(raw)
                    verify_fit(stored,raw,model,h,parameters,tables,quad)
                    fits+=1
                rank=sum(item['suffix_score']['total']<info['real']['suffix_score']['total'] for item in info['controls'])
                assert rank==info['real_strictly_beats_controls']
                verified['real_strictly_beats_controls']=rank
            else:
                assert 'real' not in info and 'controls' not in info
            audit['hypotheses'][label]=verified
            print(label,'all frozen key scores/rankings, source mechanics and gates verified; admitted=',admitted,flush=True)
        ScalarModel.conditional.cache_clear()
    audit['complete_fits_independently_enumerated']=fits
    audit['individual_training_keys_verified']=fits*3280
    output=ROOT/'results/primitive_difference_audit.json'
    output.write_text(json.dumps(audit,indent=2)+'\n',encoding='utf-8')
    print('Audit SHA256:',file_hash(output),flush=True)


if __name__=='__main__':
    main()
