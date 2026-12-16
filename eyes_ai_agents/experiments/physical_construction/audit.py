from collections import Counter
import hashlib
import json
from pathlib import Path
import face_audit
import rotation_audit
import semantic_audit as S

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_hash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def flat(state):
    assert len(state) == 27 and sorted(c for c,o in state) == list(range(27))
    assert all(o in range(3) for c,o in state)
    return [3*c+(o+k)%3 for c,o in state for k in range(3)]+[81,82]


def replay(rows,constructed,blocks,actions):
    assert constructed['status'] == 'PHYSICAL_BODY_COMPATIBLE'
    key = constructed['key']; chart = key['chart']
    assert sorted(chart) == list(range(83)) and canonical_hash(key) == constructed['key_sha256']
    assert [set(chart[3*b:3*b+3]) for b in range(27)] == [set(b) for b in blocks[:-1]]
    assert set(chart[-2:]) == set(blocks[-1])
    inverse = {raw:i for i,raw in enumerate(chart)}
    cells = 0
    for name,row in rows.items():
        initial = flat(key['initials'][name]); packet = initial[:]; decoded = []
        for raw in row[1:]:
            code = inverse[raw]
            slot = packet.index(code)
            assert slot >= 3
            decoded.append(slot-3)
            if slot < 81:
                begin = slot-slot%3
                selected = packet[begin:begin+3]
                previous_pivot = packet[:3]
                packet[:3] = selected[1:]+selected[:1]
                packet[begin:begin+3] = previous_pivot
        assert decoded == constructed['selectors'][name]
        assert packet == flat(constructed['finals'][name])
        # Independent forward emission from the same initial slots.
        forward = initial[:]; emitted = []
        for selector in decoded:
            assert 0 <= selector < 80
            slot = selector+3; emitted.append(chart[forward[slot]])
            if slot < 81:
                begin = slot-slot%3
                chosen = forward[begin:begin+3]
                pivot = forward[:3]
                forward[:3],forward[begin:begin+3] = chosen[1:]+chosen[:1],pivot
        assert emitted == row[1:] and forward == packet
        # Undo every move using only its input selector.
        reverse = forward[:]
        for selector in reversed(decoded):
            if selector >= 78:
                continue
            begin = 3*(1+selector//3)
            selected_after = reverse[:3]
            old_pivot = reverse[begin:begin+3]
            reverse[:3] = old_pivot
            reverse[begin:begin+3] = selected_after[-1:]+selected_after[:-1]
        assert reverse == initial
        cells += len(decoded)
    assert cells == constructed['body_cells'] == 1027
    for a,s,e,b,t in S.WINDOWS:
        assert constructed['selectors'][a][s-1:e-1] == constructed['selectors'][b][t-1:t+e-s-1]
    assert constructed['equal_word_checks'] == [list(w) for w in S.WINDOWS]
    face = constructed['face']
    assert face['blocks'] == blocks and face['actions'] == actions
    face_audit.check_case({'name':'physical_key','panels':rows,'result':face})
    return {'body_cells':cells,'input_words':4,'key_sha256':constructed['key_sha256']}


def check_phase(name,rows,maps,phase,truth=None):
    assert phase['seed'] == 708 and phase['workers'] == 16 and phase['budget'] == 600
    assert phase['calls'] == len(phase['trace']) <= 64
    cuts = []; before_search = 0
    for i,record in enumerate(phase['trace']):
        fit = record['fit']
        S.fit_check(f'{name}_{i:03}',rows,maps,fit,27)
        assert fit['parity_cuts'] == record['prior_cuts'] == len(cuts)
        assert fit['budget'] <= 600
        before_search += fit['search_start_seconds'] or 0
        if fit['status'] not in ('OPTIMAL','FEASIBLE'):
            continue
        present = {tuple(b) for b in fit['blocks'][:-1]}
        assert all(not all(tuple(b) in present for b in pattern) for pattern in cuts)
        rotation_audit.check(fit['blocks'],maps,fit['block_actions'],record['rotation'])
        diagnostic = record['rotation']
        if diagnostic['status'] == 'ROTATION_COMPATIBLE':
            assert i == len(phase['trace'])-1 and phase['status'] == 'COMPATIBLE'
            continue
        indices = sorted(j for j,n in Counter(diagnostic['odd_xor_cycle']).items() if n%2)
        assert indices == record['cut']['equation_indices']
        parity = 0; degree = Counter()
        for j in indices:
            edge = diagnostic['constraints'][j]
            parity ^= edge['parity']
            degree[edge['source']] += 1; degree[edge['target']] += 1
        assert parity == 1 and all(n%2 == 0 for n in degree.values())
        pattern = sorted(sorted(fit['blocks'][b]) for b in degree)
        assert pattern == record['cut']['pattern']
        if truth is not None:
            assert not all(tuple(b) in truth for b in pattern)
        cuts.append(pattern)
    assert cuts == phase['cuts']
    return {'name':name,'status':phase['status'],'calls':phase['calls'],'cuts':len(cuts),
            'before_search_seconds':before_search}


def main():
    r = json.loads((HERE/'result.json').read_text())
    assert r['complete'] and r['scope'] == 'POSITIVE_CONSTRUCTION_ONLY_NO_EXCLUSIONS'
    assert [p['name'] for p in r['phases']] == ['actual','source_0','source_1']
    for path,digest in r['hashes'].items():
        assert sha(ROOT/path) == digest
    rows = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,rows.values())) == 1036
    sources = json.loads((HERE/'sources.json').read_text())
    original_sources = json.loads((ROOT/'experiments/rank_recurrence/sources.json').read_text())
    assert sources == original_sources
    phases = []
    for record in r['phases']:
        name = record['name']
        panels = rows if name == 'actual' else sources[int(name[-1])]['panels']
        maps = []
        for a,s,e,b,t in S.WINDOWS:
            pairs = list(zip(panels[a][s:e],panels[b][t:t+e-s]))
            m = dict(pairs)
            assert len(set(m.values())) == len(m) and all(m[x] == y for x,y in pairs)
            maps.append(m)
        assert maps == [{int(x):y for x,y in m.items()} for m in record['maps']]
        truth = None if name == 'actual' else {tuple(b) for b in sources[int(name[-1])]['blocks'][:-1]}
        phases.append(check_phase(name,panels,maps,record['phase'],truth))
    c = json.loads((HERE/'constructions.json').read_text())
    assert c['search_result_sha256'] == sha(HERE/'result.json')
    assert c['constructor_sha256'] == sha(HERE/'construct.py') and c['face_helper_sha256'] == sha(HERE/'face_history.py')
    verified = []
    for record,constructed in zip(r['phases'],c['cases'],strict=True):
        name = record['name']; phase = record['phase']
        assert name == constructed['name']
        if phase['status'] != 'COMPATIBLE':
            assert constructed['status'] == 'NO_CONSTRUCTION_FOUND'
            continue
        fit = phase['trace'][-1]['fit']
        assert constructed['frozen_candidate_sha256'] == fit['witness_sha256']
        if constructed['status'] == 'PHYSICAL_BODY_COMPATIBLE':
            panels = rows if name == 'actual' else sources[int(name[-1])]['panels']
            verified.append({'name':name,**replay(panels,constructed,fit['blocks'],fit['block_actions'])})
        else:
            assert constructed['status'] in ('FACE_HISTORY_REJECTED','PHYSICAL_WORD_CONFLICT')
    # Construction calibration is bound to the authoritative known sources and
    # a frozen earlier fit. It is not a plaintext/key-recovery accuracy score.
    preflight = json.loads((HERE/'construction_preflight.json').read_text())
    for source,constructed in zip(sources,preflight[:2],strict=True):
        classes = {x:b for b,block in enumerate(source['blocks']) for x in block}
        actions = [[classes[p[block[0]]] for block in source['blocks']] for p in source['relative_actions']]
        replay(source['panels'],constructed,source['blocks'],actions)
    old_fit = json.loads((ROOT/'experiments/rank_recurrence/result.json').read_text())['controls'][0]['trace'][-1]['fit']
    replay(sources[0]['panels'],preflight[2],old_fit['blocks'],old_fit['block_actions'])
    out = {'status':'PASS','phase_checks':phases,'physical_constructions':verified,
           'construction_preflight_body_cells':3*1027,'result_sha256':sha(HERE/'result.json'),
           'constructions_sha256':sha(HERE/'constructions.json'),'preflight_sha256':sha(HERE/'construction_preflight.json'),
           'auditor_sha256':sha(Path(__file__)),'face_auditor_sha256':sha(HERE/'face_audit.py')}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))


if __name__ == '__main__':
    main()
