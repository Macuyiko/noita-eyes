"""Independent source-field, equality-class and frozen-prediction audit."""
import csv
import hashlib
import html
import itertools
import json
import random
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
NAMES=('E1','W1','E2','W2','E3','W3','E4','W4','E5')
MODES=('letters','space','printable')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def normalize(value,mode):
    value=html.unescape(unicodedata.normalize('NFC',value).lower())
    value=value.replace('\\n','\n').replace('\\r','\r').replace('\\t','\t')
    value=re.sub('<[^>]*>','',value)
    if mode=='letters':
        return re.sub('[^a-z]','',value)
    if mode=='space':
        return re.sub('[^a-z]+',' ',value).strip()
    assert mode=='printable'
    return re.sub(r'\s+',' ',value).strip()


def read_source():
    with (HERE/'resources/common.csv').open(encoding='utf-8-sig',newline='') as handle:
        records=list(csv.reader(handle))
    header=records.pop(0)
    assert header.count('en')==1
    column=header.index('en')
    fields,metadata={},{}
    for record_number,row in enumerate(records,2):
        if not row:
            continue
        key=row[0]
        if re.search('book|tablet',key,re.IGNORECASE):
            assert key not in fields and len(row)>column
            fields[key]=row[column]
            metadata[key]={'csv_record':record_number,'raw_field_sha256':digest(row[column])}
    return fields,metadata


def local_record(sequence,text,h):
    if len(text)!=len(sequence)-h:
        return {'kind':'LENGTH','expected':len(sequence)-h,'actual':len(text)},None
    classes=defaultdict(list)
    for full_position in range(h,2*len(sequence)//3):
        classes[sequence[full_position]].append(full_position)
    conflicts=[]
    mapping={}
    for symbol,positions in classes.items():
        letter=text[positions[0]-h]
        mapping[symbol]=letter
        for position in positions[1:]:
            other=text[position-h]
            if other!=letter:
                conflicts.append({'kind':'SAME_SYMBOL_CONFLICT','symbol':symbol,
                    'full_positions':[positions[0],position],
                    'source_positions':[positions[0]-h,position-h],'characters':[letter,other]})
                break
    if conflicts:
        return min(conflicts,key=lambda item:item['full_positions'][1]),None
    return None,mapping


def audit_local(corpus,pool,h,stored):
    candidate_lists=[]
    for name in NAMES:
        records,viable=[],[]
        for key in sorted(pool):
            reason,mapping=local_record(corpus[name],pool[key],h)
            if reason:
                records.append({'key':key,'rejection':reason})
            else:
                records.append({'key':key,'prefix_map':sorted([symbol,letter] for symbol,letter in mapping.items())})
                viable.append((key,mapping))
        assert records==stored['local_candidates'][name]
        assert len(viable)==stored['candidate_counts'][name]
        candidate_lists.append(viable)
    # In this observed source test every local panel has no viable candidate.
    assert all(not candidates for candidates in candidate_lists)
    assert stored['nodes']==0 and stored['status']=='EXACT_NO_SOURCE_ASSIGNMENT'
    assert 'key' not in stored and 'suffix_evaluation' not in stored


def regenerate(lengths,seed):
    rng=random.Random(seed)
    mapping=[chr(97+rng.randrange(26)) for _ in range(83)]
    for attempt in range(1,101):
        raw={}
        for name in NAMES:
            seq=[]
            for _ in range(lengths[name]):
                allowed=[symbol for symbol in range(83) if not seq or symbol!=seq[-1]]
                seq.append(rng.choice(allowed))
            raw[name]=seq
        observed=set()
        for name in NAMES:
            observed.update(raw[name][1:2*len(raw[name])//3])
        if observed==set(range(83)):
            break
    else:
        raise AssertionError('synthetic prefix coverage limit')
    pools={}
    for h in (0,1):
        fields={}
        for name in NAMES:
            fields['zz_true_'+name]=''.join(mapping[symbol] for symbol in raw[name][h:])
            for noise in range(2):
                fields[f'00_noise_{name}_{noise}']=''.join(chr(97+rng.randrange(26)) for _ in raw[name][h:])
        pools[h]=fields
    return raw,mapping,pools,attempt


def exhaustive_prefix_assignment(corpus,pool,h):
    choices=[]
    for name in NAMES:
        retained=[]
        for key in sorted(pool):
            reason,mapping=local_record(corpus[name],pool[key],h)
            if reason is None:
                retained.append((key,mapping))
        choices.append(retained)
    assert __import__('math').prod(map(len,choices))<=1000000, 'audit oracle not intended for a large ambiguous fixture'
    for combination in itertools.product(*choices):
        required=defaultdict(set)
        for _,mapping in combination:
            for symbol,letter in mapping.items():
                required[symbol].add(letter)
        if all(len(values)==1 for values in required.values()):
            return {'mapping':[next(iter(required[i])) if required[i] else None for i in range(83)],
                    'assignment':{name:entry[0] for name,entry in zip(NAMES,combination)},'header_policy':h}
    return None


def raw_control(corpus,seed):
    rng=random.Random(seed)
    frozen=set(corpus['E1'][1:25])|{66,5}
    movable=sorted(set(range(83))-frozen)
    result={}
    for name in NAMES:
        rename=dict(zip(movable,rng.sample(movable,len(movable))))
        result[name]=[rename.get(value,value) for value in corpus[name]]
    return result


def main():
    path=ROOT/'results/book_source.json'
    report=json.loads(path.read_text(encoding='utf-8'))
    assert report['seed']==2026102715 and report['status']=='FINISHED; INDEPENDENT AUDIT PENDING'
    for relative,expected in report['hashes'].items():
        assert sha(ROOT/relative)==expected,relative
    receipt=report['source_receipt']
    raw_bytes=(HERE/'resources/common.csv').read_bytes()
    assert len(raw_bytes)==1391047
    assert hashlib.sha1(b'blob '+str(len(raw_bytes)).encode()+b'\0'+raw_bytes).hexdigest()==receipt['git_blob_sha1']=='538ab36fc2304fd1f9040406acff17c40f30b062'
    assert receipt['commit']=='7b6eca945caa3f2fad7f759142cdd44033d80e5b'
    fields,metadata=read_source()
    assert metadata==report['source_fields'] and len(fields)==report['candidate_field_count']==63
    data=json.loads((ROOT/'data/corpus.json').read_text())
    assert data['schema']=='eyes-full-ciphertext-v1'
    corpus=data['full']
    lengths={name:len(corpus[name]) for name in NAMES}
    assert list(lengths.values())==[99,103,118,102,137,124,119,120,114] and sum(lengths.values())==1036
    assert len(report['recovery_gates'])==48
    records=iter(report['recovery_gates'])
    for index in range(8):
        raw,mapping,pools,attempts=regenerate(lengths,report['seed']+100+index)
        for mode in MODES:
            for h in (0,1):
                stored=next(records)
                assert stored['plant']==index and stored['seed']==report['seed']+100+index
                assert stored['mode']==mode and stored['h']==h and stored['passed'] is True
                assert stored['raw_sha256']==digest(raw) and stored['planted_map_sha256']==digest(mapping)
                assert stored['carrier_attempts']==attempts
                pool={key:normalize(value,mode) for key,value in pools[h].items()}
                assert digest(pool)==stored['source_pool_sha256']
                selected=exhaustive_prefix_assignment(raw,pool,h)
                assert selected is not None and selected['mapping']==mapping
                assert selected['assignment']=={name:'zz_true_'+name for name in NAMES}
                assert digest(selected)==stored['frozen_key_sha256']
                matches=0
                for name in NAMES:
                    text=pool[selected['assignment'][name]]
                    for position in range(2*len(raw[name])//3,len(raw[name])):
                        assert mapping[raw[name][position]]==text[position-h]
                        matches+=1
                assert stored['suffix_counts']=={'correct':matches,'wrong':0,'unknown':0} and matches==348
    raw,mapping,_,_=regenerate(lengths,report['seed']+100)
    assert len(report['negative_gates'])==4
    for stored in report['negative_gates']:
        h=stored['h']
        if stored['kind']=='wrong_length':
            pool={'short':'a'}
        else:
            assert stored['kind']=='inconsistent_repeats'
            pool={}
            for name in NAMES:
                chars=[mapping[value] for value in raw[name][h:]]
                seen=set()
                for position in range(h,2*len(raw[name])//3):
                    value=raw[name][position]
                    if value in seen:
                        at=position-h
                        chars[at]='a' if chars[at]!='a' else 'b'
                        break
                    seen.add(value)
                pool['bad_'+name]=''.join(chars)
        assert digest(pool)==stored['pool_sha256']
        assert exhaustive_prefix_assignment(raw,pool,h) is None
        assert stored['status']=='EXACT_NO_SOURCE_ASSIGNMENT'
    assert set(report['hypotheses'])=={f'{mode}_h{h}' for mode in MODES for h in (0,1)}
    for mode in MODES:
        pool={key:normalize(text,mode) for key,text in fields.items()}
        for h in (0,1):
            item=report['hypotheses'][f'{mode}_h{h}']
            assert item['mode']==mode and item['h']==h and item['normalized_pool_sha256']==digest(pool)
            assert item['source_lengths']=={key:len(text) for key,text in pool.items()}
            audit_local(corpus,pool,h,item['real'])
            assert len(item['controls'])==8
            for index,stored in enumerate(item['controls']):
                raw=raw_control(corpus,report['seed']+400+index)
                assert stored['index']==index and digest(raw)==stored['raw_sha256']
                audit_local(raw,pool,h,stored)
            print(mode,h,'all full-field length/prefix contradictions independently verified',flush=True)
    audit={'schema':'eyes-book-source-independent-audit-v1','report_sha256':sha(path),
        'checker_sha256':sha(Path(__file__)),'candidate_source_fields':63,'hypotheses':6,
        'mechanical_plant_mode_cases':48,'verified_frozen_synthetic_suffix_characters':48*348,
        'negative_cases':4,'raw_controls_per_hypothesis':8,
        'result':'EXACT_NO_SOURCE_ASSIGNMENT_FOR_ALL_SIX_FIXED_HYPOTHESES',
        'scope':'Whole selected English fields/static map only; no general language/cipher exclusion or solution.'}
    output=ROOT/'results/book_source_audit.json'
    output.write_text(json.dumps(audit,indent=2)+'\n',encoding='utf-8')
    print('PASS:all source filters/normalizers/conflicts,48mechanical cases and8matched controls per hypothesis')
    print('Audit SHA256:',sha(output))


if __name__=='__main__':
    main()
