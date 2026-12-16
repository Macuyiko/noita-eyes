import hashlib
import itertools
import json
from pathlib import Path
import random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = [('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_hash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def move(packet,selector,n):
    slot = selector+3
    output = packet[slot]
    if slot < 3*n:
        p = slot-slot%3
        selected,pivot = packet[p:p+3],packet[:3]
        packet[:3],packet[p:p+3] = selected[1:]+selected[:1],pivot
    return output


def encode(word,initial,chart):
    n = len(initial)
    packet = [3*c+(o+k)%3 for c,o in initial for k in range(3)]+[3*n,3*n+1]
    outputs = [chart[move(packet,s,n)] for s in word]
    return outputs,packet


def physical(rows,chart,n):
    assert sorted(chart) == list(range(3*n+2))
    assert [min(chart[3*c:3*c+3]) for c in range(1,n)] == sorted(min(chart[3*c:3*c+3]) for c in range(1,n))
    inverse = {x:i for i,x in enumerate(chart)}
    words = {}; ranks = {}
    for name,row in rows.items():
        state = list(range(3*n+2)); decoded = []; selected_positions = []
        for raw in row:
            code = inverse[raw]; slot = state.index(code)
            assert slot >= 3
            selector = slot-3
            decoded.append(selector)
            selected_positions.append(slot//3 if slot < 3*n else n)
            assert chart[move(state,selector,n)] == raw
        output,final = encode(decoded,[(c,0) for c in range(n)],chart)
        assert output == row and state == final
        for selector in reversed(decoded):
            if selector >= 3*(n-1):
                continue
            p = 3*(1+selector//3)
            chosen_after,old_pivot = state[:3],state[p:p+3]
            state[:3],state[p:p+3] = old_pivot,chosen_after[-1:]+chosen_after[:-1]
        assert state == list(range(3*n+2))
        words[name],ranks[name] = decoded,selected_positions
    return words,ranks


def gauge_audit():
    rng = random.Random(715); digest = hashlib.sha256(); states = paths = steps = 0
    for n in (2,3,4):
        chart = rng.sample(range(3*n+2),3*n+2)
        words = [list(range(3*(n-1)+2)),list(reversed(range(3*(n-1)+2))),
                 [rng.randrange(3*(n-1)+2) for _ in range(8)]]
        for cards in itertools.permutations(range(n)):
            for phases in itertools.product(range(3),repeat=n):
                initial = list(zip(cards,phases))
                normalized = [chart[3*c+(o+k)%3] for c,o in initial for k in range(3)]+chart[-2:]
                translation = {}
                for p,(c,o) in enumerate(initial):
                    for k in range(3):
                        translation[3*c+(o+k)%3] = 3*p+k
                translation[3*n],translation[3*n+1] = 3*n,3*n+1
                for word in words:
                    old,old_packet = encode(word,initial,chart)
                    new,new_packet = encode(word,[(c,0) for c in range(n)],normalized)
                    assert old == new
                    assert [translation[x] for x in old_packet] == new_packet
                    transformed = [(new_packet[3*p]//3,new_packet[3*p]%3) for p in range(n)]
                    digest.update(bytes([n,*cards,*phases,*word,*old]+[v for pair in transformed for v in pair]))
                    paths += 1; steps += len(word)
                states += 1
    return {'states':states,'paths':paths,'steps':steps,'receipt_sha256':digest.hexdigest()}


def check_fit(name,rows,n,windows,fit,budget,workers):
    assert fit['budget'] == budget and fit['workers'] == workers and fit['seed'] == 715 and fit['hints'] == 0
    assert fit['full_cells'] == sum(map(len,rows.values()))
    assert fit['log_sha256'] == sha(HERE/f'{name}.log')
    log = (HERE/f'{name}.log').read_text()
    assert ('Starting search at' in log) == (fit['search_start_seconds'] is not None)
    guards = set()
    for row in rows.values():
        for s in range(len(row)-1):
            for t in range(s+1,len(row)):
                interior = set(row[s+1:t])
                if len(interior) <= 2:
                    a,b = sorted((row[s],row[t])); guards.add((a,b,tuple(sorted(interior))))
    assert len(guards) == fit['temporal_guards']
    ends = {}
    for a,s,e,b,t in windows:
        ends[a] = max(ends.get(a,0),e); ends[b] = max(ends.get(b,0),t+e-s)
    assert ends == fit['modeled_prefix_ends']
    if fit['relative']:
        maps = []
        for a,s,e,b,t in windows:
            pairs = list(zip(rows[a][s:e],rows[b][t:t+e-s])); m = dict(pairs)
            assert all(m[x] == y for x,y in pairs) and len(set(m.values())) == len(m)
            maps.append(m)
        assert maps == [{int(x):y for x,y in m.items()} for m in fit['raw_maps']]
    if fit['status'] not in ('OPTIMAL','FEASIBLE'):
        return {'name':name,'status':fit['status'],'search_start_seconds':fit['search_start_seconds'],
                'branches':fit['branches'],'conflicts':fit['conflicts']}
    key = fit['key']; chart = key['chart']
    assert key['common_initial'] == [[c,0] for c in range(n)]
    assert canonical_hash(key) == fit['key_sha256']
    words,ranks = physical(rows,chart,n)
    for panel,end in ends.items():
        assert fit['prefix_inputs'][panel] == words[panel][:end]
        assert fit['prefix_ranks'][panel] == ranks[panel][:end]
    for a,s,e,b,t in windows:
        assert words[a][s:e] == words[b][t:t+e-s]
    return {'name':name,'status':fit['status'],'verified_cells':sum(map(len,rows.values())),
            'equal_word_checks':len(windows),'key_sha256':fit['key_sha256']}


def main():
    result = json.loads((HERE/'result.json').read_text())
    assert result['complete']
    for path,digest in result['hashes'].items():
        assert sha(ROOT/path) == digest
    assert gauge_audit() == result['gauge']
    tiny = json.loads((HERE/'tiny.json').read_text())
    compatible = 0
    for j,c in enumerate(tiny):
        words,ranks = physical(c['panels'],c['chart'],c['n'])
        assert words == c['inputs']
        expected = words['A'][2:5] == words['B'][3:6]
        assert expected == c['expected']
        assert c['fit']['status'] == ('OPTIMAL' if expected else 'INFEASIBLE')
        check_fit(f'tiny_{j}',c['panels'],c['n'],[('A',2,5,'B',3)],c['fit'],5,1)
        compatible += expected
    assert len(tiny) == 64 and compatible >= 32
    corpus = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,corpus.values())) == 1036
    sources = json.loads((HERE/'sources.json').read_text())
    bound = []
    for j,(s,fit) in enumerate(zip(sources,result['binding'],strict=True)):
        assert {name:len(row) for name,row in s['panels'].items()} == {name:len(row) for name,row in corpus.items()}
        assert all(row[0] == corpus[name][0] and row[1:3] == [66,5] for name,row in s['panels'].items())
        words,ranks = physical(s['panels'],s['chart'],27)
        assert words == s['inputs']
        assert fit['status'] == 'OPTIMAL' and fit['key']['chart'] == s['chart']
        bound.append(check_fit(f'truth_bind_{j}',s['panels'],27,WINDOWS,fit,15,16))
    assert [p['name'] for p in result['phases']] == ['actual','source_0','source_1']
    phases = []
    for p in result['phases']:
        name = p['name']; rows = corpus if name == 'actual' else sources[int(name[-1])]['panels']
        phases.append(check_fit(name,rows,27,WINDOWS,p['fit'],180,16))
    recovered = all(p['fit']['status'] in ('OPTIMAL','FEASIBLE') for p in result['phases'][1:])
    actual_status = result['phases'][0]['fit']['status']
    verdict = ('VERIFIED_COMMON_RESET_COMPATIBILITY' if actual_status in ('OPTIMAL','FEASIBLE') else
               'NATIVE_CONDITIONAL_MODEL_INFEASIBLE_NO_INDEPENDENT_CERTIFICATE' if actual_status == 'INFEASIBLE' and recovered else
               'INCONCLUSIVE_NO_EXCLUSION')
    out = {'status':'PASS','gauge_paths':result['gauge']['paths'],'tiny_cases':len(tiny),'tiny_compatible':compatible,
           'truth_binding':bound,'phase_checks':phases,'both_full_recoveries_pass':recovered,'actual_verdict':verdict,
           'result_sha256':sha(HERE/'result.json'),'auditor_sha256':sha(Path(__file__))}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))


if __name__ == '__main__':
    main()
