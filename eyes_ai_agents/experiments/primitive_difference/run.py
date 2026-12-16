"""Small fixed power-difference/repeated-alphabet key recovery, no free map."""
import hashlib
import json
import math
import random
import sys
from pathlib import Path

import numpy as np
from numba import njit

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from eyes import NAMES,load_corpus
from experiments.homophonic_language.language import MODES,build_model,score_segments,digest,file_hash

SEED=2026102716
ROOTS=[g for g in range(1,83) if len({pow(g,e,83) for e in range(82)})==82]
assert len(ROOTS)==40


def key_tables(size,p=83):
    roots=[g for g in range(1,p) if len({pow(g,e,p) for e in range(p-1)})==p-1]
    parameters,tables=[],[]
    for root in roots:
        inverse={pow(root,e,p):e for e in range(p-1)}
        for offset in range(p-1):
            parameters.append((root,offset))
            tables.append([-1]+[((inverse[d]+offset)%(p-1))%size for d in range(1,p)])
    return parameters,np.array(tables,dtype=np.int64)


def deltas(corpus,h):
    return {name:[(corpus[name][i]-(corpus[name][i-1] if i else 0))%83
                  for i in range(h,len(corpus[name]))] for name in NAMES}


def splits(corpus,coded,h):
    train=[np.array(coded[name][:2*len(corpus[name])//3-h],dtype=np.int64) for name in NAMES]
    suffix=[np.array(coded[name][2*len(corpus[name])//3-h:],dtype=np.int64) for name in NAMES]
    return train,suffix


def score_layout(segments):
    grams=np.array([row[i:i+4] for row in segments for i in range(len(row)-3)],dtype=np.int64).reshape(-1,4)
    counts=np.bincount(np.concatenate(segments),minlength=83).astype(np.int64)
    return grams,counts


@njit
def all_scores(tables,grams,counts,quad,probabilities):
    size=len(probabilities)
    length=np.sum(counts)
    output=np.empty(len(tables),dtype=np.float64)
    for key in range(len(tables)):
        table=tables[key]
        score=0.0
        for gram in grams:
            index=((table[gram[0]]*size+table[gram[1]])*size+table[gram[2]])*size+table[gram[3]]
            score+=quad[index]
        frequencies=np.zeros(size,dtype=np.int64)
        for d in range(1,len(counts)):
            frequencies[table[d]]+=counts[d]
        for letter in range(size):
            count=frequencies[letter]
            if count:
                score-=count*math.log(count/(length*probabilities[letter]))
        output[key]=score
    return output


def fit_evaluate(corpus,model,h):
    coded=deltas(corpus,h)
    if any(0 in row for row in coded.values()):
        return {'status':'STRUCTURALLY_INVALID_ZERO_DIFFERENCE','h':h,'keys_evaluated':0}
    parameters,tables=key_tables(model['size'])
    train,suffix=splits(corpus,coded,h)
    scores=all_scores(tables,*score_layout(train),model['quad_scores'],model['unigrams'])
    order=sorted(range(len(scores)),key=lambda i:(-float(scores[i]),parameters[i]))
    selected=order[0]
    root,offset=parameters[selected]
    mapping=tables[selected]
    key={'g':root,'k':offset,'mode':model['mode'],'h':h}
    plain_train=[mapping[row] for row in train]
    plain_suffix=[mapping[row] for row in suffix]
    actual=score_segments(plain_train,model)
    assert math.isclose(actual['total'],float(scores[selected]),abs_tol=1e-6)
    constants={}
    for label,segments in (('training',train),('suffix',suffix)):
        constants[label]=max(score_segments([np.full(len(row),letter,dtype=np.int64) for row in segments],model)['total']
                             for letter in range(model['size']))
    return {'status':'FROZEN_ENUMERATED_KEY','key':key,'key_sha256':digest(key),
        'mapping_sha256':digest(mapping.tolist()),'keys_evaluated':len(parameters),
        'training_selection':'maximum training objective; lexicographic(g,k) tie-break',
        'training_ranking_sha256':digest(order),'training_top_keys':[{'g':parameters[i][0],'k':parameters[i][1],
            'score':float(scores[i])} for i in order[:5]],
        'training_score':actual,'suffix_score':score_segments(plain_suffix,model),
        'best_constant_scores':constants,'derived_deltas_sha256':digest(coded),
        'frozen_text':{name:''.join(model['alphabet'][mapping[d]] for d in coded[name]) for name in NAMES}}


def passage(model,lengths,h,index):
    values=model['values']
    band=values[7*len(values)//10:8*len(values)//10]
    offset=3000+3000*index
    total=sum(length-h for length in lengths.values())
    assert len(band[offset:offset+total])==total, 'UNEVALUATED_FROZEN_RESOURCE_UNAVAILABLE'
    text,at={},0
    selected=band[offset:offset+total].tolist()
    for name in NAMES:
        text[name]=selected[at:at+lengths[name]-h]
        at+=lengths[name]-h
    assert at==total
    return text,offset,len(band)


def plant(model,lengths,h,index,seed):
    plain,offset,band_length=passage(model,lengths,h,index)
    rng=random.Random(seed)
    root,rotation=rng.choice(ROOTS),rng.randrange(82)
    pools=[[e for e in range(82) if ((e+rotation)%82)%model['size']==letter] for letter in range(model['size'])]
    assert all(pools)
    for attempt in range(1,101):
        raw,carriers={},{}
        for name in NAMES:
            previous=rng.randrange(1,83) if h else 0
            output=[previous] if h else []
            exponents=[]
            for letter in plain[name]:
                exponent=rng.choice(pools[letter])
                previous=(previous+pow(root,exponent,83))%83
                output.append(previous)
                exponents.append(exponent)
            raw[name],carriers[name]=output,exponents
        if {x for row in raw.values() for x in row}==set(range(83)):
            assert all(a!=b for row in raw.values() for a,b in zip(row,row[1:]))
            key={'g':root,'k':rotation,'mode':model['mode'],'h':h}
            return raw,plain,key,carriers,attempt,offset,band_length
    raise RuntimeError('plant full ciphertext-alphabet generation unavailable after100carrier draws')


def accuracy(fitted,plain,raw,model,h):
    if fitted['status']!='FROZEN_ENUMERATED_KEY':
        return {'training':0.0,'suffix':0.0}
    result={}
    for split in ('training','suffix'):
        good=total=0
        for name in NAMES:
            cut=2*len(raw[name])//3-h
            interval=range(cut) if split=='training' else range(cut,len(plain[name]))
            for position in interval:
                good+=fitted['frozen_text'][name][position]==model['alphabet'][plain[name][position]]
                total+=1
        result[split]=good/total
    return result


def control(corpus,seed):
    rename=list(range(83))
    rename[1:]=random.Random(seed).sample(range(1,83),82)
    return {name:[rename[value] for value in corpus[name]] for name in NAMES}


def main():
    corpus=load_corpus()
    lengths={name:len(corpus[name]) for name in NAMES}
    assert sum(lengths.values())==1036
    dependency=ROOT/'experiments/homophonic_language'
    receipt=json.loads((dependency/'resources/receipt.json').read_text())
    source_receipt=json.loads((HERE/'resources/receipt.json').read_text())
    assert file_hash(HERE/'resources/why83.txt')==source_receipt['sha256']
    models={mode:build_model(mode) for mode in MODES}
    preflight={}
    for mode,model in models.items():
        assert model['model_sha256']==receipt['modes'][mode]['model_sha256']
        for h in (0,1):
            for index in range(2):
                _,offset,band=passage(model,lengths,h,index)
                preflight[f'{mode}_h{h}_{index}']={'band_length':band,'offset':offset,'required':1036-9*h}
    report={'schema':'eyes-fixed-primitive-difference-v1','seed':SEED,'preflight':preflight,
        'coordinates':'zero-based, header-inclusive, half-open; decoded source index=full_position-h',
        'roots':ROOTS,'keys_per_fit':3280,'source_receipt':source_receipt,
        'hashes':{str(path.relative_to(ROOT)).replace('\\','/'):file_hash(path) for path in (
            ROOT/'data/corpus.json',ROOT/'eyes.py',Path(__file__),HERE/'PROTOCOL.md',HERE/'prepare.py',HERE/'test_engine.py',
            HERE/'resources/why83.txt',HERE/'resources/receipt.json',dependency/'language.py',
            dependency/'resources/receipt.json',dependency/'resources/en.txt',dependency/'resources/fi.txt')},
        'hypotheses':{},'run_status':'running',
        'limitations':['Speculative community construction, not an authenticated developer key or method.',
            'Fixed small subclass of N07delta83homophony, not a new arbitrary-logarithm-letter model.',
            'All target data exposed; retrospective selection/evaluation, not discoverypvalues.',
            'h1 proposes only body plaintext/IV role; not a complete solution without independent support.']}
    output=ROOT/'results/primitive_difference.json'

    def save():
        output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

    # Compile on a non-target tiny input, not counted as key fitting.
    _,tables=key_tables(models[MODES[0]]['size'])
    all_scores(tables[:1],np.array([[1,2,3,4]],dtype=np.int64),np.array([0,1,1,1,1]+[0]*78,dtype=np.int64),
               models[MODES[0]]['quad_scores'],models[MODES[0]]['unigrams'])
    for mode_index,mode in enumerate(MODES):
        model=models[mode]
        for h in (0,1):
            seed=SEED+10000*mode_index+1000*h
            label=f'{mode}_h{h}'
            info={'mode':mode,'h':h,'model_sha256':model['model_sha256'],'alphabet':model['alphabet'],
                  'recovery':[],'admitted':False}
            report['hypotheses'][label]=info
            for index in range(2):
                raw,plain,key,carriers,attempt,offset,band=plant(model,lengths,h,index,seed+100+index)
                fitted=fit_evaluate(raw,model,h)
                recovered=accuracy(fitted,plain,raw,model,h)
                passed=(min(recovered.values())>=.9 and fitted['status']=='FROZEN_ENUMERATED_KEY' and
                    all(fitted[split+'_score']['total']>fitted['best_constant_scores'][split] for split in ('training','suffix')))
                info['recovery'].append({'seed':seed+100+index,'offset_in_reserved_70_80_band':offset,
                    'band_characters':band,'carrier_attempts':attempt,'planted_key':key,'planted_key_sha256':digest(key),
                    'raw_sha256':digest(raw),'plain_sha256':digest(plain),'carrier_sha256':digest(carriers),
                    'accuracy':recovered,'passed':passed,'fit':fitted})
                save()
                print(label,'plant',index,recovered,'passed=',passed,flush=True)
            if not all(item['passed'] for item in info['recovery']):
                info['gate_failure']='fresh synthetic plaintext recovery below frozen threshold'
                save()
                continue
            info['admitted']=True
            info['real']=fit_evaluate(corpus,model,h)
            info['controls']=[]
            save()
            for index in range(32):
                raw=control(corpus,SEED+400+index)
                info['controls'].append(dict(fit_evaluate(raw,model,h),index=index,raw_sha256=digest(raw)))
            actual=info['real']['suffix_score']['total']
            info['real_strictly_beats_controls']=sum(item['suffix_score']['total']<actual for item in info['controls'])
            save()
            print(label,'real suffix control rank:',info['real_strictly_beats_controls'],'/32',flush=True)
    report['run_status']='finished; independent audit pending'
    save()
    print('Report SHA256:',file_hash(output),flush=True)


if __name__=='__main__':
    main()
