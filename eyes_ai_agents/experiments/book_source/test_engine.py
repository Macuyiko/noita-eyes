"""Exhaustive tiny joins and leakage/normalization checks before source fitting."""
import csv
import io
import itertools
import random
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.book_source import run as engine


def brute(corpus,fields,h):
    candidates=[[key for key in sorted(fields) if len(fields[key])==len(corpus[name])-h] for name in engine.NAMES]
    for keys in itertools.product(*candidates):
        mapping={}
        valid=True
        for name,key in zip(engine.NAMES,keys):
            for position in range(h,2*len(corpus[name])//3):
                symbol,letter=corpus[name][position],fields[key][position-h]
                if symbol in mapping and mapping[symbol]!=letter:
                    valid=False
                    break
                mapping[symbol]=letter
            if not valid:
                break
        if valid:
            return {'mapping':[mapping.get(i) for i in range(83)],'assignment':dict(zip(engine.NAMES,keys)),
                    'header_policy':h}
    return None


def main():
    raw='<b>A</b> &amp; B\\nÄ 7,\nC'
    assert engine.normalize(raw,'letters')=='abc'
    assert engine.normalize(raw,'space')=='a b c'
    assert engine.normalize(raw,'printable')=='a & b ä 7, c'
    assert engine.normalize('A\u030a','printable')=='å'
    csv_text='key,en\n"book,quoted","One\nTwo,three"\n'
    assert list(csv.reader(io.StringIO(csv_text,newline='')))==[['key','en'],['book,quoted','One\nTwo,three']]
    rng=random.Random(2026102715)
    for case in range(16):
        corpus={name:[rng.randrange(5) for _ in range(6+i)] for i,name in enumerate(engine.NAMES)}
        true_map=[rng.choice('abc') for _ in range(5)]
        for h in (0,1):
            fields={}
            for name in engine.NAMES:
                length=len(corpus[name])-h
                fields['a_'+name]=''.join(rng.choice('abc') for _ in range(length))
                fields['z_'+name]=(''.join(true_map[x] for x in corpus[name][h:]) if case<8 else
                                    ''.join(rng.choice('abc') for _ in range(length)))
            expected=brute(corpus,fields,h)
            actual=engine.solve(corpus,fields,h)
            assert (expected is None)==(actual['status']=='EXACT_NO_SOURCE_ASSIGNMENT')
            if expected is not None:
                assert actual['key']==expected
    lengths=dict(zip(engine.NAMES,[99,103,118,102,137,124,119,120,114]))
    corpus,mapping,pools,_=engine.synthetic(lengths,2026102815)
    for h in (0,1):
        fields={key:value for key,value in pools[h].items() if key.startswith('zz_true_')}
        before=engine.solve(corpus,fields,h)
        assert before['status']=='FROZEN_PREFIX_WITNESS' and before['key']['mapping']==mapping
        changed={}
        for name in engine.NAMES:
            key='zz_true_'+name
            text=list(fields[key])
            position=2*len(corpus[name])//3-h
            text[position]='a' if text[position]!='a' else 'b'
            changed[key]=''.join(text)
        after=engine.solve(corpus,changed,h)
        assert after['key']==before['key'] and after['key_sha256']==before['key_sha256']
        evaluated=engine.evaluate(after,corpus,changed)
        assert evaluated['suffix_counts']['wrong']==9
        assert not evaluated['all_suffix_characters_match']
        limited=engine.solve(corpus,fields,h,node_limit=0)
        assert limited['status']=='UNKNOWN_JOIN_BUDGET'
    # Correctly retain UNKNOWN map entries, rather than filling from source suffix.
    corpus={name:([0,1]*10)[:4+i]+[2,3] for i,name in enumerate(engine.NAMES)}
    fields={name:''.join('abcd'[x] for x in corpus[name]) for name in engine.NAMES}
    frozen=engine.solve(corpus,fields,0)
    assert frozen['key']['mapping'][2] is None and frozen['key']['mapping'][3] is None
    evaluated=engine.evaluate(frozen,corpus,fields)
    assert evaluated['suffix_counts']['unknown']==18 and evaluated['suffix_counts']['wrong']==0
    print('PASS:32tiny exhaustive joins, noninjective maps, CSV/UTF8/normalization, length/UNKNOWN handling, suffix-leakage invariance')


if __name__=='__main__':
    main()
