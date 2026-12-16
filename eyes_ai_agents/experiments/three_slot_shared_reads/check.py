import hashlib
import json
import re
import sys
from pathlib import Path


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
PRIOR=BASE/'three_slot_common_opening'
sys.path.insert(0,str(PRIOR))
from audit import encode, load, read, transports


def sha(body):
    return hashlib.sha256(body).hexdigest()


def inspect(rows,root,chart,runs):
    moves=transports(chart)
    result={}
    for lo,hi in runs:
        assert rows[0][lo:hi]==rows[1][lo:hi]
        a,b=[read(row[:lo],root,moves)[1] for row in rows[:2]]
        c,d=[read(row[:hi],root,moves)[1] for row in rows[:2]]
        before={x for x,y in zip(a,b) if x==y}
        after={x for x,y in zip(c,d) if x==y}
        assert before==after
        required=set(rows[0][lo:hi])
        assert required<=before
        result[lo+1]=dict(agreeing_slots=len(before),necessary_card_labels=sorted(required))
    result[29]['both_decks_distinct']=result[29]['agreeing_slots']<83
    assert result[29]['both_decks_distinct']
    return result


def main():
    result,result_hash=load(HERE/'result.json')
    corpus,corpus_hash=load(HERE.parents[1]/'data/corpus.json')
    prior,_=load(PRIOR/'result.json')
    assert corpus_hash==prior['corpus_sha256']==result['corpus_sha256']
    for category in ('inputs','source'):
        for rel,expected in result[category].items():
            assert sha((BASE/rel).read_bytes())==expected
    assert sum(map(len,corpus['full'].values()))==1036
    eyes=[corpus['full'][k][1:] for k in ('E1','W1','E2')]
    chart=prior['chart']
    moves=transports(chart)
    plant=result['plant']
    assert sorted(plant['deck'])==list(range(83))
    assert sha(bytes(plant['deck']))==plant['deck_sha256']
    assert [encode(w,plant['deck'],moves) for w in plant['words']]==plant['rows']
    assert list(map(len,plant['rows']))==list(map(len,eyes))
    assert all(word[:24]==result['opening'] for word in plant['words'])
    assert len({row[24] for row in plant['rows']})==len({row[24] for row in eyes})==3
    assert [a==b for a,b in zip(plant['rows'][0][:56],plant['rows'][1][:56])]==[
        a==b for a,b in zip(eyes[0][:56],eyes[1][:56])]
    runs=[(a-1,b-1) for a,b in result['raw_tied_runs']]
    assert runs==[(28,32),(36,49)]
    assert all(plant['words'][0][lo:hi]==plant['words'][1][lo:hi] for lo,hi in runs)
    inspected={'known_plant':inspect(plant['rows'],plant['deck'],chart,runs)}
    datasets=dict(eyes=eyes,plant=plant['rows'])
    starts={}
    for case in result['cases']:
        label=case['label']
        data=datasets[case['kind']]
        sample=[row[:case['depth']] for row in data]
        assert sha(json.dumps(sample).encode())==case['prefix_sha256']
        log=(HERE/(label+'.log')).read_bytes()
        assert sha(log)==case['log_sha256']
        report=log.decode().replace('\r\n','\n')
        for field in ('status','branches','conflicts'):
            assert re.search(rf'(?m)^{field}: {case[field]}$',report)
        match=re.search(r'Starting search at ([\d.]+)s with 16 workers',report)
        starts[label]=float(match[1]) if match else None
        if 'deck' not in case:
            continue
        words=case['heads']
        root=case['deck']
        assert sorted(root)==list(range(83)) and sha(bytes(root))==case['deck_sha256']
        assert [encode(w,root,moves) for w in words]==sample
        assert all(w[:24]==result['opening'] for w in words)
        assert all(words[0][lo:hi]==words[1][lo:hi] for lo,hi in runs)
        lengths=[len(read(row,root,moves)[0]) for row in data]
        assert [n+1 if n<len(row) else None for n,row in zip(lengths,data)]==case['first_unreadable_raw']
        checked=inspect(data,root,chart,runs)
        assert {str(k):v['agreeing_slots'] for k,v in checked.items()}==case['pre_run_agreeing_slots']
        divergent={}
        for lo,hi in ((25,29),(33,37)):
            divergent[f'{lo}:{hi}']=[p for p in range(lo,hi) if words[0][p-1]!=words[1][p-1]]
        inspected[label]=dict(cut=checked,lengths=lengths,different_ops_in_divergent_blocks=divergent)
    audit=dict(result_sha256=result_hash,corpus_sha256=corpus_hash,starts=starts,cases=inspected)
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(audit))


if __name__=='__main__':
    main()
