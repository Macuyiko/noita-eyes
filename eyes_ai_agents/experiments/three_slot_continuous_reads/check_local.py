import json
import re
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
CORPUS=HERE.parents[1]/'data/corpus.json'
sys.path.insert(0,str(BASE/'three_slot_common_opening'))
from audit import digest, encode, load, read, transports


def main():
    corpus,corpus_hash=load(CORPUS)
    original,original_hash=load(HERE/'result.json')
    root_model,root_model_hash=load(BASE/'three_slot_common_opening'/'result.json')
    local,local_hash=load(HERE/'local.json')
    isolate,isolate_hash=load(HERE/'isolate.json')
    third,third_hash=load(HERE/'third.json')
    assert all(x['corpus_sha256']==corpus_hash for x in (original,root_model,local,isolate,third))
    assert all(x['parent_sha256']==original_hash for x in (local,isolate,third))
    assert local['prior_sha256']==root_model_hash
    assert isolate['local_sha256']==local_hash and third['isolate_sha256']==isolate_hash
    for rec,filename,field in ((local,'local.py','source_sha256'),(isolate,'isolate.py','code_sha256'),
                               (third,'third.py','code_sha256')):
        assert rec[field]==digest((HERE/filename).read_bytes())
    chart=root_model['chart']
    moves=transports(chart)
    rows=dict(plant=original['plant']['rows'],
              eyes=[corpus['full'][k][1:] for k in ('E1','W1','E2')])
    opening=original['opening']
    starts={}
    for case in local['cases']+isolate['cases']+third['cases']:
        label=case['label']
        raw_log=(HERE/(label+'.log')).read_bytes()
        assert digest(raw_log)==case['log_sha256']
        log=raw_log.decode().replace('\r\n','\n')
        for key in ('status','branches','conflicts'):
            assert re.search(rf'(?m)^{key}: {case[key]}$',log)
        start=re.search(r'Starting search at ([\d.]+)s with 16 workers',log)
        starts[label]=float(start[1]) if start else None
    checked={}
    for c in local['cases']:
        kind=c['label'].split('_')[1]
        data=rows[kind][:2]
        pairs=sorted(set(zip(data[0][28:49],data[1][28:49])))
        assert [tuple(ab) for ab in c['pairs']]==pairs
        if 'deck' in c:
            words=c['words']
            deck=c['deck']
            assert digest(bytes(deck))==c['deck_sha256'] and sorted(deck)==list(range(83))
            assert all(w[:24]==opening for w in words)
            assert [encode(w,deck,moves) for w in words]==[row[:28] for row in data]
            a,b=[read(r[:28],deck,moves)[1] for r in data]
            assert all(a.index(u)==b.index(v) for u,v in c['pairs'])
            checked[c['label']]=len(pairs)
    extents={}
    for c in isolate['cases']+third['cases']:
        data=rows[c['kind']][:2] if 'kind' in c else rows['eyes']
        depths=[c['depth']]*2 if 'depth' in c else c['depths']
        sample=[row[:depth] for row,depth in zip(data,depths)]
        assert digest(json.dumps(sample).encode())==c['prefix_sha256']
        if 'deck' not in c:
            continue
        deck,words=c['deck'],c['heads']
        assert digest(bytes(deck))==c['deck_sha256'] and sorted(deck)==list(range(83))
        assert all(w[:24]==opening for w in words)
        assert words[0][28:49]==words[1][28:49]
        assert [encode(w,deck,moves) for w in words]==sample
        a,b=[read(r[:28],deck,moves)[1] for r in data[:2]]
        x,y=[read(r[:49],deck,moves)[1] for r in data[:2]]
        assert dict(zip(a,b))==dict(zip(x,y))
        extent=[len(read(row,deck,moves)[0]) for row in data]
        assert extent==c['frozen_body_lengths']
        extents[c['label']]=extent
    receipt=dict(corpus_sha256=corpus_hash,original_sha256=original_hash,local_sha256=local_hash,
                 isolate_sha256=isolate_hash,third_sha256=third_hash,starts=starts,
                 local_pairs_checked=checked,replay_lengths=extents)
    (HERE/'audit_local.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(receipt))


if __name__=='__main__':
    main()
