"""Whole-field source recovery with exact static-map prefix constraints."""
import csv
import hashlib
import html
import io
import json
import random
import re
import time
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAMES = ('E1','W1','E2','W2','E3','W3','E4','W4','E5')
MODES = ('letters','space','printable')
SEED = 2026102715


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def normalize(text, mode):
    text = html.unescape(unicodedata.normalize('NFC',text).lower())
    for escaped, actual in ((r'\n','\n'),(r'\r','\r'),(r'\t','\t')):
        text = text.replace(escaped,actual)
    text = re.sub(r'<[^>]*>','',text)
    if mode=='letters':
        return ''.join(c for c in text if 'a'<=c<='z')
    if mode=='space':
        return ' '.join(''.join(c if 'a'<=c<='z' else ' ' for c in text).split())
    assert mode=='printable'
    return ' '.join(text.split())


def read_fields():
    path=HERE/'resources/common.csv'
    receipt=json.loads((HERE/'resources/receipt.json').read_text())
    assert sha(path)==receipt['sha256']
    reader=csv.reader(io.StringIO(path.read_text(encoding='utf-8-sig'),newline=''))
    header=next(reader)
    assert header.count('en')==1, 'UNKNOWN_SOURCE_SCHEMA: missing/ambiguous explicit en column'
    column=header.index('en')
    fields={}
    for row_index,row in enumerate(reader,2):
        if not row:
            continue
        key=row[0]
        if 'book' in key.lower() or 'tablet' in key.lower():
            assert key not in fields, 'duplicate source key would need explicit provenance handling'
            assert len(row)>column
            fields[key]={'text':row[column],'csv_record':row_index}
    return fields,receipt


def local_candidate(sequence,text,h):
    n=len(sequence)
    if len(text)!=n-h:
        return None,{'kind':'LENGTH','expected':n-h,'actual':len(text)}
    mapping,positions={},{}
    for full_position in range(h,2*n//3):
        symbol,letter=sequence[full_position],text[full_position-h]
        if symbol in mapping and mapping[symbol]!=letter:
            return None,{'kind':'SAME_SYMBOL_CONFLICT','symbol':symbol,
                         'full_positions':[positions[symbol],full_position],
                         'source_positions':[positions[symbol]-h,full_position-h],
                         'characters':[mapping[symbol],letter]}
        mapping[symbol]=letter
        positions.setdefault(symbol,full_position)
    return mapping,None


def solve(corpus,fields,h,node_limit=1000000,seconds_limit=60):
    started=time.monotonic()
    local,candidates={},{}
    for name in NAMES:
        records,accepted=[],[]
        for key in sorted(fields):
            mapping,rejection=local_candidate(corpus[name],fields[key],h)
            if mapping is None:
                records.append({'key':key,'rejection':rejection})
            else:
                pairs=sorted([symbol,letter] for symbol,letter in mapping.items())
                records.append({'key':key,'prefix_map':pairs})
                accepted.append((key,mapping))
        local[name]=records
        candidates[name]=accepted
    result={'local_candidates':local,'candidate_counts':{name:len(candidates[name]) for name in NAMES},
            'nodes':0,'header_policy':h,'selection':'first lexicographic prefix-compatible source assignment'}
    if any(not candidates[name] for name in NAMES):
        result.update(status='EXACT_NO_SOURCE_ASSIGNMENT',reason='At least one panel has no full-length prefix-compatible source field.')
        return result
    assignment={}
    class Budget(Exception):
        pass

    def join(index,mapping):
        if index==len(NAMES):
            return mapping.copy(),assignment.copy()
        name=NAMES[index]
        for key,partial in candidates[name]:
            result['nodes']+=1
            if result['nodes']>node_limit or time.monotonic()-started>seconds_limit:
                raise Budget()
            if all(symbol not in mapping or mapping[symbol]==letter for symbol,letter in partial.items()):
                combined=dict(mapping)
                combined.update(partial)
                assignment[name]=key
                found=join(index+1,combined)
                if found is not None:
                    return found
        return None
    try:
        found=join(0,{})
    except Budget:
        result.update(status='UNKNOWN_JOIN_BUDGET',reason='Frozen candidate-join node/time limit reached.')
        return result
    if found is None:
        result.update(status='EXACT_NO_SOURCE_ASSIGNMENT',reason='All prefix candidate joins inconsistent.')
        return result
    mapping,assignment=found
    key={'mapping':[mapping.get(symbol) for symbol in range(83)],'assignment':assignment,'header_policy':h}
    result.update(status='FROZEN_PREFIX_WITNESS',key=key,key_sha256=digest(key))
    return result


def evaluate(frozen,corpus,fields):
    if frozen['status']!='FROZEN_PREFIX_WITNESS':
        return frozen
    result=dict(frozen)
    key=frozen['key']
    h=key['header_policy']
    correct=wrong=unknown=0
    evaluation={}
    for name in NAMES:
        row=corpus[name]
        text=fields[key['assignment'][name]]
        assert len(text)==len(row)-h
        details=[]
        for full_position in range(2*len(row)//3,len(row)):
            predicted=key['mapping'][row[full_position]]
            expected=text[full_position-h]
            status='UNKNOWN' if predicted is None else 'MATCH' if predicted==expected else 'WRONG'
            correct+=status=='MATCH'
            wrong+=status=='WRONG'
            unknown+=status=='UNKNOWN'
            details.append({'full_position':full_position,'source_position':full_position-h,
                            'predicted':predicted,'expected':expected,'status':status})
        evaluation[name]={'source_key':key['assignment'][name], 'source_sha256':digest(text),
                          'frozen_text':''.join(key['mapping'][symbol] or '?' for symbol in row[h:]),
                          'source_text':text,'suffix':details}
    result.update(suffix_evaluation=evaluation,suffix_counts={'correct':correct,'wrong':wrong,'unknown':unknown},
                  all_suffix_characters_match=wrong==unknown==0,
                  complete_corpus_claim_permitted=False)
    return result


def raw_control(corpus,seed):
    rng=random.Random(seed)
    fixed=set(corpus['E1'][1:25])|{66,5}
    movable=[i for i in range(83) if i not in fixed]
    result={}
    for name in NAMES:
        mapping=list(range(83))
        for old,new in zip(movable,rng.sample(movable,len(movable))):
            mapping[old]=new
        result[name]=[mapping[x] for x in corpus[name]]
    return result


def synthetic(lengths,seed):
    rng=random.Random(seed)
    mapping=[chr(97+rng.randrange(26)) for _ in range(83)]
    for attempt in range(1,101):
        raw={}
        for name in NAMES:
            output=[]
            for _ in range(lengths[name]):
                output.append(rng.choice([x for x in range(83) if not output or x!=output[-1]]))
            raw[name]=output
        if {x for name in NAMES for x in raw[name][1:2*len(raw[name])//3]}==set(range(83)):
            break
    else:
        raise RuntimeError('mechanics plant prefix coverage failed after100 draws')
    pools={}
    for h in (0,1):
        fields={}
        for name in NAMES:
            fields['zz_true_'+name]=''.join(mapping[x] for x in raw[name][h:])
            for i in range(2):
                fields[f'00_noise_{name}_{i}']=''.join(chr(97+rng.randrange(26)) for _ in raw[name][h:])
        pools[h]=fields
    return raw,mapping,pools,attempt


def recovery_gates(lengths):
    records=[]
    for index in range(8):
        raw,mapping,pools,attempt=synthetic(lengths,SEED+100+index)
        for mode in MODES:
            for h in (0,1):
                fields={key:normalize(text,mode) for key,text in pools[h].items()}
                fitted=evaluate(solve(raw,fields,h),raw,fields)
                passed=(fitted['status']=='FROZEN_PREFIX_WITNESS' and
                        fitted['key']['mapping']==mapping and fitted['all_suffix_characters_match'] and
                        fitted['key']['assignment']=={name:'zz_true_'+name for name in NAMES} and
                        fitted['suffix_counts']['correct']==348)
                assert passed
                records.append({'plant':index,'seed':SEED+100+index,'mode':mode,'h':h,'passed':passed,
                    'raw_sha256':digest(raw),'planted_map_sha256':digest(mapping),
                    'source_pool_sha256':digest(fields),'carrier_attempts':attempt,
                    'frozen_key_sha256':fitted['key_sha256'],'suffix_counts':fitted['suffix_counts']})
    # Explicit negative pools; no text/seed is replaced to obtain a gate pass.
    raw,mapping,_,_=synthetic(lengths,SEED+100)
    negatives=[]
    for h in (0,1):
        inconsistent={}
        for name in NAMES:
            text=list(''.join(mapping[x] for x in raw[name][h:]))
            seen={}
            for position in range(h,2*len(raw[name])//3):
                symbol=raw[name][position]
                if symbol in seen:
                    at=position-h
                    text[at]='a' if text[at]!='a' else 'b'
                    break
                seen[symbol]=position
            else:
                raise AssertionError('negative generation needs a prefix repetition')
            inconsistent['bad_'+name]=''.join(text)
        for label,fields in (('wrong_length',{'short':'a'}),('inconsistent_repeats',inconsistent)):
            result=solve(raw,fields,h)
            assert result['status']=='EXACT_NO_SOURCE_ASSIGNMENT'
            negatives.append({'h':h,'kind':label,'status':result['status'],'pool_sha256':digest(fields)})
    return records,negatives


def main():
    data=json.loads((ROOT/'data/corpus.json').read_text())
    assert data['schema']=='eyes-full-ciphertext-v1'
    corpus=data['full']
    lengths={name:len(corpus[name]) for name in NAMES}
    assert list(lengths.values())==[99,103,118,102,137,124,119,120,114]
    assert sum(lengths.values())==1036
    fields,receipt=read_fields()
    recoveries,negatives=recovery_gates(lengths)
    report={'schema':'eyes-whole-book-static-map-v1','seed':SEED,
        'coordinates':'corpus zero-based, header-inclusive, half-open; source index=full_position-h',
        'hashes':{str(path.relative_to(ROOT)).replace('\\','/'):sha(path) for path in (
            ROOT/'data/corpus.json',HERE/'PROTOCOL.md',Path(__file__),HERE/'prepare.py',HERE/'test_engine.py',
            HERE/'resources/common.csv',HERE/'resources/receipt.json')},
        'source_receipt':receipt,'candidate_field_count':len(fields),
        'source_fields':{key:{'csv_record':info['csv_record'],'raw_field_sha256':digest(info['text'])} for key,info in fields.items()},
        'recovery_gates':recoveries,'negative_gates':negatives,'hypotheses':{},
        'limitations':['Whole selected English fields only; no substrings/concatenation/other texts or locales.',
            'h1body-only cannot solve the full1036symbols without independently recovering header roles.',
            'Static map is a hypothesis; exact source rejection is not a general cipher/language exclusion.',
            'Previously inspected target; retrospective frozen suffix checks, not a historical holdout.',
            'Local candidate rejection patterns are invariant under label renaming; nulls test global joins only.']}
    for mode in MODES:
        pool={key:normalize(info['text'],mode) for key,info in fields.items()}
        for h in (0,1):
            label=f'{mode}_h{h}'
            actual=evaluate(solve(corpus,pool,h),corpus,pool)
            controls=[]
            for index in range(8):
                raw=raw_control(corpus,SEED+400+index)
                result=evaluate(solve(raw,pool,h),raw,pool)
                controls.append(dict(result,index=index,raw_sha256=digest(raw)))
            report['hypotheses'][label]={'mode':mode,'h':h,'normalized_pool_sha256':digest(pool),
                'source_lengths':{key:len(text) for key,text in pool.items()},'real':actual,'controls':controls}
            print(label,actual['status'],actual['candidate_counts'],flush=True)
    report['status']='FINISHED; INDEPENDENT AUDIT PENDING'
    output=ROOT/'results/book_source.json'
    output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print('Report SHA256:',sha(output))


if __name__=='__main__':
    main()
