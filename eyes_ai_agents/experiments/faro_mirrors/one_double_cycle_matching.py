"""Second cycle census using matching and branching on forbidden adjacent heads."""
import json
from hashlib import sha256
from pathlib import Path

source = Path(__file__).resolve().parents[2]/'data/corpus.json'
full = list(json.loads(source.read_bytes())['full'].values())


def check(m,start):
    allowed = []
    for x in range(m):
        opts = []
        for c in range(83):
            res = {(x+t-start)%m for row in full for t in range(start,len(row)) if row[t]==c}
            if all(y==0 or (y+1)%m not in res for y in res):
                opts.append((c,sum(1<<y for y in res)))
        allowed.append(opts)
    calls = 0
    def search(banned):
        nonlocal calls
        calls += 1
        opts = [[c for c,r in col if not r&banned] for col in allowed]
        owner = {}
        def place(x,seen):
            for c in opts[x]:
                if c in seen:
                    continue
                seen.add(c)
                if c not in owner or place(owner[c],seen):
                    owner[c] = x
                    return True
            return False
        if not all(place(x,set()) for x in sorted(range(m),key=lambda x:len(opts[x]))):
            return False
        need = 0
        for c,x in owner.items():
            need |= dict(allowed[x])[c]
        blocked = next(((j,(j+1)%m) for j in range(1,m) if need>>j&1 and need>>((j+1)%m)&1),None)
        if blocked is None:
            return True
        return any(search(banned|(1<<j)) for j in blocked)
    answer = search(0)
    return dict(possible=answer,matching_calls=calls)


if __name__ == '__main__':
    reports = {f'{s}/{m}':check(m,s) for s in (0,1) for m in range(1,84)}
    prior = Path(__file__).with_name('one_double_cycle.json')
    expected = json.loads(prior.read_bytes())['results']
    assert all(v['possible']==(expected[k]['status']=='SAT') for k,v in reports.items())
    print({k:v for k,v in reports.items() if v['matching_calls']>1})
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=reports,
        coordinates='all nine raw0:end and raw1:end; previously examined',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__),prior)})))
