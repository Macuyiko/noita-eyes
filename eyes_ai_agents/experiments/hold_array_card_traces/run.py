import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = ROOT/'experiments/hold_array_all_sizes'
spec = importlib.util.spec_from_file_location('first_hit_helper', PRIOR/'run.py')
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def positions(pattern, n, m):
    L = n-m
    active_mask = (1 << L)-1
    heads = (1 << m)-1
    allowed = (1 << n)-1
    for emitted in reversed(pattern):
        if emitted:
            allowed = (allowed >> L) & heads
        else:
            a = allowed & active_mask
            shifted = ((a << 1) & active_mask) | (a >> (L-1))
            active = shifted if m > 1 else shifted & ~1
            held = (allowed & ~active_mask) if m > 1 else 0
            released = (shifted & heads) << L
            allowed = active | held | released
    return allowed


def tiny_oracle():
    checked = negative = 0
    for n in range(2, 8):
        for m in range(1, n//2+1):
            L = n-m
            for length in range(7):
                observed = {}
                for start in range(n):
                    for word in itertools.product(range(m), repeat=length):
                        r = start
                        bits = []
                        for p in word:
                            bits.append(r == p)
                            if r == p:
                                r = L+p
                            elif r == L+p:
                                r = (p-1) % L
                            elif r < L:
                                r = (r-1) % L
                        observed[tuple(bits)] = observed.get(tuple(bits), 0) | (1 << start)
                for pattern in itertools.product((False, True), repeat=length):
                    got = positions(pattern, n, m)
                    assert got == observed.get(pattern, 0)
                    checked += 1
                    negative += not got
    return {'patterns': checked, 'empty_patterns': negative}


def solve(rows, n, m):
    panel_masks = [[positions([v == x for v in row], n, m) for x in range(n)] for row in rows]
    domains = []
    for x in range(n):
        mask = (1 << n)-1
        for panel in panel_masks:
            mask &= panel[x]
        domains.append([r for r in range(n) if mask >> r & 1])
    return {'panel_initial_masks': panel_masks, 'domains': domains, 'decision': helper.match(domains)}


def main():
    oracle = tiny_oracle()
    cases = [(h,m) for h,lo in ((0,37),(1,33)) for m in range(lo,42)]
    lengths = [99,103,118,102,137,124,119,120,114]
    fixtures = []
    for h,m in cases:
        rng = random.Random(324000+100*h+m)
        key = list(range(83))
        rng.shuffle(key)
        words = [[rng.randrange(m) for _ in range(length-h)] for length in lengths]
        rows = [helper.encode(key,m,word) for word in words]
        result = solve(rows,83,m)
        assert all(key.index(x) in result['domains'][x] for x in range(83))
        assert result['decision']['status'] == 'RELAXATION_MATCHING'
        fixtures.append({'h': h,'m':m,'key':key,'key_sha256':helper.digest(key),'words':words,'rows':rows})
    # No target evaluation before exact mechanics and all known-key cases pass.
    corpus_path = ROOT/'data/corpus.json'
    corpus = json.loads(corpus_path.read_text(encoding='utf-8'))
    raw = [corpus['full'][name] for name in corpus['names']]
    assert list(map(len,raw)) == lengths and sum(map(len,raw)) == 1036
    prior = json.loads((PRIOR/'result.json').read_text(encoding='utf-8'))
    assert cases == [(c['h'],c['m']) for c in prior['cases'] if c['decision']['status']=='RELAXATION_MATCHING']
    results = []
    for h,m in cases:
        out = solve([row[h:] for row in raw],83,m)
        old = next(c for c in prior['cases'] if c['h']==h and c['m']==m)
        assert all(set(d) <= set(old['domains'][x]) for x,d in enumerate(out['domains']))
        results.append({'h':h,'m':m,**out})
    controls = []
    for seed in range(16):
        key = list(range(83))
        random.Random(324100+seed).shuffle(key)
        mapped = [[key[x] for x in row] for row in raw]
        for case in results:
            out = solve([row[case['h']:] for row in mapped],83,case['m'])
            assert all(out['domains'][key[x]] == case['domains'][x] for x in range(83))
            assert out['decision']['status'] == case['decision']['status']
            assert all(all(new[key[x]]==old[x] for x in range(83)) for new,old in zip(out['panel_initial_masks'],case['panel_initial_masks']))
        controls.append({'key':key,'key_sha256':helper.digest(key)})
    report = {'corpus_sha256':sha(corpus_path),'prior_result_sha256':sha(PRIOR/'result.json'),
              'helper_sha256':sha(PRIOR/'run.py'),'plan_sha256':sha(HERE/'PLAN.md'),
              'producer_sha256':sha(Path(__file__)),'oracle':oracle,'fixtures':fixtures,
              'cases':results,'controls':controls,
              'coordinates':'raw zero-based header-inclusive half-open; projected local t=raw-h'}
    (HERE/'result.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print('oracle',oracle)
    for case in results:
        print('h',case['h'],'m',case['m'],case['decision']['status'], 'empty card domains',sum(not d for d in case['domains']), 'individual panel empties',sum(not v for panel in case['panel_initial_masks'] for v in panel))


if __name__ == '__main__':
    main()
