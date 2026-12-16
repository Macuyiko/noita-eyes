import itertools
import json
from collections import defaultdict

from run_layers import CORPUS, HERE, NAMES, PRIOR, check_witness, plant, propagate, sha
from audit import read, transports
from exact_gauge import solve_centre


def families(chart, moves):
    groups = defaultdict(list)
    for actor, attach in enumerate(chart):
        head = 2 * actor + 1
        if head not in chart and head + 1 not in chart:
            groups[attach].append(head)
    groups = [group for group in groups.values() if len(group) > 1]
    for group in groups:
        for a,b in itertools.combinations(group,2):
            swap = list(range(len(moves[0])))
            swap[a],swap[b] = b,a
            swap[a+1],swap[b+1] = b+1,a+1
            for actor,move in enumerate(moves):
                mapped_actor = (swap[2*actor+1]-1)//2
                assert all(swap[move[slot]] == moves[mapped_actor][swap[slot]] for slot in range(len(swap)))
    return groups


def canonical(root, row, moves, groups):
    word, pivot = read(row, root, moves)
    assert len(word) == len(row)
    result = list(root)
    for group in groups:
        permuted = sorted(group,key=pivot.__getitem__)
        for src,dst in zip(permuted,group):
            result[dst:dst+2] = root[src:src+2]
    _, checked = read(row, result, moves)
    assert all([checked[h] for h in group] == sorted(checked[h] for h in group) for group in groups)
    return result


def main():
    raw = CORPUS.read_bytes()
    full = json.loads(raw)['full']
    assert sum(map(len,full.values())) == 1036
    previous = (HERE/'result.json').read_bytes()
    history = json.loads(previous)
    assert history['corpus_sha256'] == sha(raw)
    if any(c['kind']=='eyes' and c['depth']==56 and 'deck' in c for c in history['exact']):
        print('56 already fit')
        return
    first = json.loads((PRIOR/'result.json').read_bytes())
    assert first['corpus_sha256'] == sha(raw)
    tables = (PRIOR/'marked.json').read_bytes()
    marks = json.loads(tables)
    assert marks['corpus_sha256'] == sha(raw)
    chart = first['chart']
    rows = [full[name][1:] for name in NAMES]
    control, known = plant(rows,chart,1201001)
    assert known == first['plant']
    moves = transports(chart)
    groups = families(chart,moves)
    assert sorted(map(len,groups)) == [2,7]
    hints = {c['kind']:c['deck'] for c in history['exact'] if 'deck' in c}
    assert set(hints) == {'plant','eyes'}
    out = dict(corpus_sha256=sha(raw),prior_sha256=sha(previous),table_sha256=sha(tables),
               code={p.name:sha(p.read_bytes()) for p in (HERE/'gauge.py',HERE/'exact_gauge.py')},
               heads=groups,cases=[])
    for name,dataset in (('plant',control),('eyes',rows)):
        domains,actors,_ = propagate(dataset,chart)
        assert domains is not None
        if name=='plant':
            root = canonical(known['deck'],dataset[0][:24],moves,groups)
            check_witness(dataset,chart,root,domains,actors)
        hint = canonical(hints[name],dataset[0][:24],moves,groups)
        assert [len(read(row,hint,moves)[0]) for row in dataset] == [
            len(read(row,hints[name],moves)[0]) for row in dataset]
        label = name+'_56_gauge'
        sample = [row[:56] for row in dataset]
        case = solve_centre(sample,chart,24,120,16,HERE/(label+'.log'),hint,support=marks['cases'][name],
                            domains=domains,actors=actors,gauge=groups)
        case.update(kind=name,depth=56,budget=120,label=label,prefix_sha256=sha(json.dumps(sample).encode()))
        if 'deck' in case:
            lens = [len(read(row,case['deck'],moves)[0]) for row in dataset]
            case['first_unreadable_raw'] = [n+1 if n<len(row) else None for n,row in zip(lens,dataset)]
        out['cases'].append(case)
        (HERE/'gauge.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
        print(label,case['status'],case['seconds'],case.get('first_unreadable_raw'),flush=True)
        if 'deck' not in case:
            return


if __name__ == '__main__':
    main()
