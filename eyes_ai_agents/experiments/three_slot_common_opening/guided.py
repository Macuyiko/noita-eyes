import json
from pathlib import Path

from centre import solve_centre
from run import CORPUS, HERE, NAMES, plant, sha, trace


def main():
    raw=CORPUS.read_bytes()
    full=json.loads(raw)['full']
    assert sum(map(len,full.values()))==1036
    filenames=['result.json','centre.json','marked.json']
    sources={name:(HERE/name).read_bytes() for name in filenames}
    first,centre,marked=[json.loads(sources[name]) for name in filenames]
    assert all(source['corpus_sha256']==sha(raw) for source in (first,centre,marked))
    assert centre['prior_sha256']==marked['prior_sha256']==sha(sources['result.json'])
    assert centre['code_sha256']==sha((HERE/'centre_baseline.py').read_bytes())
    assert marked['code_sha256']==sha((HERE/'marked.py').read_bytes())
    assert marked['cut']==24
    chart=first['chart']
    rows=[full[name][1:] for name in NAMES]
    control,known=plant(rows,chart,1201001)
    assert known==first['plant']
    hints={case['kind']:case['deck'] for case in first['cases']+centre['cases'] if 'deck' in case}
    out=dict(corpus_sha256=sha(raw),code_sha256=sha(Path(__file__).read_bytes()),
             centre_code_sha256=sha((HERE/'centre.py').read_bytes()),
             sources={name:sha(body) for name,body in sources.items()},cases=[])

    def launch(kind,dataset,depth,seconds):
        sample=[row[:depth] for row in dataset]
        label=f'guided_{kind}_{depth}'
        result=solve_centre(sample,chart,24,seconds,16,HERE/(label+'.log'),
                            hint=hints[kind],support=marked['cases'][kind])
        result.update(kind=kind,label=label,depth=depth,budget=seconds,
                      prefix_sha256=sha(json.dumps(sample).encode()))
        if 'deck' in result:
            hints[kind]=result['deck']
            lengths=list(map(len,trace(dataset,chart,result['deck'])))
            result['first_unreadable_raw']=[n+1 if n<len(row) else None for n,row in zip(lengths,dataset)]
        out['cases'].append(result)
        dest=HERE/'guided.json'
        tmp=dest.with_suffix('.tmp')
        tmp.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
        tmp.replace(dest)
        print(label,result['status'],result['seconds'],result.get('first_unreadable_raw'),flush=True)
        return 'deck' in result

    for depth,seconds in ((48,40),(56,55)):
        if not launch('plant',control,depth,seconds) or not launch('eyes',rows,depth,seconds):
            break


if __name__=='__main__':
    main()
