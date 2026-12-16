import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / 'three_slot_common_opening'
sys.path.insert(0, str(PRIOR))
from audit import digest, encode, load, read, transports


def main():
    result, result_hash = load(HERE / 'result.json')
    corpus, corpus_hash = load(HERE.parents[1] / 'data/corpus.json')
    assert corpus_hash == result['corpus_sha256']
    for file, expected in result['inputs'].items():
        assert digest((PRIOR / file).read_bytes()) == expected
    for file, expected in result['code'].items():
        assert digest((HERE / file).read_bytes()) == expected
    initial, _ = load(PRIOR / 'result.json')
    moves = transports(initial['chart'])
    planted = initial['plant']
    control = [encode(word, planted['deck'], moves) for word in planted['heads']]
    names = ('E1','W1','E2')
    full = corpus['full']
    eyes = [full[name][1:] for name in names]
    assert sum(map(len,full.values())) == 1036
    data = dict(eyes=eyes,plant=control)
    cases = list(result['exact'])
    later = {}
    for filename in ('gauge.json','fair.json'):
        if not (HERE / filename).exists():
            continue
        gauge, later[filename] = load(HERE / filename)
        assert gauge['corpus_sha256'] == corpus_hash and gauge['prior_sha256'] == result_hash
        assert digest((PRIOR/'marked.json').read_bytes()) == gauge['table_sha256']
        for file,expected in gauge['code'].items():
            assert digest((HERE / file).read_bytes()) == expected
        assert sorted(map(len,gauge['heads'])) == [2,7]
        for case in gauge['cases']:
            if 'pivot_deck' not in case:
                continue
            for family in gauge['heads']:
                labels = [case['pivot_deck'][h] for h in family]
                assert labels == sorted(labels)
        cases.extend(gauge['cases'])
    starts = {}
    decks = {'plant_known': digest(bytes(planted['deck']))}
    for case in cases:
        rows = data[case['kind']]
        prefix = [row[:case['depth']] for row in rows]
        assert digest(json.dumps(prefix).encode()) == case['prefix_sha256']
        raw_log = (HERE / (case['label'] + '.log')).read_bytes()
        assert digest(raw_log) == case['log_sha256']
        log = raw_log.decode().replace('\r\n','\n')
        for field in ('status','branches','conflicts'):
            assert re.search(rf'(?m)^{field}: {case[field]}$', log)
        search = re.search(r'Starting search at ([\d.]+)s with 16 workers', log)
        starts[case['label']] = float(search[1]) if search else None
        if 'deck' in case:
            deck = case['deck']
            assert sorted(deck) == list(range(83))
            decks[case['label']] = digest(bytes(deck))
            for row, word in zip(prefix,case['heads']):
                assert len(word) == case['depth'] and encode(word,deck,moves) == row
            assert all(word[:24] == case['heads'][0][:24] for word in case['heads'])
            assert read(rows[0][:24],deck,moves)[1] == case['pivot_deck']
            fail = [len(read(row,deck,moves)[0]) for row in rows]
            assert [n+1 if n<len(row) else None for n,row in zip(fail,rows)] == case['first_unreadable_raw']
    dropped = {}
    for name,rows in data.items():
        h = result['propagation'][name]['history']
        edges = len({tuple(row[:i]) for row in rows for i in range(1,len(row)+1)})
        assert h[0] == [(edges+1)*83**2,edges*41]
        assert all(all(x>=y for x,y in zip(a,b)) for a,b in zip(h,h[1:]))
        dropped[name] = [a-b for a,b in zip(h[0],h[-1])]
    tiny = result['tiny_survivors']
    assert len(tiny) == 20 and min(tiny) == 0 and max(tiny) > 0
    out = dict(result_sha256=result_hash, later=later, deck_sha256=decks, starts=starts, removed=dropped,
               tiny_satisfiable=sum(x>0 for x in tiny))
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(out))


if __name__ == '__main__':
    main()
