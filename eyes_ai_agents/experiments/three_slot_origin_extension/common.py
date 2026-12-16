import json
import sys
from pathlib import Path

from extend import CORPUS, HERE, LAYER, NAMES, PRIOR, sha

sys.path.insert(0,str(LAYER))
from run_layers import check_witness, propagate
from audit import encode, read, transports
from locked import solve_centre


def main():
    raw = CORPUS.read_bytes()
    full = json.loads(raw)['full']
    assert sum(map(len,full.values()))==1036
    source_paths = [PRIOR/'result.json',PRIOR/'marked.json',LAYER/'result.json',HERE/'result.json']
    source = {str(path.relative_to(HERE.parent)):path.read_bytes() for path in source_paths}
    prior,marked,earlier,direct = [json.loads(v) for v in source.values()]
    assert all(r['corpus_sha256']==sha(raw) for r in (prior,marked,earlier,direct))
    chart = prior['chart']
    moves = transports(chart)
    target = [full[name][1:] for name in NAMES]
    known = prior['plant']
    control = [encode(w,known['deck'],moves) for w in known['heads']]
    dataset = {'plant':control,'eyes':target}
    records = dict(corpus_sha256=sha(raw),chart_sha256=sha(bytes(chart)),
                   inputs={path:sha(v) for path,v in source.items()},
                   code={p.name:sha(p.read_bytes()) for p in
                         (Path(__file__),HERE/'locked.py',LAYER/'run_layers.py')},cases=[])
    fit = {case['kind']:case for case in earlier['exact'] if case['depth']==48}
    propagation = {}
    for kind,rows in dataset.items():
        domains,actors,history = propagate(rows,chart)
        assert history==earlier['propagation'][kind]['history']
        if kind=='plant':
            check_witness(rows,chart,known['deck'],domains,actors)
        propagation[kind] = (domains,actors)

    def solve(kind,pin,depth,budget,hint):
        rows = dataset[kind]
        words = fit[kind]['heads']
        opening = words[0][:pin]
        assert all(w[:pin]==opening for w in words)
        sample = [row[:depth] for row in rows]
        label = f'{kind}_{depth}_share{pin}'
        domains,actors = propagation[kind]
        case = solve_centre(sample,chart,24,budget,16,HERE/(label+'.log'),hint,
                            support=marked['cases'][kind],domains=domains,actors=actors,opening=opening)
        case.update(label=label,kind=kind,depth=depth,budget=budget,fixed_shared=opening,
                    prefix_sha256=sha(json.dumps(sample).encode()))
        if 'deck' in case:
            assert [encode(w,case['deck'],moves) for w in case['heads']]==sample
            assert all(w[:pin]==opening for w in case['heads'])
            lengths = [len(read(row,case['deck'],moves)[0]) for row in rows]
            case['first_unreadable_raw']=[n+1 if n<len(row) else None for n,row in zip(lengths,rows)]
            case['deck_sha256']=sha(bytes(case['deck']))
        records['cases'].append(case)
        dest=HERE/'common.json'
        tmp=dest.with_suffix('.tmp')
        tmp.write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8')
        tmp.replace(dest)
        print(label,case['status'],case['seconds'],case.get('first_unreadable_raw'),flush=True)
        return case.get('deck')

    for pin in (24,12):
        hints = {}
        for kind in dataset:
            hints[kind]=solve(kind,pin,52,40,fit[kind]['deck'])
            if hints[kind] is None:
                break
        if all(hints.get(kind) is not None for kind in dataset):
            for kind in dataset:
                if solve(kind,pin,56,55,hints[kind]) is None:
                    break
            return


if __name__=='__main__':
    main()
