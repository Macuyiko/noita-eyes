"""Controls with different header switches and deliberately identical body outputs."""
from hashlib import sha256
import json
from pathlib import Path
import random
from pysat.solvers import Cadical195
from wheel_header_coupling import extended
from wheel_token_cnf import source


def check(d):
    rng = random.Random(193700+d)
    H = {82,d-1}
    for h in rng.sample(range(83),83):
        if (h-1)%83 not in H and (h+1)%83 not in H:
            H.add(h)
    def safe(h):
        return ((d-h if h in (0,d) else h)-1)%83 not in H
    special = {h for h in H if safe(h) and rng.randrange(2)}
    special.discard(82)
    special.add(d-1)
    root = rng.sample(range(83),83)
    def step(state,h):
        s = state.copy()
        if h in special:
            s[0],s[d] = s[d],s[0]
        return s[1:]+s[:1]
    sizes = [len(row) for row in json.loads(source.read_bytes())['full'].values()]
    ordinary = [h for h in H if h not in special]
    header = [rng.choice(sorted(special) if j%2 else ordinary) for j in range(9)]
    rows = [[root[h]] for h in header]
    states = [step(root,h) for h in header]
    for i in range(18):
        choices = set.intersection(*[{state[h] for h in H} for state in states])
        c = root[0] if i==0 else rng.choice(sorted(choices))
        assert c in choices
        read = [state.index(c) for state in states]
        if i==0:
            assert {h in special for h in read}=={False,True}
        for j,h in enumerate(read):
            rows[j].append(c)
            states[j] = step(states[j],h)
    for j,row in enumerate(rows):
        while len(row)<sizes[j]:
            h = rng.choice(sorted(H))
            row.append(states[j][h])
            states[j] = step(states[j],h)
    assert all(x!=y for r in rows for x,y in zip(r,r[1:]))
    cnf,card = extended(rows,d)
    pins = [card(h,c) for h,c in enumerate(root)]
    pins += [1+h if h in H else -1-h for h in range(83)]
    pins += [84+h if h in special else -84-h for h in H]
    with Cadical195(bootstrap_with=cnf) as sat:
        assert sat.solve(assumptions=pins)
    return dict(result='SAT',shared_body_cells=18,first_body_updates=[int(x in special) for x in (82,d-1)],
                input=sha256(bytes(x for r in rows for x in r)).hexdigest(),
                key=sha256(bytes(root+[255]+sorted(H)+[255]+sorted(special))).hexdigest())


if __name__ == '__main__':
    result = {d:check(d) for d in (4,6)}
    files = [source,Path(__file__),Path(__file__).with_name('wheel_header_coupling.py')]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=result,
        coordinates='generated full-length raw0 panels, shared body raw1:19',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files})))
    print(result)
