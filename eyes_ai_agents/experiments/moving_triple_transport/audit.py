import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = [('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def geometry(n):
    triples = list(itertools.combinations(range(n),3)); first = tuple(range(3)); rejected = set()
    for p in triples[1:]:
        after = [i for i in range(n) if i in p]+[i for i in range(n) if i not in p]
        rejected.add(tuple(i for i,c in enumerate(after) if c in first))
    return triples,[p for p in triples if p != first and p not in rejected]


def physical(rows,board,n):
    triples,inputs = geometry(n)
    assert sorted(board)==list(range(-1,len(triples)-1)) and board[0]==-1
    decoded = {}; all_heads = {}; all_blanks = {}
    for panel,row in rows.items():
        location = {tile:triples[i] for i,tile in enumerate(board) if tile != -1}
        head = list(range(n)); words = []; heads = []; blanks = []
        for tile in row:
            before = tuple(sorted(head[:3])); blanks.append(sum(1<<c for c in before))
            target = set(location[tile]); selected = tuple(i for i,c in enumerate(head) if c in target)
            assert selected in inputs
            words.append(inputs.index(selected))
            head = [c for i,c in enumerate(head) if i in selected]+[c for i,c in enumerate(head) if i not in selected]
            assert set(head[:3])==target
            location[tile] = before; heads.append(head[:])
        # Independent forward replay from the same initial key.
        current = board[:]; state = list(range(n)); outputs = []
        for code in words:
            p = inputs[code]; old = triples.index(tuple(sorted(state[:3])))
            state = [state[i] for i in list(p)+[i for i in range(n) if i not in p]]
            target = triples.index(tuple(sorted(state[:3])))
            outputs.append(current[target]); current[old],current[target] = current[target],current[old]
        assert outputs == row and state == head
        for code in reversed(words):
            p = inputs[code]; before = [None]*n
            for card,i in zip(state,list(p)+[i for i in range(n) if i not in p],strict=True):
                before[i] = card
            a,b = triples.index(tuple(sorted(state[:3]))),triples.index(tuple(sorted(before[:3])))
            current[a],current[b] = current[b],current[a]; state = before
        assert current==board and state==list(range(n))
        decoded[panel],all_heads[panel],all_blanks[panel] = words,heads,blanks
    return decoded,all_heads,all_blanks


def check_fit(name,rows,n,windows,fit,budget,workers):
    assert fit['n']==n and fit['budget']==budget and fit['workers']==workers and fit['seed']==719 and fit['hints']==0
    assert fit['full_cells']==sum(map(len,rows.values()))
    triples,inputs = geometry(n); assert fit['input_count']==len(inputs)
    assert fit['windows']==[list(w) for w in windows]
    assert sha(HERE/f'{name}.log')==fit['log_sha256']
    text = (HERE/f'{name}.log').read_text()
    assert ('Starting search at' in text)==(fit['search_start_seconds'] is not None)
    for panel,row in rows.items():
        previous = []
        for t,c in enumerate(row):
            matches = [p for p in range(t) if row[p]==c]
            previous.append(max(matches) if matches else None)
        assert previous==fit['last_occurrences'][panel]
        # Literal token swaps reconstruct the static initial-slot names.
        board = [-1]+list(range(len(triples)-1)); location = {tile:p for p,tile in enumerate(board)}
        blank = 0; edges = []
        for tile in row:
            target = location[tile]; edges.append([blank,target])
            board[blank],board[target] = board[target],board[blank]
            location[tile],location[-1] = blank,target; blank = target
        assert edges == fit['transport_edges'][panel]
    points = {(panel,t) for panel,row in rows.items() for t in range(len(row))}
    graph = {point:set() for point in points}
    for a,s,e,b,t in windows:
        for k in range(e-s):
            x,y = (a,s+k),(b,t+k)
            graph[x].add(y); graph[y].add(x)
    groups = {}; count = 0
    while points:
        seen = {min(points)}; todo = list(seen)
        while todo:
            for other in graph[todo.pop()]-seen:
                seen.add(other); todo.append(other)
        root = min(seen)
        for point in seen:
            groups[point] = list(root)
        points -= seen; count += 1
    assert count == fit['input_groups']
    assert {panel:[groups[panel,t] for t in range(len(row))] for panel,row in rows.items()} == fit['input_group_points']
    checked = {'name':name,'status':fit['status'],'search_start_seconds':fit['search_start_seconds'],
               'branches':fit['branches'],'conflicts':fit['conflicts']}
    if fit['status'] in ('OPTIMAL','FEASIBLE'):
        key = fit['key']; assert key['initial_head']==list(range(n))
        assert hashlib.sha256(json.dumps(key,sort_keys=True,separators=(',',':')).encode()).hexdigest()==fit['key_sha256']
        word,heads,blanks = physical(rows,key['initial_board'],n)
        assert word==fit['inputs'] and heads==fit['heads'] and blanks==fit['blanks']
        q = [sum(1<<c for c in triple) for triple in triples]
        addresses = [q[0]]+[q[key['initial_board'].index(tile)] for tile in range(len(triples)-1)]
        for panel,row in rows.items():
            prior_head = list(range(n))
            for t,(u,v) in enumerate(fit['transport_edges'][panel]):
                assert sum(1<<c for c in prior_head[:3]) == addresses[u]
                assert sum(1<<c for c in heads[panel][t][:3]) == addresses[v]
                prior_head = heads[panel][t]
        for a,s,e,b,t in windows:
            assert word[a][s:e]==word[b][t:t+e-s]
        checked.update(verified_cells=sum(map(len,rows.values())),key_sha256=fit['key_sha256'])
    return checked


def main():
    result = json.loads((HERE/'result.json').read_text())
    assert result['complete']
    for path,digest in result['hashes'].items():
        assert sha(ROOT/path)==digest
    tiny = json.loads((HERE/'tiny.json').read_text()); positives = 0
    for j,case in enumerate(tiny):
        words,heads,blanks = physical(case['panels'],case['initial_board'],5)
        assert words==case['inputs']
        expected = words['A'][2:5]==words['B'][3:6]
        assert case['expected']==expected and case['fit']['status']==('OPTIMAL' if expected else 'INFEASIBLE')
        check_fit(f'tiny_{j}',case['panels'],5,[('A',2,5,'B',3)],case['fit'],5,1)
        positives += expected
    assert len(tiny)==32 and positives>=16
    corpus = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,corpus.values()))==1036
    sources = json.loads((HERE/'sources.json').read_text())
    assert sources==json.loads((ROOT/'experiments/moving_triple_blank/sources.json').read_text())
    bound = []
    for j,(s,fit) in enumerate(zip(sources,result['binding'],strict=True)):
        assert s['panels'].keys()==corpus.keys() and all(len(s['panels'][name])==len(row) for name,row in corpus.items())
        assert all(s['panels'][name][:3]==row[:3] for name,row in corpus.items())
        words,heads,blanks = physical(s['panels'],s['initial_board'],9)
        assert words==s['inputs'] and fit['key']['initial_board']==s['initial_board']
        bound.append(check_fit(f'truth_bind_{j}',s['panels'],9,WINDOWS,fit,30,16))
    assert [p['name'] for p in result['phases']]==['actual','source_0','source_1']
    phases = []
    for p in result['phases']:
        name=p['name']; rows=corpus if name=='actual' else sources[int(name[-1])]['panels']
        phases.append(check_fit(name,rows,9,WINDOWS,p['fit'],180,16))
    recovered = all(p['fit']['status'] in ('OPTIMAL','FEASIBLE') for p in result['phases'][1:])
    actual_status = result['phases'][0]['fit']['status']
    verdict = ('VERIFIED_MODEL_COMPATIBILITY' if actual_status in ('OPTIMAL','FEASIBLE') else
               'NATIVE_CONDITIONAL_INFEASIBLE_NO_INDEPENDENT_CERT' if actual_status=='INFEASIBLE' and recovered else
               'INCONCLUSIVE_NO_EXCLUSION')
    out = {'status':'PASS','tiny_cases':len(tiny),'tiny_compatible':positives,'binding':bound,
           'phases':phases,'both_recovery_controls_pass':recovered,'actual_verdict':verdict,
           'result_sha256':sha(HERE/'result.json'),'auditor_sha256':sha(Path(__file__))}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))


if __name__=='__main__':
    main()
