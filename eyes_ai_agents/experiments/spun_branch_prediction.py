"""Score frozen plant-only fit on fresh paths diverging from eight training panels."""
import hashlib
import json
import random
from collections import Counter
from pathlib import Path
from spun_joint_fit import ROOT, advance, decode, physical_rows, plant, spin

HERE = Path(__file__).resolve().parent


def digest(b):
    return hashlib.sha256(b).hexdigest()


def trace(deck, ct, rows):
    state = tuple(deck)
    for symbol in ct:
        h = state.index(symbol)
        if h >= 60:
            break
        yield (state, symbol), h
        state = advance(state, rows[h // 20])


def main():
    corpus = ROOT / 'data/corpus.json'
    source = HERE / 'spun_flow_recovery.json'
    rules = HERE / 'packet_class_returns.json'
    d = json.loads(corpus.read_bytes())
    original = [d['full'][s] for s in d['names']]
    rows = spin(physical_rows(*json.loads(rules.read_bytes())['selected_rules']), 1)
    panels, root = plant(original, 1, rows, True)
    fitted = next(c['deck'] for c in json.loads(source.read_bytes())['cases']
                  if c['name'] == 'sticky1' and c['hints'] and c['prior'])
    familiar = {key for p in panels[:8] for key, _ in trace(fitted, p[1:], rows)}
    truth_seen = {key for p in panels[:8] for key, _ in trace(root, p[1:], rows)}
    rng = random.Random(1842)
    groups = {}
    for depth in (4, 12, 20):
        stats = Counter()
        for trial in range(100):
            ct = panels[trial % 8][1:1+depth]
            truth = decode(root, [0]+ct, 1, rows)
            state = tuple(root)
            for h in truth:
                state = advance(state, rows[h//20])
            for t in range(40):
                legal = [h for h in range(60) if t or (state,state[h]) not in truth_seen]
                h = rng.choices(legal, weights=[8 if v//20==truth[-1]//20 else 1 for v in legal])[0]
                ct.append(state[h])
                truth.append(h)
                state = advance(state, rows[h//20])
            assert decode(root,ct,0,rows) == truth
            fitted_trace = list(trace(fitted,ct,rows))
            stats['panels'] += 1
            stats['panels_with_novel_read'] += any(k not in familiar for k,h in fitted_trace[depth:])
            for t, (key, h) in enumerate(fitted_trace[depth:], depth):
                if key in familiar:
                    continue
                stats['novel_reads'] += 1
                for j, (_, prev) in enumerate(fitted_trace[:depth]):
                    if ct[t] == ct[j] and t-j <= 20:
                        assert truth[t] != truth[j]
                        stats['baseline_settled'] += 1
                        continue
                    equal = truth[t] == truth[j]
                    stats['eligible_pairs'] += 1
                    stats['actual_equal'] += equal
                    if h == prev:
                        stats['proposed_equal'] += 1
                        stats['correct_equal'] += equal
                    if h//20 == prev//20:
                        # Uniform bijection on suffix ranks within each class.
                        # Each cross-branch pair matches with probability 1/20.
                        stats['class_matched'] += 1
                        stats['class_matched_actual_equal'] += equal
        groups[depth] = dict(stats)
    return dict(groups=groups,seed=1842,coordinates='synthetic bodies, zero-based; header excluded',
                root_hash=digest(bytes(root)),fit_hash=digest(bytes(fitted)),
                rows_hash=digest(bytes(v for row in rows for v in row)),
                inputs={p.name:digest(p.read_bytes()) for p in [corpus,source,rules,
                      HERE/'spun_joint_fit.py',Path(__file__)]})


if __name__ == '__main__':
    print(json.dumps(main(),indent=2))
