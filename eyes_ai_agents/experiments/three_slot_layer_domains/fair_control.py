import json
from pathlib import Path

from gauge import canonical, families
from run_layers import CORPUS, HERE, NAMES, PRIOR, plant, propagate, sha
from audit import read, transports
from exact_gauge import solve_centre


def main():
    raw=CORPUS.read_bytes()
    full=json.loads(raw)['full']
    assert sum(map(len,full.values()))==1036
    earlier=(HERE/'result.json').read_bytes()
    frozen=json.loads(earlier)
    first=json.loads((PRIOR/'result.json').read_bytes())
    tables=(PRIOR/'marked.json').read_bytes()
    marked=json.loads(tables)
    assert all(d['corpus_sha256']==sha(raw) for d in (frozen,first,marked))
    chart=first['chart']
    rows=[full[name][1:] for name in NAMES]
    control,known=plant(rows,chart,1201001)
    assert known==first['plant']
    moves=transports(chart)
    groups=families(chart,moves)
    h1=next(c for c in frozen['exact'] if c['kind']=='plant' and c['depth']==48)
    hint=canonical(h1['deck'],control[0][:24],moves,groups)
    assert min(len(read(row,hint,moves)[0]) for row in control)==48
    sample=[row[:56] for row in control]
    domains,actors,_=propagate(control,chart)
    label='plant_56_gauge_hint48'
    case=solve_centre(sample,chart,24,120,16,HERE/(label+'.log'),hint,
                      support=marked['cases']['plant'],domains=domains,actors=actors,gauge=groups)
    case.update(kind='plant',depth=56,budget=120,label=label,prefix_sha256=sha(json.dumps(sample).encode()))
    if 'deck' in case:
        lens=[len(read(row,case['deck'],moves)[0]) for row in control]
        case['first_unreadable_raw']=[n+1 if n<len(row) else None for n,row in zip(lens,control)]
    out=dict(corpus_sha256=sha(raw),prior_sha256=sha(earlier),table_sha256=sha(tables),heads=groups,
             code={p.name:sha(p.read_bytes()) for p in (Path(__file__),HERE/'gauge.py',HERE/'exact_gauge.py')},
             cases=[case])
    (HERE/'fair.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print(label,case['status'],case['seconds'],case.get('first_unreadable_raw'),flush=True)


if __name__=='__main__':
    main()
