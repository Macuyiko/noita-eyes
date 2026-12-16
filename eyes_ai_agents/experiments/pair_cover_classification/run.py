"""Finite, solver-free checks of the classification and existing obstruction."""
import itertools
import json
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = [('E2',40,71,'E2',75,106), ('E4',58,90,'E5',59,91),
           ('E4',69,102,'W4',72,105), ('E1',34,50,'W1',34,50)]


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def parity(p):
    return sum(p[i] > p[j] for i in range(len(p))
               for j in range(i+1,len(p))) % 2


def compose(p,q):
    return tuple(p[q[i]] for i in range(len(p)))


def act(p,x,kind):
    a,b,t = x
    a,b = p[a],p[b]
    if kind == 'ordered':
        return a,b,0
    if kind == 'complement':
        return (b,a,0) if parity(p) else (a,b,0)
    return min(a,b),max(a,b),t ^ parity(p)


def closure(maps,a,b):
    # Set partitions, independent of N610's union-find certificate generator.
    blocks = [{i} for i in range(83)]
    def merge(x,y):
        u = next(g for g in blocks if x in g)
        v = next(g for g in blocks if y in g)
        if u is v:
            return False
        u.update(v)
        blocks.remove(v)
        return True
    merge(a,b)
    ops = [dict(edges) for m in maps for edges in
           (m, [(y,x) for x,y in m])]
    while True:
        changed = False
        for op in ops:
            for g in blocks[:]:
                images = [op[x] for x in g if x in op]
                for x in images[1:]:
                    changed |= merge(images[0],x)
        if not changed:
            return max(map(len,blocks))


def main():
    corpus = ROOT/'data/corpus.json'
    rows = json.loads(corpus.read_bytes())['full']
    assert sum(map(len,rows.values())) == 1036
    maps = []
    for a,s,e,b,t,f in WINDOWS:
        pairs = list(zip(rows[a][s:e], rows[b][t:f],strict=True))
        d = dict(pairs)
        assert all(d[x] == y for x,y in pairs)
        assert len(set(d.values())) == len(d)
        maps.append(sorted(d.items()))
    oldpath = ROOT/'experiments/block_system/capacity.json'
    old = json.loads(oldpath.read_bytes())
    record = next(r for r in old['results'] if not r['full'])
    assert maps == [sorted(map(tuple,m)) for m in record['maps']]
    for win,coords in zip(WINDOWS,record['coordinates'],strict=True):
        a,s,e,b,t,f = win
        assert coords == [[[a,i] for i in range(s,e)],
                          [[b,i] for i in range(t,f)]]
    for name,h in old['hashes'].items():
        assert digest(ROOT/name) == h
    cert = next(m for m in record['models'] if (m['n'],m['k']) == (72,2))
    assert cert['status'] == 'EXCLUDED' and cert['d'] == 36
    checked = []
    for a,b,bound in cert['certificate']:
        got = closure(maps,a,b)
        assert got == bound == 68
        checked.append([a,b,got])
    triple = cert['clique'][:3]
    assert {tuple(sorted((a,b))) for a,b,_ in checked} == set(itertools.combinations(sorted(triple),2))

    # B=S2 x S7 has one S2 and six adjacent S7 generators. To map to
    # C2, involution and commuting relations are automatic; each braid
    # forces the two adjacent generator images equal. These are all relations.
    characters = [v for v in itertools.product(range(2),repeat=7)
                  if all((v[i]^v[i+1]^v[i]) == (v[i+1]^v[i]^v[i+1])
                         for i in range(1,6))]
    assert len(characters) == 4
    assert {(v[0],v[1]) for v in characters} == {(0,0),(1,0),(0,1),(1,1)}
    stabilizers = [0,0,0]
    for tail in itertools.permutations(range(2,9)):
        for flip in range(2):
            p = ((1,0) if flip else (0,1)) + tail
            pair,complement = flip,parity(tuple(x-2 for x in tail))
            expected = [pair,complement,pair^complement]
            for j,kind in enumerate(('ordered','complement','total')):
                y = act(p,(0,1,0),kind)
                bit = y[2] if kind == 'total' else int(y[:2] == (1,0))
                assert bit == expected[j]
                stabilizers[j] += bit == 0
    assert stabilizers == [5040]*3

    # Exhaustive action-law and transitivity recovery at n=4, all 24^2
    # products, each of 12 symbols, each of the three covers.
    perms = list(itertools.permutations(range(4)))
    law_checks = 0
    for kind in ('ordered','complement','total'):
        symbols = ([(a,b,0) for a in range(4) for b in range(4) if a!=b]
                   if kind != 'total' else
                   [(a,b,t) for a,b in itertools.combinations(range(4),2) for t in range(2)])
        assert {act(p,symbols[0],kind) for p in perms} == set(symbols)
        for p,q in itertools.product(perms,repeat=2):
            for x in symbols:
                assert act(compose(p,q),x,kind) == act(p,act(q,x,kind),kind)
                law_checks += 1

    dependencies = []
    for folder,key in [('ordered_rup_repair','certified'),
                       ('twisted_even_completion','whole_twisted_readout_certified')]:
        path = ROOT/'experiments'/folder
        audit = json.loads((path/'audit.json').read_bytes())
        assert audit['status'] == 'PASS' and audit[key] is True
        assert digest(path/'result.json') == audit['result_sha256']
        assert digest(path/'audit.py') == audit['auditor_sha256']
        dependencies.extend([path/'audit.json',path/'audit.py',path/'result.json',path/'RESULTS.md'])
    paths = [corpus,oldpath,HERE/'PLAN.md',Path(__file__),*dependencies]
    out = dict(status='PASS', classification='three transitive full-S9 two-sheet pair covers',
               windows=WINDOWS, coordinates='zero-based, header-inclusive, half-open',
               main_labels=record['large'], replayed_two_block_certificate=checked,
               characters=characters, stabilizer_orders=stabilizers,
               exhaustive_n4_action_law_checks=law_checks,
               conditional_cover_exclusion=True, new_solver_runs=0,
               new_plaintext_or_key=False,
               hashes={str(p.relative_to(ROOT)):digest(p) for p in paths})
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k not in ('hashes','main_labels')}))


if __name__ == '__main__':
    main()
