import json
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
PRIOR=BASE/'three_slot_common_opening'
SHARED=BASE/'three_slot_shared_reads'
CONTINUOUS=BASE/'three_slot_continuous_reads'
CORPUS=HERE.parents[1]/'data/corpus.json'
sys.path.insert(0,str(PRIOR))
from audit import digest, encode, read, transports
from exact_gap import solve_centre


RUNS=((28,32),(36,49))
GAP=tuple(range(32,36))


def main():
    raw=CORPUS.read_bytes()
    full=json.loads(raw)['full']
    assert sum(map(len,full.values()))==1036
    paths=(PRIOR/'result.json',SHARED/'result.json',CONTINUOUS/'result.json',CONTINUOUS/'third.json')
    assets={p.relative_to(BASE).as_posix():p.read_bytes() for p in paths}
    prior,shared,continuous,third=map(json.loads,assets.values())
    assert all(r['corpus_sha256']==digest(raw) for r in (prior,shared,continuous,third))
    assert next(c for c in third['cases'] if c['label']=='third_52')['status']=='INFEASIBLE'
    opening=shared['opening']
    assert opening==continuous['opening']
    chart=prior['chart']
    moves=transports(chart)
    eyes=[full[name][1:] for name in ('E1','W1','E2')]
    datasets=dict(plant=continuous['plant']['rows'],eyes=eyes)
    known={
        'plant':next(c for c in continuous['cases'] if c['label']=='plant_52'),
        'eyes':next(c for c in shared['cases'] if c['label']=='eyes_52'),
    }
    out=dict(corpus_sha256=digest(raw),chart_sha256=digest(bytes(chart)),
             source={p.name:digest(p.read_bytes()) for p in (Path(__file__),HERE/'exact_gap.py')},
             inputs={path:digest(body) for path,body in assets.items()},opening=opening,cases=[])
    for kind,rows in datasets.items():
        sample=[row[:52] for row in rows]
        hint,words=known[kind]['deck'],known[kind]['heads']
        assert [encode(w,hint,moves) for w in words]==sample
        assert all(w[:24]==opening for w in words)
        assert all(words[0][lo:hi]==words[1][lo:hi] for lo,hi in RUNS)
        hint_flags=[t+1 for t in GAP if words[0][t]==words[1][t]]
        bounds=(0,4) if kind=='plant' else (1,3)
        assert len(hint_flags)==(4 if kind=='plant' else 1)
        seconds=30 if kind=='plant' else 150
        case=solve_centre(sample,chart,24,seconds,16,HERE/(kind+'.log'),hint,
                          opening=opening,runs=RUNS,gap=GAP,objective_range=bounds)
        case.update(kind=kind,initial_shared_raw=hint_flags,budget=seconds,
                    objective_range=list(bounds),prefix_sha256=digest(json.dumps(sample).encode()))
        if 'deck' in case:
            key,words=case['deck'],case['heads']
            actual=[t+1 for t in GAP if words[0][t]==words[1][t]]
            assert len(actual)==case['objective'] and actual==case['shared_gap_raw']
            assert [encode(w,key,moves) for w in words]==sample
            assert all(words[0][lo:hi]==words[1][lo:hi] for lo,hi in RUNS)
            case['deck_sha256']=digest(bytes(key))
            case['body_replay_lengths']=[len(read(row,key,moves)[0]) for row in rows]
        out['cases'].append(case)
        (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
        print(kind,case['status'],case.get('objective'),case['objective_upper_bound'],
              case.get('shared_gap_raw'),case['seconds'],flush=True)
        if kind=='plant' and case.get('objective')!=4:
            return


if __name__=='__main__':
    main()
