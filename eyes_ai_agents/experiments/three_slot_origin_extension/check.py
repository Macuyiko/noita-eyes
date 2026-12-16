import json
import re

from extend import CORPUS, HERE, LAYER, NAMES, PRIOR, sha
from audit import encode, load, read, transports


def certificate(rows, words, chart):
    n = 1 + 2 * len(chart)
    moves = transports(chart)
    inverses = [sorted(range(n),key=move.__getitem__) for move in moves]
    symbol = {}
    states = []
    for row,word in zip(rows,words):
        tokens = tuple(range(n))
        for actor,card in zip(word,row):
            token = tokens[2*actor+1]
            assert card not in symbol or symbol[card] == token
            symbol[card] = token
            tokens = tuple(tokens[i] for i in inverses[actor])
        states.append(tokens)
    assert len(set(symbol.values()))==len(symbol)
    visited = 0

    def verify(states, suffixes, locations):
        nonlocal visited
        visited+=1
        available = set(range(n)) - set(locations.values())
        branches = []
        for i,(slots,remaining) in enumerate(zip(states,suffixes)):
            if not remaining:
                continue
            label = remaining[0]
            options = [(j,t) for j,t in enumerate(slots[1::2])
                       if t == locations[label]] if label in locations else [
                           (j,t) for j,t in enumerate(slots[1::2]) if t in available]
            if not options:
                return False
            branches.append((len(options),len(remaining),i,options))
        if not branches:
            return True
        _,_,i,options = min(branches,key=lambda b:(b[0],-b[1],-b[2]))
        for actor,token in options:
            slots = states.copy()
            suffix = suffixes.copy()
            slots[i] = tuple(slots[i][j] for j in inverses[actor])
            locations_next = locations | {suffix[i][0]:token}
            suffix[i] = suffix[i][1:]
            if verify(slots,suffix,locations_next):
                return True
        return False

    assert not verify(states,[row[len(w):] for row,w in zip(rows,words)],symbol)
    return visited


def main():
    corpus,digest = load(CORPUS)
    prior,prior_hash = load(PRIOR/'result.json')
    layer,layer_hash = load(LAYER/'result.json')
    result,result_hash = load(HERE/'result.json')
    common,common_hash = load(HERE/'common.json')
    assert digest==result['corpus_sha256']==common['corpus_sha256']
    assert result['prior_sha256']==prior_hash and result['fits_sha256']==layer_hash
    for path,expected in common['inputs'].items():
        assert sha((HERE.parent/path).read_bytes())==expected
    assert result['code_sha256']==sha((HERE/'extend.py').read_bytes())
    for file,expected in common['code'].items():
        source = LAYER if file=='run_layers.py' else HERE
        assert sha((source/file).read_bytes())==expected
    full = corpus['full']
    assert sum(map(len,full.values()))==1036
    chart = prior['chart']
    moves = transports(chart)
    assert sha(bytes(chart))==result['chart_sha256']==common['chart_sha256']
    known = prior['plant']
    trace = [encode(word,known['deck'],moves) for word in known['heads']]
    data = dict(plant=trace,eyes=[full[n][1:] for n in NAMES])
    planted = result['known_full_control']
    assert [encode(w,planted['deck'],moves) for w in planted['words']]==trace
    seeds = {case['kind']:case for case in layer['exact'] if case['depth']==48}
    case_counts = {}
    checked = {}
    for case in result['cases']:
        kind,cut,depth = (case[k] for k in ('kind','cut','depth'))
        sample = [row[:depth] for row in data[kind]]
        assert sha(json.dumps(sample).encode())==case['sample_sha256']
        frozen = [w[:cut] for w in seeds[kind]['heads']]
        status = case['status']
        case_counts[status] = case_counts.get(status,0)+1
        if status=='EXHAUSTED':
            checked[f'{kind}_{cut}_{depth}']=certificate(sample,frozen,chart)
        else:
            assert status=='UNKNOWN' and (case['nodes']==160000 or case['seconds']>=12)

    starts = {}
    physical = {}
    for case in common['cases']:
        label = case['label']
        rows = data[case['kind']]
        sample = [row[:case['depth']] for row in rows]
        assert sha(json.dumps(sample).encode())==case['prefix_sha256']
        assert case['fixed_shared']==seeds[case['kind']]['heads'][0][:len(case['fixed_shared'])]
        raw = (HERE/(label+'.log')).read_bytes()
        assert sha(raw)==case['log_sha256']
        log = raw.decode().replace('\r\n','\n')
        for key in ('status','branches','conflicts'):
            assert re.search(rf'(?m)^{key}: {case[key]}$',log)
        start = re.search(r'Starting search at ([\d.]+)s with 16 workers',log)
        starts[label] = float(start[1]) if start else None
        if 'deck' in case:
            root,words = case['deck'],case['heads']
            assert sorted(root)==list(range(83))
            assert sha(bytes(root))==case['deck_sha256']
            assert all(w[:len(case['fixed_shared'])]==case['fixed_shared'] for w in words)
            assert [encode(w,root,moves) for w in words]==sample
            lens = [len(read(row,root,moves)[0]) for row in rows]
            assert [n+1 if n<len(row) else None for n,row in zip(lens,rows)]==case['first_unreadable_raw']
            physical[label]=lens
    out = dict(corpus_sha256=digest, result_sha256=result_hash, common_sha256=common_hash,
               direct=case_counts, independent_exhaustion_nodes=checked,
               solver_search_starts=starts, full_replay_lengths=physical)
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(out))


if __name__=='__main__':
    main()
