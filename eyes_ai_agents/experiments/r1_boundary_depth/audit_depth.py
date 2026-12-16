"""Reconstruct labelled slot constraints independently of the DFS."""
import gzip
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

from run_depth import FIRST, PRIOR, grouped, target_inputs
from depth import DepthSearch

HERE = Path(__file__).resolve().parent


def fallback(row, start):
    if not start:
        return 0
    lengths = []
    for k in (2, 3):
        prefix = []
        for card in row[start-1:]:
            if any((card == old) != ((len(prefix)-i) % k == 0)
                   for i, old in enumerate(prefix)):
                break
            prefix.append(card)
        lengths.append(len(prefix)-1)
    return max(lengths)


def replay(rows, steps, limit, record, quartets):
    key = tuple(record['history'])
    deck = record['deck']
    n = len(deck)
    assert sorted(deck) == list(range(n))
    root = {label: i for i, label in enumerate(deck)}
    assert tuple(sorted(deck[:4])) in quartets
    observations = defaultdict(set)
    domains = [set(range(n)) for _ in range(n)]
    for slot in range(4):
        domains[deck[slot]] = {slot}
    for panel, row in enumerate(rows):
        boundaries = []
        shift = start = 0
        skipped = 0
        for t, label in enumerate(row):
            slot = (root[label]-shift) % n
            phase = t-start
            alias_slots = {(shift+i) % n for i in range(4)}
            if slot < 4:
                expected = phase % 4
                previous = row[t-1] if t else None
                if deck[(shift+expected) % n] == previous:
                    assert phase == 0
                    domains[previous].intersection_update({shift})
                    expected = (expected+1) % 4
                assert slot == expected
                domains[label].intersection_update({root[label]})
                boundaries.append(t)
                if len(boundaries) == limit:
                    break
                shift = (shift+steps[phase % 2]) % n
                start = t+1
                skipped = fallback(row, start)
            else:
                domains[label].difference_update(alias_slots)
                if phase >= skipped:
                    observations[shift, label].add(phase)
        assert boundaries == record['paths'][panel]
        assert (boundaries[0] if boundaries else len(row)) == key[panel]
    pending = [label for label in root if len(domains[label]) == 1]
    while pending:
        label = pending.pop()
        slot = root[label]
        for other in root:
            if other == label or slot not in domains[other]:
                continue
            domains[other].remove(slot)
            if len(domains[other]) == 1:
                pending.append(other)
    assert all(root[label] in domain for label, domain in enumerate(domains))
    forced, completed = defaultdict(set), defaultdict(set)
    for (shift, label), widths in observations.items():
        assert any(len({t % size for t in widths}) == 1 for size in (2, 3))
        slot = (root[label]-shift) % n
        completed[slot].update(widths)
        if len(domains[label]) == 1:
            forced[slot].update(widths)
    assert all(any(len({t % k for t in widths}) == 1 for k in (2, 3))
               for widths in forced.values())
    return all(any(len({t % k for t in widths}) == 1 for k in (2, 3))
               for widths in completed.values())


def main():
    earlier_blob = (HERE/'result.json').read_bytes()
    late_blob = (HERE/'deeper.json').read_bytes()
    earlier, late = json.loads(earlier_blob), json.loads(late_blob)
    assert late['earlier_sha256'] == sha256(earlier_blob).hexdigest()
    prior = json.loads((PRIOR/'result.json').read_bytes())
    assert earlier['projection_sha256'] == sha256((PRIOR/'result.json').read_bytes()).hexdigest()
    full = json.loads((PRIOR/'full_recheck.json').read_bytes())
    caps = {(r['label'], tuple(r['steps'])) for r in full['targets'] if r['status'] == 'UNKNOWN'}
    key_of = lambda r: (r['label'], tuple(r['steps']))
    assert caps == {key_of(r) for r in earlier['cases']}
    assert caps == {key_of(r) for r in late['cases'] + late['deferred']}
    corpus, inputs = target_inputs()
    assert corpus == earlier['corpus_sha256']
    data = {}
    for label, rows, _, _ in inputs:
        table = gzip.decompress((FIRST/f'{label}.i16.gz').read_bytes())
        data[label] = (rows, grouped(struct.iter_unpack('<13h', table)))

    eligible = {key_of(case): {tuple(r['history']) for r in case['histories'] if r['status']=='FIT'}
                for case in prior['cases']}
    counts = defaultdict(lambda: dict(FIT=0, NO=0, CAP=0, UNRUN=0, stages=0))
    excluded = []
    phase_consistent_completions = 0
    for entry in earlier['cases'] + late['cases']:
        key = key_of(entry)
        rows, catalog = data[entry['label']]
        for stage in entry['depths']:
            expected = eligible[key]
            tried = {tuple(rec['history']): rec['status'] for rec in stage['outcomes']}
            assert set(tried) <= expected and len(tried) == len(stage['outcomes'])
            computed = {s: sum(v == s for v in tried.values()) for s in ('FIT','NO','CAP')}
            computed['UNRUN'] = len(expected) - len(tried)
            assert computed == stage['counts']
            for status, count in computed.items():
                counts[stage['depth']][status] += count
            counts[stage['depth']]['stages'] += 1
            for record in stage['outcomes']:
                if record['status'] == 'FIT':
                    phase_consistent_completions += replay(
                        rows, entry['steps'], stage['depth'], record, catalog[tuple(record['history'])])
            if not (computed['CAP'] or computed['UNRUN']):
                eligible[key] = {h for h, status in tried.items() if status == 'FIT'}
                if not eligible[key]:
                    excluded.append(dict(label=key[0], steps=key[1], depth=stage['depth'],
                                         nodes=stage['nodes']))
    result = dict(depths=dict(sorted(counts.items())), excluded=sorted(excluded,
                  key=lambda r: (r['depth'], r['label'], r['steps'])),
                  phase_consistent_completions=phase_consistent_completions,
                  witnesses=sum(x['FIT'] for x in counts.values()),
                  input_sha256=sha256(earlier_blob).hexdigest(),
                  deeper_sha256=sha256(late_blob).hexdigest())
    planted = []
    for case in prior['controls']:
        fixture = case['fixture']
        path = [p[:8] for p in fixture['paths']]
        record = dict(history=case['true_history'], deck=fixture['root'], paths=path)
        quartet = tuple(sorted(fixture['root'][:4]))
        assert replay(fixture['rows'], fixture['steps'], 8, record, [quartet])
        planted.append(sha256(bytes(fixture['root'])).hexdigest())
    result['generating_deck_sha256'] = planted

    exhausted_replays = []
    for framing in data:
        candidates = [case for case in excluded if case['label'] == framing]
        if not candidates:
            continue
        candidate = min(candidates, key=lambda case: case['nodes'])
        rows, catalog = data[framing]
        key = key_of(candidate)
        record = next(case for case in late['cases']+earlier['cases'] if key_of(case) == key)
        stage = next(stage for stage in record['depths'] if stage['depth'] == candidate['depth'])
        solver = DepthSearch(rows, candidate['steps'], candidate['depth'], seconds=90)
        for trial in stage['outcomes']:
            history = tuple(trial['history'])
            assert solver.fit(history, catalog[history])[0] == 'NO'
        assert solver.nodes == candidate['nodes']
        exhausted_replays.append(candidate)
    result['exhausted_replays'] = exhausted_replays
    full_blob = (HERE/'full.json').read_bytes()
    physical = json.loads(full_blob)
    assert physical['deeper_sha256'] == result['deeper_sha256']
    selected = {key_of(r) for r in late['cases'] if r['depths'][-1]['depth'] == 8
                and not (r['depths'][-1]['counts']['CAP'] or r['depths'][-1]['counts']['UNRUN'])
                and 1 <= r['depths'][-1]['counts']['FIT'] <= 2}
    assert selected == {key_of(r) for r in physical['cases']}
    sys.setrecursionlimit(4000)
    whole = []
    for entry in physical['cases']:
        key = key_of(entry)
        rows, catalog = data[entry['label']]
        trial = entry['trial']
        assert trial['depth'] > max(map(len, rows))
        assert eligible[key] == {tuple(r['history']) for r in trial['outcomes']}
        assert all(r['status'] == 'NO' for r in trial['outcomes'])
        solver = DepthSearch(rows, entry['steps'], trial['depth'], seconds=90)
        for row in trial['outcomes']:
            history = tuple(row['history'])
            assert solver.fit(history, catalog[history])[0] == 'NO'
        assert solver.nodes == trial['nodes']
        whole.append(dict(label=entry['label'], steps=entry['steps'], nodes=trial['nodes']))
    result['full_sha256'] = sha256(full_blob).hexdigest()
    result['full_excluded'] = whole
    result['full_control_recovery'] = []
    for source, output in zip(prior['controls'], physical['controls']):
        fixture = source['fixture']
        assert output['seed'] == fixture['seed']
        found, = output['trial']['outcomes']
        assert found['status'] == 'FIT'
        replay(fixture['rows'], fixture['steps'], output['trial']['depth'], found,
               [tuple(sorted(found['deck'][:4]))])
        result['full_control_recovery'].append(dict(seed=fixture['seed'],
            exact_deck=fixture['root'] == found['deck'],
            exact_schedule=fixture['paths'] == found['paths']))
    (HERE/'audit.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
