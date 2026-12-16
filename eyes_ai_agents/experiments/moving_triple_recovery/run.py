import hashlib
import json
from pathlib import Path
import random
import time
import codec
import fitter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = [('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def small_encrypt(word,board,positions,inputs,n):
    board = board[:]; head = list(range(n)); outputs = []
    for command in word:
        before = positions.index(tuple(sorted(head[:3])))
        p = inputs[command]
        order = list(p)+[i for i in range(n) if i not in p]
        head = [head[i] for i in order]
        after = positions.index(tuple(sorted(head[:3])))
        assert board[after] != -1
        outputs.append(board[after]); board[after],board[before] = board[before],board[after]
    return outputs


def tiny():
    rng = random.Random(719); positions,inputs = fitter.geometry(5); cases = []
    for j in range(32):
        board = [-1]+rng.sample(range(9),9)
        words = {'A':[rng.randrange(7) for _ in range(8)],'B':[rng.randrange(7) for _ in range(9)]}
        if j < 16:
            words['B'][3:6] = words['A'][2:5]
        rows = {name:small_encrypt(word,board,positions,inputs,5) for name,word in words.items()}
        expected = words['A'][2:5] == words['B'][3:6]
        fit = fitter.fit(rows,5,[('A',2,5,'B',3)],f'tiny_{j}',5,1,board)
        assert fit['status'] == ('OPTIMAL' if expected else 'INFEASIBLE')
        if expected:
            assert fit['inputs'] == words
        cases.append({'initial_board':board,'inputs':words,'panels':rows,'expected':expected,'fit':fit})
    return cases


def main():
    started = time.monotonic()
    corpus = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,corpus.values())) == 1036
    small = tiny()
    (HERE/'tiny.json').write_text(json.dumps(small,indent=2)+'\n')
    old_path = ROOT/'experiments/moving_triple_blank/sources.json'
    sources = json.loads(old_path.read_text())
    (HERE/'sources.json').write_text(json.dumps(sources,indent=2)+'\n')
    binding = []
    for j,s in enumerate(sources):
        fit = fitter.fit(s['panels'],9,WINDOWS,f'truth_bind_{j}',30,16,s['initial_board'])
        assert fit['status'] == 'OPTIMAL' and fit['inputs'] == s['inputs']
        binding.append(fit)
    paths = [ROOT/'data/corpus.json',old_path,HERE/'PLAN.md',HERE/'codec.py',HERE/'run.py',HERE/'fitter.py',
             HERE/'tiny.json',HERE/'sources.json']
    hashes = {str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths}
    phases = []
    for name,panels in [('actual',corpus)]+[(f'source_{j}',s['panels']) for j,s in enumerate(sources)]:
        fit = fitter.fit(panels,9,WINDOWS,name,180,16)
        if fit['status'] in ('OPTIMAL','FEASIBLE'):
            for panel,row in panels.items():
                word,final,head = codec.decrypt(row,fit['key']['initial_board'])
                assert word == fit['inputs'][panel]
                assert codec.encrypt(word,fit['key']['initial_board']) == (row,final,head)
            assert all(fit['inputs'][a][s:e] == fit['inputs'][b][t:t+e-s] for a,s,e,b,t in WINDOWS)
        phases.append({'name':name,'fit':fit})
        assert all(sha(ROOT/path)==digest for path,digest in hashes.items())
        result = {'binding':binding,'phases':phases,'complete':len(phases)==3,
                  'seconds':time.monotonic()-started,'hashes':hashes}
        (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__ == '__main__':
    main()
