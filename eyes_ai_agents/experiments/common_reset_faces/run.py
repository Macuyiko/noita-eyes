import hashlib
import json
from pathlib import Path
import random
import time
import codec
import fitter
import source

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tiny():
    rng = random.Random(715); cases = []
    for j in range(64):
        n = 2+j%3
        words = {'A':[rng.randrange(3*(n-1)+2) for _ in range(9)],
                 'B':[rng.randrange(3*(n-1)+2) for _ in range(10)]}
        if j < 32:
            words['B'][3:6] = words['A'][2:5]
        chart = rng.sample(range(3*n+2),3*n+2)
        chart,words = source.canonical_names(chart,words)
        rows = {name:[chart[x] for x in codec.encrypt(word,[(c,0) for c in range(n)])[0]] for name,word in words.items()}
        expected = words['A'][2:5] == words['B'][3:6]
        native = fitter.fit(rows,n,[('A',2,5,'B',3)],f'tiny_{j}',5,1,chart,False)
        assert native['status'] == ('OPTIMAL' if expected else 'INFEASIBLE')
        if expected:
            assert native['prefix_inputs'] == {'A':words['A'][:5],'B':words['B'][:6]}
        cases.append({'n':n,'chart':chart,'inputs':words,'panels':rows,'expected':expected,'fit':native})
    return cases


def main():
    started = time.monotonic()
    corpus = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,corpus.values())) == 1036
    gauge = source.gauge_calibration()
    print('common-state gauge',gauge,flush=True)
    small = tiny()
    (HERE/'tiny.json').write_text(json.dumps(small,indent=2)+'\n')
    sources = [source.plant(seed,corpus) for seed in (715000,715001)]
    (HERE/'sources.json').write_text(json.dumps(sources,indent=2)+'\n')
    binding = []
    for j,s in enumerate(sources):
        fit = fitter.fit(s['panels'],27,source.WINDOWS,f'truth_bind_{j}',15,16,s['chart'])
        assert fit['status'] == 'OPTIMAL'
        assert all(fit['prefix_inputs'][name] == s['inputs'][name][:end] for name,end in fit['modeled_prefix_ends'].items())
        binding.append(fit)
    paths = [ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'run.py',HERE/'source.py',HERE/'fitter.py',
             HERE/'codec.py',HERE/'tiny.json',HERE/'sources.json']
    hashes = {str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths}
    phases = []
    for name,panels in [('actual',corpus)]+[(f'source_{j}',s['panels']) for j,s in enumerate(sources)]:
        fit = fitter.fit(panels,27,source.WINDOWS,name,180,16)
        phases.append({'name':name,'fit':fit})
        assert all(sha(ROOT/path) == digest for path,digest in hashes.items())
        result = {'gauge':gauge,'binding':binding,'phases':phases,'complete':len(phases)==3,
                  'seconds':time.monotonic()-started,'hashes':hashes}
        (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__ == '__main__':
    main()
