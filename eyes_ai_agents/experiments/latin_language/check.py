"""Independent Latin Counter-model, cross-author gate and conditional-null audit."""
import json
import hashlib
import math
import random
import sys
import unicodedata
from collections import Counter,defaultdict
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.homophonic_language.check import ScalarModel,verify_fit,same_scores,digest,file_hash,NAMES,LENGTHS
from experiments.conditional_gap.check import copy_runs,make_mask

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
TRAIN=('caesar/gall1.txt','caesar/gall2.txt','cicero/off1.txt','cicero/off2.txt')
CALIBRATION=('ovid/ovid.met1.txt','ovid/ovid.met2.txt')
MODES=('la_space','la_letters')


class ScalarLatin(ScalarModel):
    def __init__(self,mode):
        self.alphabet='abcdefghijklmnopqrstuvwxyz'+(' ' if mode=='la_space' else '')
        self.sources={}
        for name in TRAIN+CALIBRATION:
            value=unicodedata.normalize('NFC',(HERE/'resources'/name).read_text(encoding='utf-8-sig')).lower()
            output=[]
            for character in value:
                if 'a'<=character<='z':
                    output.append(character)
                elif mode=='la_space' and output and output[-1]!=' ':
                    output.append(' ')
            self.sources[name]=''.join(output).strip()
        self.counts=[None]+[Counter() for _ in range(4)]
        for name in TRAIN:
            text=self.sources[name]
            for width in range(1,5):
                self.counts[width].update(text[i:i+width] for i in range(len(text)-width+1))
        self.prefix_totals={}
        for width in range(2,5):
            prefix=Counter()
            for word,count in self.counts[width].items():
                prefix[word[:-1]]+=count
            self.prefix_totals[width]=prefix
        length=sum(self.counts[1].values())
        self.p1={letter:(self.counts[1][letter]+.5)/(length+.5*len(self.alphabet)) for letter in self.alphabet}


def regeneration(model,index,seed):
    source=CALIBRATION[index]
    offset=(3000,6000)[index]
    passage=model.sources[source][offset:offset+1036]
    assert len(passage)==1036
    plain,at={},0
    for name,length in zip(NAMES,LENGTHS):
        plain[name]=[model.alphabet.index(letter) for letter in passage[at:at+length]]
        at+=length
    frequencies=Counter(sum(plain.values(),[]))
    groups=[int(frequencies[i]>0) for i in range(len(model.alphabet))]
    for row in plain.values():
        for first,second in zip(row,row[1:]):
            if first==second:
                groups[first]=2
    while sum(groups)<83:
        eligible=[i for i in range(len(groups)) if groups[i]<frequencies[i]]
        chosen=max(eligible,key=lambda i:(frequencies[i]/(groups[i]+1),-i))
        groups[chosen]+=1
    rng=random.Random(seed)
    labels=list(range(83))
    rng.shuffle(labels)
    mapping,pools,at=[-1]*83,[],0
    for letter,count in enumerate(groups):
        pool=labels[at:at+count]
        pools.append(pool)
        for symbol in pool:
            mapping[symbol]=letter
        at+=count
    for attempt in range(1,101):
        raw={}
        for name in NAMES:
            row=[]
            for letter in plain[name]:
                allowed=[x for x in pools[letter] if not row or x!=row[-1]]
                row.append(rng.choice(allowed))
            raw[name]=row
        if set(sum(raw.values(),[]))==set(range(83)):
            return raw,plain,mapping,attempt,offset
    raise AssertionError('100carrier limit')


def conditional_control(corpus,pinned,seed):
    rng=random.Random(seed)
    output,permutations={},{}
    for name in NAMES:
        row=corpus[name]
        cut=2*len(row)//3
        frozen={row[index] for index in pinned[name]}
        groups=defaultdict(list)
        for symbol in range(83):
            if symbol not in frozen:
                groups[(row[:cut].count(symbol),row[cut:].count(symbol))].append(symbol)
        permutation=list(range(83))
        for signature in sorted(groups):
            bucket=groups[signature]
            images=rng.sample(bucket,len(bucket))
            for original,image in zip(bucket,images):
                permutation[original]=image
        output[name]=[permutation[value] for value in row]
        permutations[name]=permutation
    return output,permutations


def invariants(raw,corpus,pinned):
    changed=0
    images=defaultdict(set)
    for name in NAMES:
        left,right=corpus[name],raw[name]
        cut=2*len(left)//3
        assert Counter(left[:cut])==Counter(right[:cut]) and Counter(left[cut:])==Counter(right[cut:])
        assert all(left[i]==right[i] for i in pinned[name])
        assert all(a!=b for a,b in zip(right,right[1:]))
        pairs=set(zip(left,right))
        assert len(pairs)==len(set(left))==len(set(right))
        for original,image in pairs:
            images[original].add(image)
        changed+=sum(a!=b for a,b in zip(left,right))
    assert set(sum(raw.values(),[]))==set(range(83))
    inconsistent=sum(len(values)>1 for values in images.values())
    global_equivalent=not inconsistent and len({next(iter(values)) for values in images.values()})==83
    return {'changed_cells':changed,'globally_inconsistent_labels':inconsistent,'global_renaming_equivalent':global_equivalent}


def main():
    path=ROOT/'results/latin_language.json'
    report=json.loads(path.read_text())
    assert report['seed']==2026102717 and report['run_status']=='finished;independent audit pending'
    assert report['budget']=={'restarts':8,'proposals_per_restart':250000,'seconds_per_fit':600}
    for relative,expected in report['hashes'].items():
        assert file_hash(ROOT/relative)==expected,relative
    receipt=json.loads((HERE/'resources/receipt.json').read_text())
    assert receipt['commit']=='76229acaf02efd1964ac32009408a90b6f279758'
    for name,record in receipt['sources'].items():
        assert file_hash(HERE/'resources'/name)==record['sha256']
        raw=(HERE/'resources'/name).read_bytes()
        assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==record['git_blob_sha1']
    data=json.loads((ROOT/'data/corpus.json').read_text())
    assert data['schema']=='eyes-full-ciphertext-v1'
    corpus=data['full']
    assert tuple(len(corpus[name]) for name in NAMES)==LENGTHS and sum(LENGTHS)==1036
    pinned=make_mask(corpus,copy_runs(corpus))
    mask_report=json.loads((ROOT/'results/conditional_gap.json').read_text())
    assert {name:sorted(indices) for name,indices in pinned.items()}==mask_report['mask_fixed_indices']
    controls=[]
    for index,metadata in enumerate(report['control_metadata']):
        raw,permutations=conditional_control(corpus,pinned,report['seed']+400+index)
        actual=invariants(raw,corpus,pinned)
        assert metadata==dict(actual,index=index,raw_sha256=digest(raw),permutation_sha256=digest(permutations))
        controls.append(raw)
    assert len(controls)==16 and report['control_structure_gate_passed']
    assert all(item['changed_cells']>0 and not item['global_renaming_equivalent'] for item in report['control_metadata'])
    audit={'schema':'eyes-latin-cross-author-independent-audit-v1','report_sha256':file_hash(path),
        'checker_sha256':file_hash(Path(__file__)),'scalar_checker_sha256':file_hash(ROOT/'experiments/homophonic_language/check.py'),
        'mask_checker_sha256':file_hash(ROOT/'experiments/conditional_gap/check.py'),'modes':{},
        'scope':'Cross-author static-language recovery/conditional-control audit, not a historical solution.'}
    for mode_index,mode in enumerate(MODES):
        model,info=ScalarLatin(mode),report['modes'][mode]
        assert model.alphabet==info['alphabet']
        assert {name:len(text) for name,text in model.sources.items()}==info['source_character_counts']
        assert {name:hashlib.sha256(text.encode()).hexdigest() for name,text in model.sources.items()}==info['source_normalized_hashes']
        assert sum(len(model.sources[name]) for name in TRAIN)==info['train_chars']
        key=info['fixed_probe_key']
        assert key==[random.Random(report['seed']+50+mode_index+i*83).randrange(len(model.alphabet)) for i in range(83)]
        assert digest(key)==info['fixed_probe_key_sha256']

        def key_scores(raw):
            text={name:''.join(model.alphabet[key[x]] for x in raw[name]) for name in NAMES}
            return [model.score([text[name][:2*len(text[name])//3] for name in NAMES]),
                    model.score([text[name][2*len(text[name])//3:] for name in NAMES])]

        target=key_scores(corpus)
        for index,raw in enumerate(controls):
            scores=key_scores(raw)
            for split in range(2):
                assert math.isclose(scores[split]['monogram_prior'],target[split]['monogram_prior'],abs_tol=1e-7)
                assert math.isclose(scores[split]['markov']-target[split]['markov'],info['fixed_key_control_markov_differences'][index][split],abs_tol=1e-7)
        assert info['markov_nondegeneracy_gate'] and any(abs(x)>1e-6 for row in info['fixed_key_control_markov_differences'] for x in row)
        verified={'admitted':info['admitted'],'recovery':[]}
        assert len(info['recovery'])==2
        seed=report['seed']+10000*mode_index
        for index,stored in enumerate(info['recovery']):
            raw,plain,mapping,attempt,offset=regeneration(model,index,seed+100+index)
            plain_segments=[''.join(model.alphabet[x] for x in plain[name]) for name in NAMES]
            same_scores(stored['sanity']['true_text_score'],model.score(plain_segments))
            for letter,expected in zip(model.alphabet,stored['sanity']['constant_scores']):
                assert math.isclose(model.score([letter*length for length in LENGTHS])['total'],expected,abs_tol=1e-7)
            rng=random.Random(seed+200+index)
            iid=[''.join(model.alphabet[x] for x in rng.choices(range(len(model.alphabet)),weights=[model.p1[c] for c in model.alphabet],k=length)) for length in LENGTHS]
            same_scores(stored['sanity']['iid_unigram_score'],model.score(iid))
            sanity=stored['sanity']
            sanity_passed=sanity['true_text_score']['total']>max(max(sanity['constant_scores']),sanity['iid_unigram_score']['total'])
            assert sanity_passed==sanity['passed']
            if not sanity_passed:
                assert 'fit' not in stored and stored['status']=='UNKNOWN_LANGUAGE_SANITY' and not stored['passed']
                verified['recovery'].append({'status':'UNKNOWN_LANGUAGE_SANITY','passed':False})
                continue
            assert stored['seed']==seed+100+index and stored['calibration_source']==CALIBRATION[index] and stored['offset']==offset
            assert digest(raw)==stored['raw_sha256'] and digest(plain)==stored['plaintext_sha256']
            assert mapping==stored['planted_mapping'] and digest(mapping)==stored['planted_key_sha256']
            assert attempt==stored['carrier_attempts']
            item=verify_fit(stored['fit'],raw,model)
            if stored['fit']['status']=='UNKNOWN_TIMEOUT':
                assert not stored['passed'] and stored['accuracy']=={'training':0.0,'suffix':0.0}
                verified['recovery'].append(dict(item,passed=False))
                continue
            accuracy={}
            for split in ('training','suffix'):
                good=total=0
                for name in NAMES:
                    cut=2*len(raw[name])//3
                    interval=range(cut) if split=='training' else range(cut,len(raw[name]))
                    for position in interval:
                        total+=1
                        good+=stored['fit']['mapping'][raw[name][position]]==plain[name][position]
                accuracy[split]=good/total
            assert accuracy==stored['accuracy']
            passed=min(accuracy.values())>=.9 and item['training_constant_margin']>0 and item['suffix_constant_margin']>0
            assert passed==stored['passed']
            verified['recovery'].append(dict(item,accuracy=accuracy,passed=passed))
        admitted=all(item['passed'] for item in verified['recovery'])
        assert admitted==info['admitted']
        if admitted:
            verified['real']=verify_fit(info['real'],corpus,model)
            assert len(info['controls'])==16
            verified['controls']=[]
            for index,stored in enumerate(info['controls']):
                assert stored['index']==index and stored['raw_sha256']==digest(controls[index])
                verified['controls'].append(verify_fit(stored,controls[index],model))
            rank=sum(row['suffix_score']['total']<info['real']['suffix_score']['total'] for row in info['controls'])
            assert rank==info['real_strictly_beats_controls']
            verified['real_strictly_beats_controls']=rank
        else:
            assert 'real' not in info and 'controls' not in info
        audit['modes'][mode]=verified
        print(mode,'independent Latin/gate/strong-control/key/score audit passes; admitted=',admitted,flush=True)
    output=ROOT/'results/latin_language_audit.json'
    output.write_text(json.dumps(audit,indent=2)+'\n',encoding='utf-8')
    print('Audit SHA256:',file_hash(output),flush=True)


if __name__=='__main__':
    main()
