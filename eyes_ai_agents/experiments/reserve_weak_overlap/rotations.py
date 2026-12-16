"""Exact agreement for fixed rotations and arbitrary initial slot order."""
from itertools import permutations
from math import gcd

import networkx as nx
from run import A, B, CORPUS, HERE, digest, hashlib, json, np, optimal, physical, random, token_stream
from pathlib import Path


def inventory(perm):
    unvisited = set(range(len(perm)))
    sizes = []
    while unvisited:
        x = next(iter(unvisited))
        size = 0
        while x in unvisited:
            unvisited.remove(x)
            size += 1
            x = perm[x]
        sizes.append(size)
    return sorted(sizes)


def maximize(w, length):
    n = len(w)
    score = lambda perm: sum(int(w[i, j]) for i, j in enumerate(perm))
    if length == 1:
        return int(w.trace()), list(range(n))
    if length == 2:
        g = nx.Graph()
        g.add_nodes_from(range(n))
        for i, j in zip(*w.nonzero()):
            if i != j:
                g.add_edge(int(i), int(j), weight=int(w[i, j]+w[j, i]))
        pairs = list(nx.max_weight_matching(g))
        remaining = sorted(set(g) - {i for pair in pairs for i in pair})
        pairs.extend(zip(remaining[::2], remaining[1::2]))
        perm = list(range(n))
        for i, j in pairs:
            perm[i], perm[j] = j, i
        return score(perm), perm

    best = -1
    winner = None

    def visit(weights):
        nonlocal best, winner
        from scipy.optimize import linear_sum_assignment
        _, assignment = linear_sum_assignment(weights, maximize=True)
        upper = int(weights[np.arange(n), assignment].sum())
        if upper <= best:
            return
        edges = {i: int(j) for i, j in enumerate(assignment) if weights[i, j]}
        graph = nx.DiGraph()
        graph.add_nodes_from(range(n))
        graph.add_edges_from(edges.items())
        blocks, locked = [], []
        for nodes in nx.weakly_connected_components(graph):
            start = next((i for i in nodes if graph.in_degree(i) == 0), None)
            cyclic = start is None
            block = [min(nodes) if cyclic else start]
            while len(block) < len(nodes):
                block.append(edges[block[-1]])
            if cyclic and len(block) == length:
                locked.append(block)
            elif cyclic or len(block) > length:
                bad = block if cyclic else block[:length]
                break
            else:
                blocks.append(block)
        else:
            bins = [[] for _ in range(n//length-len(locked))]
            blocks.sort(key=len, reverse=True)

            def pack(k):
                if k == len(blocks):
                    return True
                b = blocks[k]
                tried = set()
                for group in bins:
                    if len(group) in tried or len(group)+len(b) > length:
                        continue
                    tried.add(len(group))
                    group.extend(b)
                    if pack(k+1):
                        return True
                    del group[-len(b):]
                return False

            if pack(0):
                perm = list(range(n))
                for group in locked+bins:
                    for i,j in zip(group, group[1:]+group[:1]):
                        perm[i] = j
                exact = score(perm)
                if exact > best:
                    best, winner = exact, perm
                return
            bad = list(edges)
        for i in bad:
            child = weights.copy()
            child[i, edges[i]] = 0
            visit(child)

    weights = w.copy()
    np.fill_diagonal(weights, 0)
    visit(weights)
    assert inventory(winner) == [length]*(n//length)
    return best, winner


def audit():
    rng = random.Random(1352001)
    for n in (4, 6):
        catalog = [(p, inventory(p)) for p in permutations(range(n))]
        for _ in range(20):
            w = np.array([[rng.randrange(4) for _ in range(n)] for _ in range(n)])
            for length in (l for l in range(1, n+1) if n%l == 0):
                exact = max(sum(w[i,j] for i,j in enumerate(p)) for p,sizes in catalog
                            if sizes == [length]*(n//length))
                assert maximize(w, length)[0] == exact


def main():
    audit()
    data = json.loads(CORPUS.read_bytes())
    frames = []
    for skip in (0, 1):
        rows = {n:data['full'][n][skip:] for n in data['names']}
        cases = {}
        for name, subset in [('A', A), ('B', B), ('union', A|B)]:
            winners = {}
            for top in sorted(set(range(83))-{v[0] for v in rows.values()}):
                x,y = [token_stream(rows[n], top) for n in ('E4','E5')]
                w = np.zeros((82,82),dtype=int)
                for i in subset:
                    w[y[i+1-skip],x[i-skip]] += 1
                for length in (1,2,41,82):
                    score,perm = maximize(w,length)
                    if length not in winners or score>winners[length]['score']:
                        winners[length] = dict(score=score,top=top,perm=perm)
            for length,v in winners.items():
                assert inventory(v['perm']) == [length]*(82//length)
                h = physical(rows,v['top'],v['perm'])
                assert physical(h,v['top'],v['perm'],True) == rows
                assert sum(h['E4'][i-skip]==h['E5'][i+1-skip] for i in subset)==v['score']
                v['key_sha256']=digest([v['top'],v['perm']])
            cases[name]=winners
            print(skip,name,{l:k['score'] for l,k in winners.items()},flush=True)
        frames.append(cases)
    report=dict(frames=frames, corpus_sha256=hashlib.sha256(CORPUS.read_bytes()).hexdigest(),
                sources={p:hashlib.sha256((HERE/p).read_bytes()).hexdigest()
                         for p in ['run.py','rotations.py']},
                coordinates='zero-based raw; E4 i versus E5 i+1; first aligned cell dropped')
    (HERE/'rotations.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    main()
