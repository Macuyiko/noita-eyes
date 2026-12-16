"""Add exact two-label suffix projections to the shared-shape R3 search."""

import argparse
import hashlib
import json
from collections import Counter
from itertools import combinations, permutations
from pathlib import Path
import sys
from time import monotonic

import numpy as np
from numba import njit, prange, set_num_threads

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = HERE.parent/"r3_shape_recovery"
sys.path.insert(0,str(PRIOR))
from solver import Recovery, bits, decode

BUDGET = 150_000
SECONDS = 120


def sha(data):
    return hashlib.sha256(data).hexdigest()


def choose(rows,n):
    counts = Counter(c for row in rows.values() for c in row)
    candidates = sorted(combinations(sorted(counts),2),key=lambda p:(-sum(counts[x] for x in p),p))
    covered = set()
    first = []
    for pair in candidates:
        if not (set(pair)&covered):
            first.append(pair)
            covered.update(pair)
    staged = first[:12]
    return (staged + [p for p in candidates if p not in staged])[:n]


@njit(parallel=True)
def project(n,k,inverse,emits,special,children,seps,pairs):
    state = np.zeros((len(pairs),len(emits),n,n),np.bool_)
    for at in prange(len(pairs)):
        a,b = pairs[at]
        for node in range(len(emits)-1,-1,-1):
            for x in range(n):
                for y in range(n):
                    if x == y:
                        continue
                    choices = ((not emits[node,a] or 0 < x < k)
                               and (not emits[node,b] or 0 < y < k),
                               special[node] and (x == 0) == emits[node,a]
                               and (y == 0) == emits[node,b])
                    for flag in range(2):
                        if not choices[flag]:
                            continue
                        u,v = inverse[flag,x],inverse[flag,y]
                        feasible = True
                        for q in range(seps[node],seps[node+1]):
                            if not state[at,children[q],u,v]:
                                feasible = False
                                break
                        if feasible:
                            state[at,node,x,y] = True
                            break
    return state


class PairRecovery(Recovery):
    def __init__(self,rows,width,updates,ties,pairs):
        super().__init__(rows,width,updates,ties)
        self.pairs = pairs
        emits = np.array([[a in node.labels for a in range(self.size)] for node in self.nodes],np.bool_)
        special = np.array([len(node.labels) == 1 for node in self.nodes],np.bool_)
        children = np.array([j for node in self.nodes for j in node.children],np.int32)
        seps = np.array([0,*np.cumsum([len(node.children) for node in self.nodes])],np.int32)
        inverse = np.array([np.argsort(x) for x in updates],np.int32)
        self.relations = project(self.size,width,inverse,emits,special,children,seps,np.array(pairs,np.int32))
        self.filters = [[] for _ in self.nodes]
        for i,(a,b) in enumerate(pairs):
            for j,node in enumerate(self.nodes):
                u,v = node.suffix.get(a,self.all),node.suffix.get(b,self.all)
                if not u or not v:
                    continue
                independent = u.bit_count()*v.bit_count()-(u&v).bit_count()
                count = np.count_nonzero(self.relations[i,j])
                if count < independent:
                    packed = np.packbits(self.relations[i,j],axis=1,bitorder="little")
                    values = tuple(int.from_bytes(x.tobytes(),"little") for x in packed)
                    self.filters[j].append((a,b,values))
        self.pair_options = self.pair_removed = self.pair_fail = self.pair_checks = 0

    def restrict(self,domains,children,origins):
        chart = super().restrict(domains,children,origins)
        if chart is None or not any(self.filters[j] for j in children):
            return chart
        inverse = [0]*self.size
        for slot,r in enumerate(origins):
            inverse[r] = slot
        before = self.pair_removed
        for node in children:
            for a,b,relation in self.filters[node]:
                self.pair_checks += 1
                x,y = chart[a],chart[b]
                y_local = sum(1<<inverse[t] for t in bits(y))
                accept_a = accept_b = 0
                for p in bits(x):
                    supports = relation[inverse[p]]&y_local
                    if supports:
                        accept_a |= 1<<p
                        accept_b |= supports
                if not accept_a:
                    self.pair_fail += 1
                    return None
                chart[a] = accept_a
                chart[b] = y if accept_b == y_local else sum(1<<origins[j] for j in bits(accept_b))
                self.pair_removed += (x^chart[a]).bit_count()+(y^chart[b]).bit_count()
        self.pair_options += before != self.pair_removed
        return chart

    def diagnostics(self):
        return super().diagnostics() | dict(pair_checks=self.pair_checks,pair_rejections=self.pair_fail,
                                            pair_options_narrowed=self.pair_options,pair_slots_removed=self.pair_removed,
                                            active_tables=sum(map(len,self.filters)))


def known_shapes(engine,tapes):
    return {i:int(tapes[node.cells[0][0]][node.cells[0][1]] == 0) for i,node in enumerate(engine.nodes)}


def calc_planted(prior):
    rows = {n:prior["ciphertext"][n] for n in prior["fit"]}
    pairs = choose(rows,24)
    started = monotonic()
    engine = PairRecovery(rows,37,prior["updates"],prior["ties"],pairs)
    preprocess = monotonic()-started
    expected = prior["key"]
    nominal = next(engine.search(BUDGET,SECONDS,known_shapes(engine,prior["tapes"])),None)
    assert nominal == expected
    print("projection",preprocess,"tight tables",sum(map(len,engine.filters)),flush=True)
    engine.explored = engine.scans = engine.peak = engine.failed_hall = engine.failed_domains = 0
    engine.pair_options = engine.pair_removed = engine.pair_fail = engine.pair_checks = 0
    start = monotonic()
    found = next(engine.search(BUDGET,SECONDS),None)
    elapsed = monotonic()-start
    reserve = None
    if found is not None:
        plaintext = decode(found,prior["ciphertext"],37,prior["updates"])
        assert all(len(plaintext[n]) == len(rows[n]) for n in rows)
        reserve = {p:sum(a == b for a,b in zip(plaintext[p],prior["tapes"][p])) for p in prior["reserve"]}
    diagnostics = engine.diagnostics()
    print(diagnostics,elapsed,reserve,flush=True)
    return dict(diagnostics=diagnostics,preprocessing_seconds=preprocess,search_seconds=elapsed,
                found=found,reserve=reserve,passed=found == expected,pairs=pairs)


def calc_tiny(prior):
    cases = []
    for case in prior["tiny"]:
        rows = case["ciphertext"]
        n = len(case["updates"][0])
        pairs = list(combinations(range(n),2))
        engine = PairRecovery(rows,case["width"],case["updates"],case["ties"],pairs)
        found = sorted(engine.search(20_000,20,enumerate_decks=True))
        assert not engine.stopped and [list(q) for q in found] == case["keys"]
        cases.append(dict(n=n,keys=len(found),projection_sha256=sha(engine.relations.tobytes()),
                          diagnostics=engine.diagnostics()))
    return cases


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("case",choices=("tiny","0","1"))
    case = parser.parse_args().case
    set_num_threads(8)
    paths = (PRIOR/f"{case}.json",PRIOR/"solver.py",Path(__file__),HERE/"PLAN.md")
    prior = json.loads(paths[0].read_bytes())
    result = calc_tiny(prior) if case == "tiny" else calc_planted(prior)
    receipt = dict(result=result,hashes={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in paths})
    (HERE/f"{case}.json").write_text(json.dumps(receipt,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
