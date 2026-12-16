import json
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
PRIOR=BASE/'three_slot_common_opening'
sys.path.insert(0,str(PRIOR))
from audit import digest, encode, load, read, transports
from exact_sites import solve_centre


def main():
    corpus,corpus_hash=load(HERE.parents[1]/'data/corpus.json')
    base,base_hash=load(HERE/'result.json')
    model,model_hash=load(PRIOR/'result.json')
    assert base['corpus_sha256']==model['corpus_sha256']==corpus_hash
    assert sum(map(len,corpus['full'].values()))==1036
    chart=model['chart']
    moves=transports(chart)
    rows=[corpus['full'][n][1:] for n in ('E1','W1','E2')]
    data=[r[:52] for r in rows]
    optimum=next(c for c in base['cases'] if c['kind']=='eyes')
    assert optimum['status']=='OPTIMAL' and optimum['objective']==3
    missing=sorted(set(range(33,37))-set(optimum['shared_gap_raw']))
    assert missing==[33]
    root=optimum['deck']
    opening=base['opening']
    assert [encode(w,root,moves) for w in optimum['heads']]==data
    out=dict(corpus_sha256=corpus_hash,base_sha256=base_hash,model_sha256=model_hash,
             source={p.name:digest(p.read_bytes()) for p in (Path(__file__),HERE/'exact_sites.py')},
             data_sha256=digest(json.dumps(data).encode()),cases=[])
    for raw in range(33,37):
        t=raw-1
        runs=((28,t),(t+1,49))
        seconds=25 if raw==33 else 55
        log=HERE/f'break_{raw}.log'
        q=solve_centre(data,chart,24,seconds,16,log,root,opening=opening,runs=runs,break_at=t)
        q.update(raw_difference=raw,budget=seconds)
        if 'deck' in q:
            words,deck=q['heads'],q['deck']
            assert all(w[:24]==opening for w in words)
            assert [encode(w,deck,moves) for w in words]==data
            assert [i+1 for i in range(28,49) if words[0][i]!=words[1][i]]==[raw]
            q['deck_sha256']=digest(bytes(deck))
            q['body_replay_lengths']=[len(read(row,deck,moves)[0]) for row in rows]
        out['cases'].append(q)
        (HERE/'sites.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
        print(raw,q['status'],q['seconds'],q.get('body_replay_lengths'),flush=True)
        if raw==33 and 'deck' not in q:
            return


if __name__=='__main__':
    main()
